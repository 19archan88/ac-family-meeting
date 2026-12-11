"""Maintainer check of prebuilt print files; --refresh records verified hashes.

Requires pypdf. This is not a replacement for reviewing every rendered page.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import tempfile
import xml.etree.ElementTree as ET
import zipfile

ROOT=Path(__file__).resolve().parents[1]
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def norm(text):return re.sub(r'\s+','',text)
def strings(item):
    yield item['title'];yield item['family'];yield item['byline']
    if 'steps' in item:
        for key in ('rhythm','fields','preparation','closing'):yield item[key]
        for row in item['steps']:
            yield from row
        for row in item['supports']:yield from row
    else:
        for page in item['pages']:
            yield page['title'];yield page['subtitle']
            for kind,title,body in page['blocks']:
                yield title
                if body:yield body

def verify(refresh=False):
    from pypdf import PdfReader
    from build_toolkit import build_all
    assets=ROOT/'assets/toolkit';content=json.loads((assets/'content.json').read_text(encoding='utf-8'))
    edition=json.loads((ROOT/'EDITION.json').read_text(encoding='utf-8'))
    if content['edition']!=edition['edition'] or content['toolkitVersion']!=edition['toolkit_version']:
        raise ValueError('Toolkit edition/version mismatch')
    result={'toolkit_version':content['toolkitVersion'],'edition':content['edition'],'content_sha256':sha(assets/'content.json'),'items':{}}
    with tempfile.TemporaryDirectory() as temp:
        build_all(temp)
        for slug,item in content['items'].items():
            for suffix in ('md','html'):
                if (Path(temp)/(slug+'.'+suffix)).read_bytes()!=(assets/(slug+'.'+suffix)).read_bytes():
                    raise ValueError('Rebuild source first: '+slug+'.'+suffix)
            reader=PdfReader(assets/(slug+'.pdf'));expected=4 if slug=='family-handbook' else 1
            if len(reader.pages)!=expected:raise ValueError('Unexpected PDF page count: '+slug)
            landscape=expected==1
            for page in reader.pages:
                width,height=float(page.mediabox.width),float(page.mediabox.height)
                target=(841.89,595.28) if landscape else (595.28,841.89)
                if max(abs(width-target[0]),abs(height-target[1]))>2:raise ValueError('Not A4: '+slug)
                if not (page.extract_text() or '').strip():raise ValueError('Blank page: '+slug)
                for font_ref in page.get('/Resources',{}).get('/Font',{}).values():
                    f=font_ref.get_object()
                    # Chromium may embed glyph drawing streams as Type 3 fonts.
                    if f.get('/Subtype')=='/Type3':
                        glyphs=f.get('/CharProcs',{})
                        if not glyphs or not f.get('/ToUnicode') or any(not g.get_object().get_data() for g in glyphs.values()):
                            raise ValueError('Incomplete embedded Type 3 font: '+slug)
                        continue
                    for child in f.get('/DescendantFonts',[f]):
                        descriptor=child.get_object().get('/FontDescriptor')
                        if descriptor and not any(k in descriptor.get_object() for k in ('/FontFile','/FontFile2','/FontFile3')):
                            raise ValueError('Unembedded font: '+slug)
            pdftext=norm('\n'.join(p.extract_text() or '' for p in reader.pages))
            with zipfile.ZipFile(assets/(slug+'.docx')) as z:
                # Allow only the small, shipped scene illustrations. All canonical
                # text below must still exist as native editable OOXML text.
                allowed={sha(p) for p in (assets/'handbook-scenes').glob('*.png')} if slug=='family-handbook' else set()
                for name in z.namelist():
                    if name.startswith('word/media/') and hashlib.sha256(z.read(name)).hexdigest() not in allowed:
                        raise ValueError('Unexpected rasterized content in DOCX: '+slug+' '+name)
                xmls=[n for n in z.namelist() if n=='word/document.xml' or re.fullmatch(r'word/footer\d+\.xml',n)]
                doctext=norm(''.join(''.join(ET.fromstring(z.read(n)).itertext()) for n in xmls))
            for value in strings(item):
                # Browser PDF drawing order can interleave parallel cards and speech bubbles.
                for paragraph in value.split('\n'):
                    if norm(paragraph) not in pdftext:raise ValueError('PDF content missing: '+slug+' '+paragraph)
                if norm(value) not in doctext:raise ValueError('Editable Word content missing: '+slug+' '+value)
            result['items'][slug]={'pages':expected,'orientation':'landscape' if landscape else 'portrait','files':{suffix:sha(assets/(slug+'.'+suffix)) for suffix in ('md','html','docx','pdf')}}
    path=assets/'index.json'
    if refresh:path.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    elif json.loads(path.read_text(encoding='utf-8'))!=result:raise ValueError('Toolkit manifest stale')
    return result

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--refresh',action='store_true');args=p.parse_args()
    print(json.dumps(verify(args.refresh),ensure_ascii=False,indent=2))

if __name__=='__main__':
    from cli_support import run_cli
    run_cli(main)
