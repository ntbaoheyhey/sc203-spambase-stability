"""Verify the revised manuscript against immutable numbers and reviewed PDF pages."""
from common import *
import csv
from pypdf import PdfReader


def main():
    ctx = launch('paper-draft-v2-review', 'scripts/v15/audit_paper_draft_v2.py', device='local-audit')
    dest = Path('paper/v15/draft-v2')
    evidence = read(dest/'evidence.json')
    assert sha(evidence['manuscript']['path']) == evidence['manuscript']['sha256']
    for pin in evidence['inputs']:
        assert sha(pin['path']) == pin['sha256'], pin['path']
    manuscript = Path(evidence['manuscript']['path']).read_text()
    prior = Path('paper/v15/draft-v1/manuscript_vi.md').read_text()
    assert [s for s in manuscript.splitlines() if s.startswith('|')] == [s for s in prior.splitlines() if s.startswith('|')]
    pdf = Path('output/pdf/sc203_paper_v15_draft_v2.pdf')
    pages = PdfReader(pdf).pages
    assert len(pages) == 6
    text = ''.join(''.join(p.extract_text().split()) for p in pages)
    assert '\ufffd' not in text
    for binding in evidence['numeric_bindings']:
        if binding['kind'] == 'csv':
            rows = list(csv.DictReader(Path(binding['source']).open()))
            found = [r for r in rows if all(r[k] == v for k, v in binding['selector'].items())]
            assert len(found) == 1
            raw = found[0][binding['field']]
        else:
            raw = read(binding['source'])
            for key in binding['pointer']:
                raw = raw[key]
        fmt = binding['format']
        display = str(raw) if fmt is None else str(int(raw)) if fmt == 'd' else format(float(raw), fmt)
        assert display == binding['display'] and ''.join(display.split()) in text
    for binding in evidence['status_numeric_bindings']:
        raw = read(binding['source'])
        for key in binding['pointer']:
            raw = raw[key]
        assert binding['operation'] == 'len' and len(raw) == binding['expected']
        assert str(len(raw)) == binding['display']
    assert 'một shard chưa có quyền' not in manuscript
    assert 'test83 vẫn không được dùng chọn/tune' in manuscript
    result = dest/'review.json'
    put(result, {'utc': now(), 'pages_reviewed_by_agent': [1, 2, 3, 4, 5, 6],
        'visual_layout': 'PASS', 'numeric_bindings_checked': len(evidence['numeric_bindings']),
        'status_numeric_bindings_checked': len(evidence['status_numeric_bindings']),
        'numeric_bindings_status': 'PASS', 'tables_unchanged_from_v1': True,
        'content_status': 'PASS_FOR_INTERNAL_DRAFT_AT_SNAPSHOT', 'deliver_as_current': True,
        'new_results_claimed': False, 'submission_ready': False,
        'pdf': artifact(pdf), 'evidence': artifact(dest/'evidence.json'),
        'render_runtime_failure_preserved': artifact(OUT/'paper-render-v2-wrapper-result.json'),
        'caveat': 'Authorization prose corrected; R2/P1 inference and scoring are still pending at this snapshot. Future completion requires a new version.'})
    record(ctx, 'v15_paper_draft_v2_review', [result], supersedes='v15_paper_draft_v1_review_corrected')
    print(json.dumps({'pages': len(pages), 'numeric_bindings': len(evidence['numeric_bindings']),
                      'status_bindings': len(evidence['status_numeric_bindings']), 'status': 'PASS'}))


if __name__ == '__main__':
    main()
