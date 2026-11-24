"""Check displayed claims against source bindings after explicit visual review."""
import argparse
import csv
from pathlib import Path

from pypdf import PdfReader

import common as c


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--version', type=int, required=True)
    parser.add_argument('--pdf', required=True)
    parser.add_argument('--visual-receipt', required=True)
    args = parser.parse_args()
    assert args.version >= 3
    ctx = c.launch(f'paper-draft-v{args.version}-full-review',
                   'scripts/v15/audit_full_cohort_manuscript.py', device='local-audit')
    dest = Path(f'paper/v15/draft-v{args.version}')
    evidence_path = dest / 'evidence.json'
    evidence = c.read(evidence_path)
    for pin in [evidence['manuscript'], *evidence['inputs']]:
        assert c.sha(pin['path']) == pin['sha256'], pin['path']
    manuscript = Path(evidence['manuscript']['path']).read_text()
    pdf = Path(args.pdf)
    pages = PdfReader(pdf).pages
    text = ''.join(''.join(p.extract_text().split()) for p in pages)
    assert '\ufffd' not in text
    visual = c.read(args.visual_receipt)
    assert visual['pdf'] == c.artifact(pdf)
    assert visual['status'] == 'PASS'
    assert visual['pages_reviewed'] == list(range(1, len(pages) + 1))
    for binding in evidence['numeric_bindings']:
        if binding['kind'] == 'csv':
            with Path(binding['source']).open() as stream:
                rows = list(csv.DictReader(stream))
            found = [row for row in rows if all(row[k] == v for k, v in binding['selector'].items())]
            assert len(found) == 1
            raw = found[0][binding['field']]
        else:
            assert binding['kind'] == 'json'
            raw = c.read(binding['source'])
            for key in binding['pointer']:
                raw = raw[key]
        fmt = binding['format']
        display = (binding['none_display'] if raw is None else
                   str(raw) if fmt is None else
                   str(int(raw)) if fmt == 'd' else format(float(raw), fmt))
        assert display == binding['display'], binding
        assert display in manuscript, binding
        normalized = ''.join(display.replace('—', '-').replace('–', '-').split())
        assert normalized in text, binding
    assert evidence['new_method_test_scored'] is False
    assert evidence['selection_on_test'] is False
    assert evidence['human_data'] is False
    for required in ['partial reproduction on the locked 474-source cohort',
                     'DEVICE DEVIATION', 'Kaggle R2 vẫn unavailable',
                     'test83 vẫn không được dùng chọn/tune', 'P13 FAIL',
                     'Bảng R2-A', 'Bảng R2-B']:
        assert required in manuscript, required
    for obsolete in ['đang suy luận tuần tự hai shard', 'thiếu output cả cohort',
                     'một shard chưa có quyền', 'Snapshot này chưa có metric toàn cohort']:
        assert obsolete not in manuscript, obsolete
    path = dest / 'review.json'
    c.put(path, {'utc': c.now(), 'status': 'PASS_FOR_INTERNAL_DRAFT_AT_SNAPSHOT',
                 'pdf': c.artifact(pdf), 'evidence': c.artifact(evidence_path),
                 'visual_review': c.artifact(args.visual_receipt),
                 'pages': len(pages), 'numeric_bindings_checked': len(evidence['numeric_bindings']),
                 'new_bindings_checked': evidence['new_bindings_count'],
                 'submission_ready': False, 'human_data': False,
                 'new_method_test_scored': False, 'selection_on_test': False,
                 'limits': 'Fixed baseline474 exception and MPS/CPU deviation are explicit; '
                           'historical validation64 remains exploratory; no listening results.'})
    c.record(ctx, f'v15_paper_draft_v{args.version}_full_review', [path])
    print({'pages': len(pages), 'bindings_checked': len(evidence['numeric_bindings']), 'status': 'PASS'})


if __name__ == '__main__':
    main()
