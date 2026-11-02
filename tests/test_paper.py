"""A report can only pass G if both artifacts and every source value still agree."""
import csv
import shutil
import zipfile

import pytest

from msr_lab import paper
from msr_lab.provenance import write_json


@pytest.fixture
def report(tmp_path, request):
    root = tmp_path
    for source in paper.PRODUCERS:
        target = root / source
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(paper.ROOT / source, target)
    shutil.copytree(paper.ROOT / 'templates/paper', root / 'templates/paper')
    if hasattr(request, 'param'):
        name, old, new = request.param
        template = root / 'templates/paper' / name
        assert old in template.read_text()
        template.write_text(template.read_text().replace(old, new))
    (root / 'docs').mkdir()
    shutil.copyfile(paper.ROOT / 'refs.bib', root / 'refs.bib')
    shutil.copyfile(paper.ROOT / 'docs/LIT_LOG.md', root / 'docs/LIT_LOG.md')
    (root / 'paper').mkdir()
    outputs, provenance = paper.documents(root)
    out = root / 'results/v3/fixture-report'
    out.mkdir(parents=True)
    for name, text in outputs.items():
        (out / name).write_text(text)
    (root / 'paper/main.tex').write_text(outputs['main.tex'])
    paper.write_word(outputs['report.vi.md'], out / 'Bao_cao_MSR.docx',
                    paper.references(root, outputs['main.tex'], outputs['report.vi.md'])['word_markdown'])
    write_json(out / 'provenance.json', provenance)
    write_json(out / 'run.json', dict(status='completed', command='fixture', elapsed_seconds=0))
    rows = paper.fact_rows(provenance)
    with (out / 'paper_values.csv').open('w', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    write_json(root / 'paper/generated.json', dict(output_dir='results/v3/fixture-report', status=paper.STATUS,
               artifacts={p.name: paper.digest(p) for p in out.iterdir()}))
    return root, out


def test_csv_and_both_reports_agree_and_every_digit_is_traced(report):
    root, out = report
    result = paper.audit(root)
    assert result['G'] == 'PASS' and result['numbers_pass']
    assert result['unsupported_claims'] == []
    assert result['max_absolute_error'] <= 1e-6
    assert result['facts_checked'] > 50
    outputs, provenance = paper.documents(root)
    for name, text in outputs.items():
        spans = provenance['occurrences'][name]
        assert all(any(o['start'] <= match.start() and match.end() <= o['end'] for o in spans)
                   for match in paper.NUMBER.finditer(text))
        for occurrence in spans:
            assert text[occurrence['start']:occurrence['end']] == occurrence['display']
    facts = provenance['facts']
    assert facts['val_all_mean']['display'] == '-1.300534'
    assert facts['test_all_mean']['display'] == '0.135995'
    assert facts['test_all_holm']['display'] == '0.656250'
    assert facts['worst_clip']['value'] == '215_DT0'
    assert all(f['status'] == paper.STATUS and f['source_csv'].startswith('results/')
               and f['producer_command'] for f in facts.values())
    assert not result['build_qa_review_pass']
    assert result['H'] == 'PASS' and result['limitations_pass']
    assert (out / 'Bao_cao_MSR.docx').is_file()


@pytest.mark.parametrize('target', ['paper/main.tex', 'main.tex', 'report.vi.md',
                                    'paper_values.csv', 'provenance.json', 'run.json'])
def test_manual_artifact_and_receipt_edits_fail(report, target):
    root, out = report
    path = root / target if target.startswith('paper/') else out / target
    text = path.read_text()
    if target == 'run.json':
        text = text.replace('completed', 'running')
    elif target == 'provenance.json':
        text = text.replace('-1.300534', '-9.300534')
    else:
        text += '\nUntraced value 123.456\n'
    path.write_text(text)
    assert not paper.audit(root)['numbers_pass']


def test_source_drift_cannot_be_cleared_by_rehashing_manifest(report):
    root, out = report
    path = root / paper.STATS
    path.write_text(path.read_text().replace('-1.3005343567839485', '-9.3005343567839485'))
    # Even an edited ledger and pointer cannot make stale paper/Word content pass.
    outputs, provenance = paper.documents(root)
    write_json(out / 'provenance.json', provenance)
    assert outputs['main.tex'] != (root / 'paper/main.tex').read_text()
    assert not paper.audit(root)['numbers_pass']


def test_word_only_edit_or_added_header_fails(report):
    root, out = report
    path = out / 'Bao_cao_MSR.docx'
    with zipfile.ZipFile(path) as archive:
        parts = {name: archive.read(name) for name in archive.namelist()}
    parts['word/document.xml'] = parts['word/document.xml'].replace(b'-1.300534', b'-9.300534')
    parts['word/header1.xml'] = (
        '<w:hdr xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
        '<w:p><w:r><w:t>999</w:t></w:r></w:p></w:hdr>').encode()
    with zipfile.ZipFile(path, 'w') as archive:
        for name, value in parts.items():
            archive.writestr(name, value)
    result = paper.audit(root)
    assert not result['numbers_pass']
    assert 'Word text differs' in str(result['errors'])


def test_missing_bad_and_unsafe_manifest_fail_closed(report):
    root, out = report
    pointer = root / 'paper/generated.json'
    pointer.write_text('not JSON')
    assert not paper.audit(root)['numbers_pass']
    write_json(pointer, {'output_dir': '../escape'})
    assert not paper.audit(root)['numbers_pass']
    pointer.unlink()
    assert not paper.audit(root)['numbers_pass']


def test_ambiguous_rows_nonfinite_and_literal_numbers_are_rejected(report):
    root, _ = report
    source = root / paper.STATS
    original = source.read_text()
    source.write_text(original + original.splitlines()[1] + '\n')
    with pytest.raises(ValueError, match='expected one row'):
        paper.collect(root)
    source.write_text(original)
    values = paper.collect(root)
    with pytest.raises(ValueError, match='Duplicate fact'):
        values.add('val_all_mean', paper.STATS,
                   dict(split='validation', condition='ALL', contrast='full-base', seed='203'), 'mean_delta_db')
    with pytest.raises(ValueError, match='Untraced numeric'):
        paper.render('Result is 1.23 dB', values)
    with pytest.raises(ValueError, match='Untraced numeric'):
        paper.render('Clip DT0', values)
    with pytest.raises(ValueError, match='Unresolved'):
        paper.render('{{bad-key}}', values)
    source.write_text(original.replace('-1.3005343567839485', 'Infinity'))
    with pytest.raises(ValueError, match='nonfinite'):
        paper.collect(root)
    assert paper.tex_escape('a_b%c&d#e{f}') == r'a\_b\%c\&d\#e\{f\}'


def test_claim_scanner_catches_english_and_vietnamese_without_inventing_inference():
    assert paper.claim_scan('Restoration improves quality.')
    assert paper.claim_scan('Restoration hurts vocals despite p=0.01.')
    assert paper.claim_scan('Phục hồi cải thiện chất lượng.')
    assert not paper.claim_scan('The observed mean difference remains exploratory.')


@pytest.mark.parametrize('report', [
    ('main.tex.in', 'There was no listening test.', 'A listening test was performed.'),
    ('main.tex.in', 'small and underpowered', 'adequately powered'),
    ('main.tex.in', 'with no training in this study', 'after training in this study'),
    ('main.tex.in', 'inference were CPU-only', 'inference used a GPU'),
    ('main.tex.in', 'synthetic degradations cannot establish behavior on real recordings',
     'synthetic degradations establish behavior on real recordings'),
    ('main.tex.in', 'Song identities remain unverified', 'Song identities are verified'),
    ('main.tex.in', 'Pretraining contamination remains unresolved', 'Pretraining contamination was excluded'),
    ('main.tex.in', '{{val_all_positive}}/{{val_all_n}} validation clips', 'validation clips'),
    ('main.tex.in', '{{val_all_n}} validation clips and {{test_all_n}} already-observed pilot test clips',
     'validation and pilot test clips'),
    ('main.tex.in', 'confirmatory evaluation remains BLOCKED', 'confirmatory evaluation is complete'),
    ('main.tex.in', 'mean was {{val_all_mean}}', 'mean was {{test_all_mean}}'),
    ('report.vi.md.in', 'Chưa có nghiên cứu nghe.', 'Đã có nghiên cứu nghe.'),
], indirect=True)
def test_h_rejects_missing_or_reversed_disclosures_even_with_valid_g(report):
    root, _ = report
    result = paper.audit(root)
    assert result['G'] == 'PASS'
    assert result['H'] == 'FAIL' and not result['limitations_pass']
    assert any(not check['passed'] for check in result['limitations_checks'])
