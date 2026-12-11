"""Selected B handbook: colour report-family HTML; monochrome, editable Word.

Only handbook rendering lives here. The two finalized flow cards are independent.
"""
from pathlib import Path
import html,re

ROOT=Path(__file__).resolve().parents[1]
ASSETS=ROOT/'assets/toolkit'

def groups(page):
    """Preserve canonical block order; consecutive ordinary blocks form paired scenes."""
    pending=[]
    for kind,title,body in page['blocks']:
        is_card=kind in ('body','scenario','flow') or (page['number']=='02' and kind=='quote') or (page['number']=='04' and title=='建议交给家人选择')
        if is_card and not (page['number']=='04' and title=='记事实，也记没谈拢的地方'):
            pending.append((kind,title,body))
        else:
            if pending:yield 'cards',pending;pending=[]
            yield kind,[(kind,title,body)]
    if pending:yield 'cards',pending

def split_speech(body):
    # Only an explicitly separated utterance is a bubble, never a quoted term.
    if '\n' in body:
        main,last=body.rsplit('\n',1)
        if last.startswith('“') and last.endswith(('”','”。')):return main,last
    return body,''

def scene_for(title):
    for words,index in [(('录音','保管','记录'),5),(('暂停','争吵','时间','错过'),4),(('承诺','期待','计划'),2),(('大人','责骂','报告','检查'),3),(('说事情','三项','议题','分享'),1)]:
        if any(w in title for w in words):return index
    return 0

def svg(title):
    return (ASSETS/'handbook-scenes'/f'scene-{scene_for(title)}.svg').read_text(encoding='utf8').replace('stroke="#555"','stroke="currentColor"')

def create_manual_html(data,out,stem):
    esc=html.escape
    def body_html(text):return esc(text).replace('\n','<br>')
    pages=[]
    for page in data['pages']:
        blocks=[];counter=0
        for kind,rows in groups(page):
            if kind=='cards':
                cards=[]
                for _,title,body in rows:
                    counter+=1;description,speech=split_speech(body)
                    cards.append(f'<section class="hb-card"><div class="hb-card-head"><div><span class="hb-index">{counter:02}</span><h3>{esc(title)}</h3></div>{svg(title)}</div><p>{body_html(description)}</p>'+ (f'<p class="hb-speech">{body_html(speech)}</p>' if speech else '')+'</section>')
                blocks.append('<div class="hb-grid">'+''.join(cards)+'</div>')
            else:
                _,title,body=rows[0]
                if kind=='record':
                    fields=[]
                    for line in body.split('\n'):
                        fields.append('<p>'+body_html(line)+'</p>')
                    blocks.append(f'<section class="hb-record"><h3>{esc(title)}</h3>'+''.join(fields)+'</section>')
                else:blocks.append(f'<section class="hb-block hb-{kind}"><h3>{esc(title)}</h3>'+ (f'<p>{body_html(body)}</p>' if body else '')+'</section>')
        pages.append(f'<article class="hb-page hb-page-{page["number"]}" id="page-{page["number"]}"><header class="hb-page-head"><p class="hb-meta">{esc(data["title"])} · {esc(data["family"])}</p><h2><span>{page["number"]}</span>{esc(page["title"])}</h2><p class="hb-subtitle">{esc(page["subtitle"])}</p></header>'+''.join(blocks)+f'<footer class="hb-footer"><span>{esc(data["byline"])}</span><span>{page["number"]} / 04</span></footer></article>')
    report_css=(ROOT/'assets/web/report.css').read_text(encoding='utf8')
    css=(ASSETS/'handbook.css').read_text(encoding='utf8')
    nav=''.join(f'<a href="#page-{p["number"]}">{p["number"]} {esc(p["title"])}</a>' for p in data['pages'])
    doc=f'''<!doctype html><html lang="zh-CN" data-report-ready="true"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="referrer" content="no-referrer"><title>{esc(data['title'])}</title><style>{report_css}\n{css}</style></head><body class="hb-body"><header class="toolbar"><a class="brand" href="#page-01"><span class="brand-mark" aria-hidden="true">家</span><span>每周家庭会议<small>围坐一桌 · 一起成长</small></span></a><div class="export-actions"><button class="primary" id="export-pdf" type="button" title="在打印窗口选择另存为 PDF；颜色由打印设置决定">导出 PDF</button><a href="{stem}.docx" download>下载可编辑 Word</a><button id="print" type="button">直接打印</button></div></header><nav class="hb-nav" aria-label="手册章节">{nav}</nav><main class="hb-main">{''.join(pages)}</main><script>document.querySelectorAll('#print,#export-pdf').forEach(button=>button.addEventListener('click',async()=>{{if(document.fonts)await document.fonts.ready;window.print();}}));</script></body></html>'''
    target=out/(stem+'.html');target.write_text(doc,encoding='utf8',newline='\n');return target

def create_manual_docx(data,out,stem):
    from docx import Document
    from docx.shared import Mm,Pt,RGBColor
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from docx.enum.text import WD_ALIGN_PARAGRAPH,WD_TAB_ALIGNMENT
    from docx.enum.table import WD_ROW_HEIGHT_RULE,WD_CELL_VERTICAL_ALIGNMENT
    from toolkit_layout import font,para,margins
    doc=Document();s=doc.sections[0];s.page_width=Mm(210);s.page_height=Mm(297)
    s.top_margin=Mm(12);s.bottom_margin=Mm(12);s.left_margin=Mm(15);s.right_margin=Mm(15);s.footer_distance=Mm(6)
    for style in doc.styles:
        if style.type==1:
            style.font.name='微软雅黑';style.font.color.rgb=RGBColor.from_string('222222')
        if style._element.pPr is not None:
            for node in list(style._element.pPr):
                if node.tag in (qn('w:pBdr'),qn('w:shd')):style._element.pPr.remove(node)
    doc.styles['Normal'].font.size=Pt(10)
    def line(parent,text,size=10,bold=False,before=0,after=0,leading=14.8,name='微软雅黑',keep=False,p=None):
        p=p if p is not None else parent.add_paragraph();para(p,before,after,leading,keep)
        font(p.add_run(text),size,bold,'222222',name);return p
    def shade(element,fill):
        pr=element._tc.get_or_add_tcPr() if hasattr(element,'_tc') else element._p.get_or_add_pPr()
        shd=OxmlElement('w:shd');shd.set(qn('w:fill'),fill);pr.append(shd)
    def plain_table(parent,cols,widths):
        t=parent.add_table(rows=1,cols=cols);t.autofit=False
        pr=t._tbl.tblPr;b=OxmlElement('w:tblBorders')
        for edge in ('top','left','bottom','right','insideH','insideV'):
            e=OxmlElement('w:'+edge);e.set(qn('w:val'),'nil');b.append(e)
        pr.append(b)
        for c,w in zip(t.columns,widths):c.width=Mm(w)
        for c,w in zip(t.rows[0].cells,widths):c.width=Mm(w)
        t.rows[0]._tr.get_or_add_trPr().append(OxmlElement('w:cantSplit'))
        return t
    def cards(rows,page_number):
        for offset in range(0,len(rows),2):
            t=plain_table(doc,3,[87,6,87]);cells=t.rows[0].cells
            t.rows[0].height=Mm({'01':46,'02':39,'03':44,'04':46}[page_number])
            t.rows[0].height_rule=WD_ROW_HEIGHT_RULE.AT_LEAST
            margins(cells[1],0,0,0,0)
            for cell,row in zip([cells[0],cells[2]],rows[offset:offset+2]):
                _,title,body=row;shade(cell,'F3F3F3');margins(cell,190,190,190,190)
                cell.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
                para(cell.paragraphs[0],line=1,keep=True)
                ht=plain_table(cell,2,[56,23])
                for hc in ht.rows[0].cells:margins(hc,0,0,0,0)
                line(ht.cell(0,0),title,11,True,leading=16,keep=True,p=ht.cell(0,0).paragraphs[0])
                p=ht.cell(0,1).paragraphs[0];para(p,line=28,keep=True)
                # Decorative drawing only; all substantive text stays native and editable.
                p.add_run().add_picture(str(ASSETS/'handbook-scenes'/f'scene-{scene_for(title)}.png'),width=Mm(21))
                para(cell.paragraphs[-1],line=1,after=2,keep=True)
                description,speech=split_speech(body)
                line(cell,description,10.5,after=5 if speech else 0,leading=16.5,keep=bool(speech))
                if speech:
                    p=line(cell,speech,11,leading=16,name='楷体');shade(p,'FFFFFF')
                    p.paragraph_format.left_indent=Mm(1);p.paragraph_format.right_indent=Mm(1)
            # Required spacer paragraph after each paired row.
            line(doc,'',1,leading=4,after=6)
    foot=s.footer.paragraphs[0];para(foot,line=10)
    foot.paragraph_format.tab_stops.add_tab_stop(Mm(180),WD_TAB_ALIGNMENT.RIGHT)
    font(foot.add_run(data['byline']+'\t'),7.5,False,'666666')
    field=OxmlElement('w:fldSimple');field.set(qn('w:instr'),'PAGE');foot._p.append(field)
    for index,page in enumerate(data['pages']):
        meta=line(doc,data['title']+' · '+data['family'],8,after=6,leading=12,keep=True)
        meta.paragraph_format.page_break_before=bool(index)
        line(doc,page['number']+'  '+page['title'],21,True,after=4,leading=28,name='华文中宋',keep=True)
        line(doc,page['subtitle'],9,after=7,leading=14,keep=True)
        for kind,rows in groups(page):
            if kind=='cards':cards(rows,page['number']);continue
            _,title,body=rows[0]
            line(doc,title,10.5,True,before=3,after=3,leading=15,keep=True)
            if not body:continue
            if kind=='record':
                for text in body.split('\n'):line(doc,text,10,leading=29)
            else:
                p=line(doc,body,9.5 if kind in ('lead','note') else 10,after=5,leading=14.5,name='楷体' if kind=='quote' else '微软雅黑')
                if kind=='quote':p.paragraph_format.left_indent=Mm(3)
    doc.core_properties.title=data['title'];doc.core_properties.author='阿昌';doc.core_properties.subject='方案B：情境分镜与话语提示；黑白打印稿'
    target=out/(stem+'.docx');doc.save(target);return target
