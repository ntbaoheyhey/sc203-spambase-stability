"""CSV-backed retrospective reporting, with independently rebuilt provenance.

No inference, selection, bootstrap rerun, or edits to historical results occur here.
"""
import csv
from decimal import Decimal
import hashlib
import json
from pathlib import Path
import re
import zipfile
import xml.etree.ElementTree as ET

from msr_lab.publication import references, audit_publication
from msr_lab.report_checks import claim_scan, limitations_audit

ROOT = Path(__file__).resolve().parents[2]
STATS = 'results/v2/pilot-reanalysis/statistics.csv'
PAIRS = 'results/v2/pilot-reanalysis/paired_differences.csv'
ORDER = 'results/v2/order-validation-20261102/analysis/summary.csv'
DEMO = 'results/v2/pilot-reanalysis/demo_stems.csv'
CONTROL = 'results/v2/keyboards-control-20261102/measurements.csv'
STATUS = 'retrospective_exploratory_NOT_confirmatory'
TOKEN = re.compile(r'\{\{([a-z_]+)\}\}')
NUMBER = re.compile(r'[-+]?\d+(?:\.\d+)?(?:[eE][-+]?\d+)?')
TOLERANCE = Decimal('0.000001')
PRODUCERS = {
    STATS: 'python scripts/reproduce.py --out <fresh-analysis-dir>',
    PAIRS: 'python scripts/reproduce.py --out <fresh-analysis-dir>',
    DEMO: 'python scripts/reproduce.py --out <fresh-analysis-dir>',
    ORDER: 'python scripts/analyze_order_validation.py --out <fresh-analysis-dir>',
    CONTROL: 'python scripts/run_keyboard_control.py (historical; do not rerun for reporting)',
}


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


class Values:
    """Each display token has exactly one source row and one source column."""

    def __init__(self, root):
        self.root, self.facts, self.inputs = Path(root), {}, {}

    def add(self, key, source, selector, column, decimals=6, text=False):
        path = self.root / source
        with path.open(newline='') as stream:
            selected = [(i, row) for i, row in enumerate(csv.DictReader(stream), 2)
                        if all(row[k] == v for k, v in selector.items())]
        if len(selected) != 1:
            raise ValueError(f'{source}: expected one row for {selector}, got {len(selected)}')
        row_number, row = selected[0]
        value = row[column]
        display = value if text else format(Decimal(value), f'.{decimals}f')
        if not text and (not Decimal(value).is_finite()
                         or abs(Decimal(display) - Decimal(value)) > TOLERANCE):
            raise ValueError(f'{key}: nonfinite or inaccurate display')
        if key in self.facts:
            raise ValueError(f'Duplicate fact: {key}')
        self.inputs[source] = digest(path)
        self.facts[key] = dict(key=key, source_csv=source, source_sha256=self.inputs[source],
                               row_number=row_number, selector=selector, column=column,
                               value=value, display=display, numeric=not text,
                               status=STATUS, producer_command=PRODUCERS[source])


def collect(root=ROOT):
    values = Values(root)
    groups = [('val_all', 'validation', 'ALL'), ('val_clean', 'validation', 'DT0'),
              ('val_noise', 'validation', 'DT4'), ('val_reverb', 'validation', 'DT6'),
              ('test_all', 'test', 'ALL'), ('test_nonblind', 'test', 'non-blind'),
              ('test_streaming', 'test', 'streaming')]
    columns = {'mean': 'mean_delta_db', 'low': 'ci_low_db', 'high': 'ci_high_db',
               'holm': 'holm_p', 'n': 'n_clips', 'positive': 'positive_clips'}
    for key, split, condition in groups:
        selector = dict(split=split, condition=condition, contrast='full-base', seed='203')
        for suffix, column in columns.items():
            values.add(f'{key}_{suffix}', STATS, selector, column,
                       decimals=0 if suffix in {'n', 'positive'} else 6)
        values.add(f'{key}_condition', STATS, selector, 'condition', text=True)
    selector = dict(split='validation', condition='ALL', contrast='full-base', seed='203')
    values.add('bootstrap_seed', STATS, selector, 'seed', decimals=0)
    values.add('bootstrap_repeats', STATS, selector, 'repeats', decimals=0)
    for suffix in ['min', 'max']:
        values.add(f'val_leave_{suffix}', STATS, selector, f'leave_one_group_out_{suffix}_db')
    selector = dict(split='validation', clip_id='215_DT0', contrast='full-base')
    values.add('worst_clip', PAIRS, selector, 'clip_id', text=True)
    values.add('worst_delta', PAIRS, selector, 'delta_si_sdr_db')
    for key, contrast in [('denoise', 'denoise_after-pre'), ('dereverb', 'dereverb_before-post'),
                          ('reverse', 'reverse_full-full')]:
        selector = dict(condition='ALL', contrast=contrast)
        values.add(f'order_{key}_mean', ORDER, selector, 'mean_delta_db')
        values.add(f'order_{key}_n', ORDER, selector, 'n_clips', decimals=0)
    values.add('keyboard_rms', DEMO, dict(stem='keyboards'), 'rms_dbfs')
    values.add('keyboard_peak', DEMO, dict(stem='keyboards'), 'peak', decimals=10)
    for key, method in [('direct', 'direct_key'), ('denoised', 'denoise_then_key')]:
        values.add(f'control_{key}_rms', CONTROL, dict(method=method), 'rms_dbfs')
        values.add(f'control_{key}_score', CONTROL, dict(method=method), 'si_sdr_db')
    return values


def tex_escape(value):
    return ''.join({'_': r'\_', '%': r'\%', '&': r'\&', '#': r'\#',
                    '{': r'\{', '}': r'\}'}.get(c, c) for c in value)


def render(template, values, tex=False):
    """Reject untraced literals, including digits embedded in clip/condition IDs."""
    if re.search(r'\d', TOKEN.sub('', template)):
        raise ValueError('Untraced numeric literal in report template')
    occurrences, parts, offset = [], [], 0
    for match in TOKEN.finditer(template):
        parts.append(template[offset:match.start()])
        key = match.group(1)
        fact = values.facts[key]
        display = tex_escape(fact['display']) if tex else fact['display']
        start = sum(map(len, parts))
        parts.append(display)
        occurrences.append(dict(key=key, start=start, end=start + len(display), display=display))
        offset = match.end()
    parts.append(template[offset:])
    text = ''.join(parts)
    if '{{' in text or '}}' in text:
        raise ValueError('Unresolved report placeholder')
    return text, occurrences


def documents(root=ROOT):
    values = collect(root)
    outputs, occurrences = {}, {}
    for name, template, tex in [('main.tex', 'main.tex.in', True),
                                 ('report.vi.md', 'report.vi.md.in', False)]:
        outputs[name], occurrences[name] = render(
            (Path(root) / 'templates/paper' / template).read_text(), values, tex)
    used = {o['key'] for items in occurrences.values() for o in items}
    facts = {key: value for key, value in values.facts.items() if key in used}
    return outputs, dict(schema=1, status=STATUS, tolerance=str(TOLERANCE),
                        inputs=values.inputs, facts=facts, occurrences=occurrences)


def markdown_blocks(text):
    """A small explicit report dialect, shared by authoring and Word verification."""
    blocks = []
    for line in text.splitlines():
        line = re.sub(r'\[cite:([^]]+)\]', lambda m: '[' + m.group(1).replace(',', ', ') + ']', line)
        if not line.strip() or re.fullmatch(r'[|:\s-]+', line):
            continue
        if line.startswith('|'):
            blocks.append(('row', [c.strip() for c in line.strip('|').split('|')]))
        else:
            blocks.append(('title' if line.startswith('# ') else
                           'heading' if line.startswith('## ') else 'paragraph',
                           [re.sub(r'^#+ ', '', line)]))
    return blocks


def write_word(text, path, bibliography=""):
    text += "\n" + bibliography
    from docx import Document
    from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from docx.shared import Cm, Pt, RGBColor

    doc = Document()
    section = doc.sections[0]
    section.page_width, section.page_height = Cm(21), Cm(29.7)
    section.top_margin = section.bottom_margin = Cm(1.8)
    section.left_margin = section.right_margin = Cm(1.8)
    for name, size in [('Normal', 10), ('Title', 19), ('Heading 1', 13)]:
        style = doc.styles[name]
        style.font.name, style.font.size = 'Arial', Pt(size)
        style.font.color.rgb = RGBColor(0, 0, 0)
        style.paragraph_format.space_after = Pt(6)
        style.paragraph_format.line_spacing = 1.08
    table = None
    blocks = markdown_blocks(text)
    for index, (kind, content) in enumerate(blocks):
        if kind != 'row':
            after_table = table is not None
            table = None
            paragraph = doc.add_paragraph(content[0], {'title': 'Title', 'heading': 'Heading 1',
                                                      'paragraph': 'Normal'}[kind])
            if after_table:
                paragraph.paragraph_format.space_before = Pt(6)
            continue
        header = table is None
        if header:
            doc.paragraphs[-1].paragraph_format.keep_with_next = True
            table = doc.add_table(rows=0, cols=len(content))
            table.autofit = False
            widths = {6: [5.2, 1.2, 3.0, 3.0, 3.0, 2.0],
                      3: [10.4, 1.0, 6.0], 4: [6.2, 3.8, 3.8, 3.6]}[len(content)]
            for column, width in zip(table.columns, widths):
                column.width = Cm(width)
        row = table.add_row()
        props = row._tr.get_or_add_trPr()
        props.append(OxmlElement('w:cantSplit'))
        if header:
            props.append(OxmlElement('w:tblHeader'))
        for i, (cell, value) in enumerate(zip(row.cells, content)):
            cell.width, cell.text = Cm(widths[i]), value
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            properties = cell._tc.get_or_add_tcPr()
            borders = OxmlElement('w:tcBorders')
            for edge in ['top', 'left', 'bottom', 'right']:
                border = OxmlElement('w:' + edge)
                for key, val in [('val', 'single'), ('sz', '4'), ('color', 'D9D9D9')]:
                    border.set(qn('w:' + key), val)
                borders.append(border)
            properties.append(borders)
            if header:
                shading = OxmlElement('w:shd')
                shading.set(qn('w:fill'), 'DCE6F1')
                properties.append(shading)
            for paragraph in cell.paragraphs:
                paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT if i == 0 else WD_ALIGN_PARAGRAPH.CENTER
                paragraph.paragraph_format.space_before = Pt(4)
                paragraph.paragraph_format.space_after = Pt(4)
                paragraph.paragraph_format.keep_with_next = (
                    index + 1 < len(blocks) and blocks[index + 1][0] == 'row')
                for run in paragraph.runs:
                    run.font.size, run.bold = Pt(9), header
    doc.core_properties.title = 'Phục hồi và tách nguồn âm nhạc qua phân tích thăm dò'
    doc.core_properties.author = 'Nhóm nghiên cứu SC'
    doc.core_properties.subject = STATUS
    for element in [doc.styles._element, doc._element]:
        for border in list(element.iter(qn('w:pBdr'))):
            border.getparent().remove(border)
    doc.save(path)


def word_text(path):
    """Read every visible text node, including tables, headers and hidden additions."""
    ns = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
    with zipfile.ZipFile(path) as archive:
        main = ET.fromstring(archive.read('word/document.xml'))
        paragraphs = [''.join(t.text or '' for t in p.iter(ns + 't'))
                      for p in main.iter(ns + 'p')]
        extras = []
        for name in archive.namelist():
            if name.startswith('word/') and name.endswith('.xml') and name != 'word/document.xml':
                extras += [t.text for t in ET.fromstring(archive.read(name)).iter(ns + 't') if t.text]
    return [p for p in paragraphs if p], extras


def audit(root=ROOT):
    root = Path(root)
    result = dict(numbers_pass=False, unsupported_claims=[], limitations_pass=False,
                  build_qa_review_pass=False, errors=[], tolerance=str(TOLERANCE),
                  scope='Current generated paper and Word; immutable legacy reports excluded explicitly',
                  pending_checks=['J PDF build, visual QA and self-review'])
    try:
        outputs, expected = documents(root)
        pointer = json.loads((root / 'paper/generated.json').read_text())
        relative = Path(pointer['output_dir'])
        if relative.is_absolute() or '..' in relative.parts or relative.parts[:2] != ('results', 'v3'):
            raise ValueError('Invalid artifact directory')
        folder = root / relative
        actual = json.loads((folder / 'provenance.json').read_text())
        if actual != expected:
            result['errors'].append('Provenance differs from current CSV/template reconstruction')
        errors = []
        for name, text in outputs.items():
            if (folder / name).read_text() != text:
                errors.append(f'{name}: differs from CSV-generated content')
        if (root / 'paper/main.tex').read_text() != outputs['main.tex']:
            errors.append('paper/main.tex: differs from CSV-generated content')
        bibliography = references(root, outputs['main.tex'], outputs['report.vi.md'])
        actual_word, extras = word_text(folder / 'Bao_cao_MSR.docx')
        expected_word = [cell for _, cells in markdown_blocks(outputs['report.vi.md'] + '\n' + bibliography['word_markdown']) for cell in cells]
        if actual_word != expected_word or extras:
            errors.append('Word text differs from CSV-generated Vietnamese report')
        with (folder / 'paper_values.csv').open(newline='') as stream:
            csv_facts = list(csv.DictReader(stream))
        if csv_facts != fact_rows(expected):
            errors.append('paper_values.csv differs from reconstructed facts')
        run = json.loads((folder / 'run.json').read_text())
        if run['status'] != 'completed' or not run['command'] or run['elapsed_seconds'] is None:
            errors.append('Missing completed generator run receipt')
        required = {*outputs, 'Bao_cao_MSR.docx', 'provenance.json', 'paper_values.csv', 'run.json'}
        if set(pointer['artifacts']) != required or pointer.get('status') != STATUS:
            errors.append('Incomplete artifact manifest or missing exploratory status')
        for name, checksum in pointer['artifacts'].items():
            if name not in required:
                continue
            if digest(folder / name) != checksum:
                errors.append(f'{name}: artifact hash differs')
        result['errors'].extend(errors)
        paper_text = (root / 'paper/main.tex').read_text()
        result['unsupported_claims'] = claim_scan(paper_text + '\n' + '\n'.join(actual_word))
        result['facts_checked'] = len(expected['facts'])
        result['occurrences_checked'] = {name: len(items) for name, items in expected['occurrences'].items()}
        result['source_csvs'] = expected['inputs']
        result['max_absolute_error'] = max(float(abs(Decimal(f['value']) - Decimal(f['display'])))
                                          for f in expected['facts'].values() if f['numeric'])
        result['numbers_pass'] = not result['errors']
        result['limitations_checks'] = limitations_audit(outputs, expected['facts'])
        result['limitations_pass'] = (result['numbers_pass'] and not result['unsupported_claims']
                                      and all(c['passed'] for c in result['limitations_checks']))
    except (OSError, ValueError, KeyError, zipfile.BadZipFile, ET.ParseError) as exc:
        result['errors'].append(f'{type(exc).__name__}: {exc}')
    if 'bibliography' in locals():
        result['publication'] = audit_publication(root, folder, bibliography)
        result['pending_checks'] = result['publication']['pending']
    result['G'] = 'PASS' if result['numbers_pass'] else 'FAIL'
    result['H'] = 'PASS' if result['limitations_pass'] else 'FAIL'
    return result


def fact_rows(provenance):
    return [{key: str(f[key]) for key in ['key', 'source_csv', 'source_sha256', 'row_number',
                                         'column', 'value', 'display', 'status', 'producer_command']}
            for f in provenance['facts'].values()]
