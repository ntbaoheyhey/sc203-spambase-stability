"""Build Word from the audited Markdown, using the bundled document runtime."""
import re
from pathlib import Path
from docx import Document
from docx.shared import Cm, Pt, RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

ROOT = Path(__file__).resolve().parents[1]


def clean(text):
    return text.replace('**', '').replace('`', '')


def build():
    doc = Document()
    section = doc.sections[0]
    section.page_height, section.page_width = Cm(29.7), Cm(21)
    section.top_margin = section.bottom_margin = Cm(1.8)
    section.left_margin = section.right_margin = Cm(2)
    style = doc.styles['Normal']
    style.font.name = 'Arial'; style.font.size = Pt(10)
    style.paragraph_format.space_after = Pt(6)
    style.paragraph_format.line_spacing = 1.08
    for name, size in [('Title', 20), ('Heading 1', 14), ('Heading 2', 11)]:
        s = doc.styles[name]; s.font.name = 'Arial'; s.font.size = Pt(size)
        s.font.color.rgb = RGBColor(0, 0, 0)
        s.paragraph_format.space_before = Pt(10); s.paragraph_format.space_after = Pt(6)
    doc.styles['Caption'].font.color.rgb = RGBColor(0, 0, 0)
    doc.styles['Caption'].font.size = Pt(9)
    footer = section.footer.paragraphs[0]
    footer.add_run('SC203 MSR  |  ').font.size = Pt(8)
    field = OxmlElement('w:fldSimple'); field.set(qn('w:instr'), 'PAGE'); footer._p.append(field)
    lines = (ROOT/'report/report.md').read_text().splitlines()
    i = 0
    while i < len(lines):
        line = lines[i].strip(); i += 1
        if not line:
            continue
        if line.startswith('# '):
            doc.add_paragraph(line[2:], 'Title')
        elif line.startswith('## '):
            title = line[3:]
            p = doc.add_heading(title, 1)
            if title in ['Phương pháp', 'Phân tích thất bại', 'Kết luận']:
                p.paragraph_format.page_break_before = True
        elif line.startswith('!['):
            match = re.match(r'!\[(.*?)\]\((.*?)\)', line)
            p = doc.add_paragraph(); p.paragraph_format.keep_with_next = True
            p.add_run().add_picture(str(ROOT/'report'/match[2]), width=Cm(16.8))
        elif line.startswith('|'):
            rows = [line]
            while i < len(lines) and lines[i].strip().startswith('|'):
                rows.append(lines[i].strip()); i += 1
            rows = [r for r in rows if not re.fullmatch(r'[|:\s-]+', r)]
            values = [[clean(c.strip()) for c in r.strip('|').split('|')] for r in rows]
            t = doc.add_table(rows=0, cols=len(values[0])); t.style = 'Light Shading Accent 1'
            t.autofit = False
            widths = [4.2, 3, 6.4, 3.2]
            if values[0][0] == 'Contrast':
                widths = [6.0, 2.7, 2.5, 5.6]
            elif values[0][0] == 'Control':
                widths = [5.0, 3.5, 3.5, 4.8]
            for j, data in enumerate(values):
                cells = t.add_row().cells
                pr = t.rows[-1]._tr.get_or_add_trPr(); pr.append(OxmlElement('w:cantSplit'))
                if j == 0:
                    pr.append(OxmlElement('w:tblHeader'))
                for k, (cell, value) in enumerate(zip(cells, data)):
                    cell.width = Cm(widths[k]); cell.text = value
                    for p in cell.paragraphs:
                        p.paragraph_format.space_after = Pt(3)
                        for r in p.runs:
                            r.font.size = Pt(8.5); r.bold = j == 0
        else:
            is_ref = bool(re.match(r'^\[\d+\]', line))
            p = doc.add_paragraph(clean(line[2:] if line.startswith('- ') else line), 'List Bullet' if line.startswith('- ') else None)
            if is_ref:
                for run in p.runs:
                    run.font.size = Pt(9)
            if line.startswith('Hình '):
                p.style = doc.styles['Caption']
    doc.core_properties.title = 'Khi nào phục hồi giúp hay hại trong Music Source Restoration'
    doc.core_properties.author = 'Nhóm SC203'
    doc.core_properties.subject = 'Phân tích thăm dò và giới hạn nghiên cứu MSR'
    for element in [doc.styles._element, doc._element]:
        for border in list(element.iter(qn('w:pBdr'))):
            border.getparent().remove(border)
    output = ROOT/'report/Bao_cao_SC203_MSR.docx'; doc.save(output)
    print(output.name)


if __name__ == '__main__':
    build()
