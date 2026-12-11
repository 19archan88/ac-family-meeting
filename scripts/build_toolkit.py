"""Rebuild toolkit HTML/Markdown; --with-docx creates editable print sources.

PDF export and visual review are a separate maintainer step, never a first-use requirement.
"""
import argparse, hashlib, json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
ITEMS=(('first-meeting','第一次家庭会议流程卡','first'),('weekly-meeting','每周家庭会议流程卡','weekly'),('family-handbook','我们家的家庭会议约定','handbook'))

def markdown(item):
    text=['# '+item['title'],'',item['family'],'']
    if 'steps' in item:
        text += [item['rhythm'],'',item['fields'],'','会前准备：'+item['preparation'],'']
        for n,title,timing,action,speech in item['steps']:text += ['## '+n+' '+title+' · '+timing,'',action,'',speech,'']
        for title,body,note in item['supports']:text += ['## '+title,'',body,'',note,'']
        text += [item['closing'],'']
    else:
        for page in item['pages']:
            text += ['## '+page['number']+' '+page['title'],'',page['subtitle'],'']
            for kind,title,body in page['blocks']:text += ['### '+title,'',body,'']
    return '\n'.join(text+[item['byline'],''])

def build_all(output_dir=None,with_docx=False,only=None):
    # Lazy import keeps read-only routing independent of document dependencies.
    from toolkit_layout import create_html,create_manual_html
    assets=ROOT/'assets/toolkit';out=Path(output_dir).resolve() if output_dir else assets
    out.mkdir(parents=True,exist_ok=True)
    content=json.loads((assets/'content.json').read_text(encoding='utf-8'))
    results=[]
    for slug,title,kind in ITEMS:
        if only and slug!=only:continue
        item=content['items'][slug]
        source=out/(slug+'.md');source.write_text(markdown(item),encoding='utf-8',newline='\n')
        page=(create_manual_html if kind=='handbook' else create_html)(item,out,slug)
        if with_docx:
            from toolkit_layout import create_docx,create_manual_docx
            (create_manual_docx if kind=='handbook' else create_docx)(item,out,slug)
        results.append({'id':slug,'title':title,'kind':kind,'source':str(source),'html':str(page),'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest()})
    return results

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--output-dir',type=Path);p.add_argument('--with-docx',action='store_true')
    p.add_argument('--only',choices=[row[0] for row in ITEMS])
    a=p.parse_args();print(json.dumps(build_all(a.output_dir,a.with_docx,a.only),ensure_ascii=False,indent=2))

if __name__=='__main__':
    from cli_support import run_cli
    run_cli(main)
