"""Versioned renderer for the full-cohort manuscript, with an accurate footer."""
from common import *
import argparse
import html
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from pypdf import PdfReader


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--source', required=True)
    parser.add_argument('--output', required=True)
    parser.add_argument('--name', required=True)
    parser.add_argument('--font-size', type=float, default=9.1)
    parser.add_argument('--leading', type=float, default=12.5)
    args = parser.parse_args()
    assert re.fullmatch(r'[a-z0-9-]+', args.name)
    params = vars(args)
    ctx = launch(args.name, 'scripts/v15/render_full_cohort_manuscript.py', device='local-report', parameters=params)
    guard = mutex('paper-render')
    source, output = Path(args.source), Path(args.output)
    assert not output.exists()
    fonts = Path(os.environ['SC203_REPORT_FONT_DIR'])
    for label, suffix in [('Paper',''),('Paper-Bold','-Bold')]:
        pdfmetrics.registerFont(TTFont(label,str(fonts/('DejaVuSans'+suffix+'.ttf'))))
    pdfmetrics.registerFontFamily('Paper',normal='Paper',bold='Paper-Bold',italic='Paper',boldItalic='Paper-Bold')
    ink, muted, pale = colors.HexColor('#17324D'), colors.HexColor('#496076'), colors.HexColor('#F1F5F8')
    styles = {
        'body':ParagraphStyle('body',fontName='Paper',fontSize=args.font_size,leading=args.leading,spaceAfter=7,textColor=ink),
        'title':ParagraphStyle('title',fontName='Paper-Bold',fontSize=23,leading=29,spaceAfter=17,textColor=ink),
        'section':ParagraphStyle('section',fontName='Paper-Bold',fontSize=16,leading=21,spaceAfter=13,textColor=ink),
        'sub':ParagraphStyle('sub',fontName='Paper-Bold',fontSize=10.4,leading=14,spaceAfter=7,spaceBefore=5,textColor=ink,keepWithNext=True),
        'cell':ParagraphStyle('cell',fontName='Paper',fontSize=7.5,leading=10.2,textColor=ink),
        'head':ParagraphStyle('head',fontName='Paper-Bold',fontSize=7.5,leading=10.2,textColor=colors.white),
        'ref':ParagraphStyle('ref',fontName='Paper',fontSize=7.4,leading=9.7,spaceAfter=5,textColor=muted),
    }
    def fmt(text):
        text = html.escape(text.replace('—','-').replace('–','-').replace('‑','-'))
        text = re.sub(r'\*\*(.*?)\*\*',r'<b>\1</b>',text)
        text = re.sub(r'`([^`]+)`',r'\1',text)
        return text
    lines = source.read_text().splitlines()
    width = A4[0]-88
    flow, i = [], 0
    while i < len(lines):
        line = lines[i].strip()
        if not line:
            i += 1
            continue
        if line == '<!-- PAGEBREAK -->':
            flow.append(PageBreak()); i += 1; continue
        if line.startswith('|'):
            data = []
            while i < len(lines) and lines[i].strip().startswith('|'):
                cells = [c.strip() for c in lines[i].strip().strip('|').split('|')]
                i += 1
                if all(re.fullmatch(r'[-:]+',c) for c in cells):
                    continue
                data.append([Paragraph(fmt(c),styles['head' if not data else 'cell']) for c in cells])
            n = len(data[0])
            weights = {7:[1.6,1,1,1,1,1,1],4:[1.35,1,1.7,1.45],2:[1.4,1]}.get(n,[1]*n)
            table = Table(data,colWidths=[width*w/sum(weights) for w in weights],repeatRows=1,hAlign='LEFT')
            table.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),ink),('ROWBACKGROUNDS',(0,1),(-1,-1),[pale,colors.white]),
                ('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),6),('RIGHTPADDING',(0,0),(-1,-1),6),
                ('TOPPADDING',(0,0),(-1,-1),5),('BOTTOMPADDING',(0,0),(-1,-1),5),
                ('LINEBELOW',(0,-1),(-1,-1),0.5,colors.HexColor('#D3DEE7'))]))
            flow.extend([table,Spacer(1,9)]); continue
        matched = False
        for prefix, style in [('# ','title'),('## ','section'),('### ','sub')]:
            if line.startswith(prefix):
                flow.append(Paragraph(fmt(line[len(prefix):]),styles[style])); i += 1; matched = True; break
        if matched:
            continue
        para = [line]; i += 1
        while i < len(lines) and lines[i].strip() and not lines[i].startswith(('#','|','<!--')):
            para.append(lines[i].strip()); i += 1
        text = ' '.join(para)
        flow.append(Paragraph(fmt(text),styles['ref' if re.match(r'\[R\d+\]',text) else 'body']))
    def footer(canvas, doc):
        canvas.saveState(); canvas.setStrokeColor(colors.HexColor('#D3DEE7'))
        canvas.line(44,39,A4[0]-44,39); canvas.setFont('Paper',7.4); canvas.setFillColor(muted)
        canvas.drawString(44,25,'SC203 | Bản thảo nội bộ | R2-alt MPS/CPU - chưa có kết quả nghe')
        canvas.drawRightString(A4[0]-44,25,str(doc.page)); canvas.restoreState()
    output.parent.mkdir(parents=True,exist_ok=True)
    SimpleDocTemplate(str(output),pagesize=A4,leftMargin=44,rightMargin=44,topMargin=40,bottomMargin=53,
        title='Khi giữ nguyên đầu vào đạt điểm tốt hơn - SC203',author='SC203').build(flow,onFirstPage=footer,onLaterPages=footer)
    pages = PdfReader(output).pages
    receipt = OUT/(args.name+'-result.json')
    put(receipt,{'utc':now(),'pages':len(pages),'source':artifact(source),'pdf':artifact(output),
        'page_text_chars':[len(p.extract_text()) for p in pages],'visual_qa':'pending','parameters':params})
    record(ctx,'v15_'+args.name,[output,receipt])
    print(json.dumps({'pdf':str(output),'pages':len(pages)}))


if __name__ == '__main__':
    main()
