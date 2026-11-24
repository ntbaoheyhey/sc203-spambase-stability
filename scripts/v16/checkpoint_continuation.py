"""Archive a continuation checkpoint without rewriting research receipts."""
from common import *


def main():
    ctx = launch('checkpoint-listening-ui', __file__, device='local-audit',
                 parameters={'new_methods_scored': False, 'new_gpu_hours': 0})
    dest = OUT / 'checkpoint-listening-ui'
    dest.mkdir()
    assert subprocess.check_output(['git', 'branch', '--show-current'], text=True).strip() == 'research-v5-panel'
    subprocess.run(['git', 'merge-base', '--is-ancestor', '1e6d818', 'HEAD'], check=True)
    put(dest / 'intent.json', dict(utc=now(), purpose='Preserve completed independent work; no gate amendment applied'))

    qa = OUT / 'listening-ui-test-typed-scores-layout'
    browser = read(qa / 'browser-result.json')
    contract = read(qa / 'frontend-backend-contract.json')
    assert browser['status'] == 'PASS' and contract['passed']
    assert len(browser['checks']) == 25 and all(c['passed'] for c in browser['checks'])
    visual = dict(utc=now(), status='PASS', scope='Synthetic desktop UI only',
        screenshots=[artifact(qa / (lang + '-questions.png')) for lang in ['vi', 'en']],
        reviewed=['All seven blind condition cards are visible with matching player numbers.',
                  'Vietnamese diacritics and English text render without missing glyphs.',
                  'Question text wraps inside each card; inputs and Previous/Next remain visible.',
                  'Not-present and cannot-judge choices have disabled empty scores; numerical ratings remain visible.'],
        limitations=['No real B1 audio or human listening session.',
                     'These screenshots do not validate mobile layout or participant fatigue.'],
        real_B1_audio=False, human_sessions=0)
    put(dest / 'listening-visual-review.json', visual)

    rows = [json.loads(s) for s in REGISTRY.read_text().splitlines() if s]
    assert len(rows) == len({r['run_id'] for r in rows})
    assert REGISTRY.read_bytes().startswith(subprocess.check_output(['git', 'show', 'HEAD:' + str(REGISTRY)]))
    mutable_docs = {
        'docs/v16/B1_STEP0_CHECKS.md': 'Appended alignment and arithmetic diagnostic results.',
        'docs/v16/VALIDATION_GENERATION.md': 'Appended coverage audit after verified generation.',
        'docs/v16/LIT_REVIEW_v16.md': 'Corrected citation author name; full reading receipt retained.',
        'docs/v16/TA_ADDENDUM_DIRECTION_B.md': 'D1 build and source-review revisions; delivered version frozen at 7e97845e.',
        'docs/v16/TA_ADDENDUM_DIRECTION_B.pdf': 'D1 font/glyph correction and verified final render; failed initial render retained.'}
    mismatches, pins = [], 0
    for row in rows:
        for pin in row.get('artifacts', []) + row.get('metrics', []):
            p = Path(pin['path']); pins += 1
            actual = sha(p) if p.is_file() else None
            if actual != pin['sha256']:
                assert str(p) in mutable_docs and actual is not None, ('Immutable receipt mismatch', str(p))
                snapshot = dest / 'document-snapshots' / p.name
                if not snapshot.exists():
                    snapshot.parent.mkdir(exist_ok=True)
                    snapshot.write_bytes(p.read_bytes())
                mismatches.append(dict(run_id=row['run_id'], original_reference=pin,
                    current_snapshot=artifact(snapshot), reason=mutable_docs[str(p)],
                    original_registry_line_retained=True))
    for p in ['docs/v16/TA_ADDENDUM_DIRECTION_B.md', 'docs/v16/TA_ADDENDUM_DIRECTION_B.pdf',
              'docs/v15/TA_ADDENDUM_v15.md']:
        if Path(p).exists():
            assert Path(p).read_bytes() == subprocess.check_output(['git', 'show', '7e97845e:' + p])

    roots = ('docs/v16/', 'scripts/v16/', 'paper/v16/', str(OUT) + '/', 'registry/v16-')
    untracked = subprocess.check_output(['git', 'ls-files', '--others', '--exclude-standard', '-z']).split(b'\0')
    changed = subprocess.check_output(['git', 'diff', '--name-only', '--diff-filter=AM', '-z']).split(b'\0')
    selected, excluded = [], []
    for name in sorted(set(untracked + changed)):
        if not name or not name.decode().startswith(roots):
            continue
        p = Path(name.decode())
        if p.is_symlink() or not p.is_file():
            raise ValueError('Only regular checkpoint files may be staged: ' + str(p))
        data = p.read_bytes()
        if ('/' + 'Users' + '/').encode() in data:
            excluded.append(artifact(p))
            continue
        assert not re.search(rb'\b(?:gh[pousr]_|hf_|KGAT_)[A-Za-z0-9_-]{15,}', data), 'credential-like pattern: ' + str(p)
        assert p.suffix.lower() not in {'.wav', '.flac', '.mp3', '.pt', '.pth', '.safetensors'}, 'large media/model excluded'
        selected.append(str(p))
    result = dict(utc=now(), status='PASS_WITH_DOCUMENT_REVISIONS',
        immutable_receipt_pins_checked=pins, documented_mutable_document_revisions=mismatches,
        registry_append_only=True, excluded_raw_local_path_files=excluded,
        synthetic_browser_checks=25, frontend_backend_checks=2, visual_languages=2,
        methods_scored=False, active_gate_amendment=False, new_gpu_hours=0,
        d1_unchanged=True, selected_file_count=len(selected))
    put(dest / 'result.json', result)
    selected += [str(dest / 'result.json'), str(REGISTRY)]
    subprocess.run(['git', 'add', '--', *sorted(set(selected))], check=True)
    subprocess.run(['git', 'diff', '--cached', '--check'], check=True)
    for name in subprocess.check_output(['git', 'diff', '--cached', '--name-only', '-z']).split(b'\0'):
        if not name:
            continue
        assert name.decode().startswith(roots), 'Unrelated staged change: ' + name.decode()
        data = subprocess.check_output(['git', 'show', ':' + name.decode()])
        assert ('/' + 'Users' + '/').encode() not in data
        assert not re.search(rb'\b(?:gh[pousr]_|hf_|KGAT_)[A-Za-z0-9_-]{15,}', data)
    record(ctx, 'v16_checkpoint_listening_ui',
           [dest / 'intent.json', dest / 'result.json', dest / 'listening-visual-review.json'],
           status=result['status'])
    subprocess.run(['git', 'add', '--', str(REGISTRY)], check=True)
    print(json.dumps(dict(status=result['status'], staged_files=len(set(selected)),
                         excluded_local_files=len(excluded), documented_doc_revisions=len(mismatches))))


if __name__ == '__main__':
    main()
