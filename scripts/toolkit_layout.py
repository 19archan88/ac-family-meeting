from pathlib import Path
import html
import json
from docx import Document
from docx.enum.section import WD_ORIENT
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT, WD_ROW_HEIGHT_RULE
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_TAB_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Mm, Pt, RGBColor


INK='2B414C';TEXT='47565D';MUTED='586560';ACCENT='8E4E31';LINE='D9D4CB'
BODY='微软雅黑';SERIF='华文中宋'

def font(run,size=11,bold=False,color=TEXT,name=BODY):
    run.font.name=name;run.font.size=Pt(size);run.font.bold=bold;run.font.color.rgb=RGBColor.from_string(color)
    f=run._element.get_or_add_rPr().get_or_add_rFonts()
    for tag in ('ascii','hAnsi','eastAsia','cs'):f.set(qn('w:'+tag),name)
    return run

def para(p,before=0,after=0,line=15.5,keep=False):
    f=p.paragraph_format;f.space_before=Pt(before);f.space_after=Pt(after);f.line_spacing=Pt(line)
    f.keep_together=True;f.keep_with_next=keep;f.widow_control=True
    grid=OxmlElement('w:snapToGrid');grid.set(qn('w:val'),'0');p._p.get_or_add_pPr().append(grid)

def borders(table,color=LINE,size=4,outer=True):
    pr=table._tbl.tblPr;b=OxmlElement('w:tblBorders')
    for edge in ('top','left','bottom','right','insideH','insideV'):
        node=OxmlElement('w:'+edge);node.set(qn('w:val'),'single');node.set(qn('w:sz'),str(size));node.set(qn('w:color'),color)
        b.append(node)
    pr.append(b)

def margins(cell,top=120,start=150,bottom=120,end=150):
    m=OxmlElement('w:tcMar')
    for edge,value in [('top',top),('start',start),('bottom',bottom),('end',end)]:
        n=OxmlElement('w:'+edge);n.set(qn('w:w'),str(value));n.set(qn('w:type'),'dxa');m.append(n)
    cell._tc.get_or_add_tcPr().append(m)

def create_docx(DATA, OUT, STEM):
    doc=Document();section=doc.sections[0]
    section.orientation=WD_ORIENT.LANDSCAPE;section.page_width=Mm(297);section.page_height=Mm(210)
    section.top_margin=Mm(11);section.bottom_margin=Mm(10);section.left_margin=Mm(14);section.right_margin=Mm(14)
    section.header_distance=Mm(4);section.footer_distance=Mm(4)
    normal=doc.styles['Normal'];normal.font.name=BODY;normal.font.size=Pt(11);normal.font.color.rgb=RGBColor.from_string(TEXT)
    normal.paragraph_format.space_after=Pt(0)
    for style_name in ('Title','Heading 1','Heading 2'):
        style=doc.styles[style_name];style.font.name=SERIF;style.font.color.rgb=RGBColor.from_string(INK)
        if style._element.pPr is not None:
            for node in list(style._element.pPr):
                if node.tag in (qn('w:pBdr'),qn('w:shd')):style._element.pPr.remove(node)
    title=doc.add_paragraph(style='Title');para(title,after=5,line=30,keep=True)
    font(title.add_run(DATA['title']),25,True,INK,SERIF)
    meta=doc.add_paragraph();para(meta,after=6,line=14,keep=True)
    meta.paragraph_format.tab_stops.add_tab_stop(Mm(269),WD_TAB_ALIGNMENT.RIGHT)
    font(meta.add_run(DATA['family']+'  ·  '+DATA['rhythm']),9.5,color=MUTED)
    font(meta.add_run('\t'+DATA['fields']),9.5,color=MUTED)
    prep=doc.add_paragraph();para(prep,after=9,line=16,keep=True)
    font(prep.add_run('会前准备  '),10.5,True,ACCENT)
    font(prep.add_run(DATA['preparation']),10.5)

    grid=doc.add_table(rows=3,cols=3);grid.alignment=WD_TABLE_ALIGNMENT.CENTER;grid.autofit=False
    widths=[Mm(269/3)]*3
    for col,width in zip(grid.columns,widths):col.width=width
    borders(grid)
    for i,step in enumerate(DATA['steps']):
        number,label,timing,action,speech=step;cell=grid.cell(i//3,i%3);cell.width=widths[i%3]
        cell.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.TOP;margins(cell)
        row=grid.rows[i//3];row.height=Mm(31);row.height_rule=WD_ROW_HEIGHT_RULE.AT_LEAST
        rp=row._tr.get_or_add_trPr()
        if rp.find(qn('w:cantSplit')) is None:rp.append(OxmlElement('w:cantSplit'))
        heading=cell.paragraphs[0];para(heading,after=5,line=21,keep=True)
        heading.paragraph_format.tab_stops.add_tab_stop(Mm(269/3-10.6),WD_TAB_ALIGNMENT.RIGHT)
        font(heading.add_run(number+' '),17,False,ACCENT,'Georgia')
        font(heading.add_run(label),13,True,INK,SERIF)
        font(heading.add_run('\t'+timing),9,color=MUTED)
        p=cell.add_paragraph();para(p,after=4,line=15.5,keep=True);font(p.add_run(action),11)
        p=cell.add_paragraph();para(p,line=15.5);font(p.add_run(speech),11,color=INK,name='宋体')
    gap=doc.add_paragraph();para(gap,line=5,after=4);font(gap.add_run(''),1)
    support=doc.add_table(rows=1,cols=3);support.autofit=False;support.alignment=WD_TABLE_ALIGNMENT.CENTER
    for col,width in zip(support.columns,widths):col.width=width
    borders(support,size=3)
    for cell,(label,text,note),width in zip(support.rows[0].cells,DATA['supports'],widths):
        cell.width=width;margins(cell,top=105,bottom=105)
        p=cell.paragraphs[0];para(p,after=4,line=16,keep=True);font(p.add_run(label),11,True,INK,SERIF)
        p=cell.add_paragraph();para(p,after=3,line=14.5,keep=True);font(p.add_run(text),10.5)
        p=cell.add_paragraph();para(p,line=14.5);font(p.add_run(note),10.5)
    p=doc.add_paragraph();para(p,before=7,line=15,after=5);font(p.add_run(DATA['closing']),10.5,color=INK)
    p=doc.add_paragraph();para(p,line=12);p.alignment=WD_ALIGN_PARAGRAPH.RIGHT;font(p.add_run(DATA['byline']),8.5,color=MUTED)
    doc.core_properties.title=DATA['title'];doc.core_properties.author='阿昌';doc.core_properties.subject='家庭共用的常规会议桌边流程'
    target=OUT/(STEM+'.docx');doc.save(target);return target

def create_html(DATA, OUT, STEM):
    esc=html.escape
    steps=''.join(f'<section class="step"><div class="step-head"><span class="num">{n}</span><h2>{esc(label)}</h2><span class="time">{esc(t)}</span></div><p class="action">{esc(action)}</p><p class="speech">{esc(speech)}</p></section>' for n,label,t,action,speech in DATA['steps'])
    support=''.join(f'<section><h2>{esc(label)}</h2><p>{esc(text)}</p><p>{esc(note)}</p></section>' for label,text,note in DATA['supports'])
    css=(Path(__file__).resolve().parents[1]/'assets/toolkit/toolkit.css').read_text(encoding='utf-8')
    page=f'''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="referrer" content="no-referrer"><title>{esc(DATA['title'])}</title><style>{css}</style></head><body>
<div class="toolbar"><p>桌边查阅 · 打印优先</p><div class="actions"><a class="primary" href="{STEM}.pdf" download>下载打印 PDF</a><a href="{STEM}.docx" download>下载可编辑 Word</a><button id="print" type="button">直接打印</button></div></div>
<main class="paper"><h1>{esc(DATA['title'])}</h1><div class="meta"><span>{esc(DATA['family'])} · {esc(DATA['rhythm'])}</span><span>{esc(DATA['fields'])}</span></div><p class="preparation"><strong>会前准备</strong>{esc(DATA['preparation'])}</p><div class="steps">{steps}</div><div class="support">{support}</div><p class="closing">{esc(DATA['closing'])}</p><p class="byline">{esc(DATA['byline'])}</p></main>
<script>document.getElementById('print').addEventListener('click',async()=>{{if(document.fonts)await document.fonts.ready;window.print();}});</script></body></html>'''
    target=OUT/(STEM+'.html');target.write_text(page,encoding='utf-8',newline='\n');return target

def create_manual_docx(DATA, OUT, STEM):
    from handbook_layout import create_manual_docx as render
    return render(DATA, OUT, STEM)


def create_manual_html(DATA, OUT, STEM):
    from handbook_layout import create_manual_html as render
    return render(DATA, OUT, STEM)
