"""Render the separate two-page v15 addendum; preserve the v14 delivery."""
import sys
sys.path.insert(0,'scripts/v15')
from common import *
import html
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, PageBreak
from pypdf import PdfReader
ctx=launch('monday-addendum-pdf','scripts/v15/render_addendum_pdf.py',device='local-report');stop()
fontdir=Path(os.environ['SC203_REPORT_FONT_DIR'])
for name,file in [('Brief','DejaVuSans.ttf'),('Brief-Bold','DejaVuSans-Bold.ttf')]:pdfmetrics.registerFont(TTFont(name,str(fontdir/file)))
pdfmetrics.registerFontFamily('Brief',normal='Brief',bold='Brief-Bold',italic='Brief',boldItalic='Brief-Bold')
styles=getSampleStyleSheet()
styles.add(ParagraphStyle(name='BriefBody',fontName='Brief',fontSize=9.2,leading=13.4,spaceAfter=7,textColor=colors.HexColor('#243344')))
styles.add(ParagraphStyle(name='BriefTitle',fontName='Brief-Bold',fontSize=22,leading=28,spaceAfter=16,textColor=colors.HexColor('#16324F')))
styles.add(ParagraphStyle(name='BriefHeading',fontName='Brief-Bold',fontSize=15,leading=21,spaceAfter=13,textColor=colors.HexColor('#16324F')))
styles.add(ParagraphStyle(name='BriefCell',fontName='Brief',fontSize=7.8,leading=11,spaceAfter=0))
styles.add(ParagraphStyle(name='BriefHeadCell',fontName='Brief-Bold',fontSize=7.8,leading=11,textColor=colors.white))
def fmt(t):
 t=t.replace('—','-').replace('–','-').replace('‑','-');t=html.escape(t)
 t=re.sub(r'\*\*(.*?)\*\*',r'<b>\1</b>',t);t=re.sub(r'`([^`]+)`',r'\1',t)
 t=re.sub(r'\[([^\]]+)\]\(([^)]+)\)',r'\1',t)
 return t
source=DOCS/'monday_addendum/ADDENDUM.md';lines=source.read_text().splitlines();flow=[];i=0;width=A4[0]-88
while i<len(lines):
 line=lines[i].strip()
 if not line:i+=1;continue
 if line=='<!-- PAGEBREAK -->':flow.append(PageBreak());i+=1;continue
 if line.startswith('!['):
  path=DOCS/'monday_addendum'/re.search(r'\(([^)]+)\)',line).group(1)
  im=Image(str(path));scale=min(width/im.imageWidth,188/im.imageHeight);im.drawWidth=im.imageWidth*scale;im.drawHeight=im.imageHeight*scale;flow.extend([Spacer(1,4),im,Spacer(1,8)]);i+=1;continue
 if line.startswith('|'):
  data=[]
  while i<len(lines) and lines[i].strip().startswith('|'):
   cells=[x.strip() for x in lines[i].strip().strip('|').split('|')];i+=1
   if all(re.fullmatch(r'[-:]+',x) for x in cells):continue
   data.append([Paragraph(fmt(x),styles['BriefHeadCell' if not data else 'BriefCell']) for x in cells])
  n=len(data[0]);weights={4:[1.4,1,1,1.15],3:[1,2.1,2.1]}.get(n,[1]*n);cols=[width*x/sum(weights) for x in weights]
  tab=Table(data,colWidths=cols,repeatRows=1,hAlign='LEFT');tab.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#16324F')),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.HexColor('#EDF3F7'),colors.white]),('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),7),('RIGHTPADDING',(0,0),(-1,-1),7),('TOPPADDING',(0,0),(-1,-1),6),('BOTTOMPADDING',(0,0),(-1,-1),6),('LINEBELOW',(0,-1),(-1,-1),.5,colors.HexColor('#CDDBE6'))]));flow.extend([tab,Spacer(1,10)]);continue
 if line.startswith('# '):flow.append(Paragraph(fmt(line[2:]),styles['BriefTitle']));i+=1;continue
 if line.startswith('## '):flow.append(Paragraph(fmt(line[3:]),styles['BriefHeading']));i+=1;continue
 paragraph=[line];i+=1
 while i<len(lines) and lines[i].strip() and not lines[i].startswith(('#','|','![','<!--')):paragraph.append(lines[i].strip());i+=1
 flow.append(Paragraph(fmt(' '.join(paragraph)),styles['BriefBody']))
def footer(canvas,doc):
 canvas.saveState();canvas.setStrokeColor(colors.HexColor('#D4DFE7'));canvas.line(44,40,A4[0]-44,40);canvas.setFont('Brief',8);canvas.setFillColor(colors.HexColor('#5B6F80'));canvas.drawString(44,26,'SC203  |  Phụ lục v15  |  Validation thăm dò, R2 chưa hoàn tất');canvas.drawRightString(A4[0]-44,26,str(doc.page));canvas.restoreState()
p=OUT/'local-only/monday-addendum-render.pdf';p.parent.mkdir(parents=True,exist_ok=True);assert not p.exists()
SimpleDocTemplate(str(p),pagesize=A4,leftMargin=44,rightMargin=44,topMargin=40,bottomMargin=53,title='SC203 - Phụ lục kết quả v15',author='SC203').build(flow,onFirstPage=footer,onLaterPages=footer)
reader=PdfReader(p);pages=len(reader.pages);assert pages==2, pages
final=Path('output/pdf/sc203_monday_v15_addendum.pdf');final.parent.mkdir(parents=True,exist_ok=True);assert not final.exists();final.write_bytes(p.read_bytes())
put(OUT/'monday-addendum-pdf-receipt.json',{'utc':now(),'pages':pages,'source':artifact(source),'pdf':artifact(final),'rendering':'ReportLab + embedded DejaVu Sans; visual QA pending','page_text_chars':[len(page.extract_text()) for page in reader.pages]})
record(ctx,'v15_monday_addendum_pdf',[final,OUT/'monday-addendum-pdf-receipt.json'])
print(json.dumps({'pages':pages,'pdf':str(final)}))
