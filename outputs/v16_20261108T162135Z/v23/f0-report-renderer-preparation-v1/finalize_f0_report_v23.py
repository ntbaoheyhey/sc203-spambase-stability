"""Copy committed original F0 gate reports into prose; no numerical analysis."""
import argparse
import json
from pathlib import Path
import shutil
import subprocess
import sys

sys.path[:0] = ['scripts/v21', 'scripts/v20']
from phase_r_step import checkpoint, progress, read, reenter, sha, utc


def pin(path):
    path = Path(path)
    assert subprocess.check_output(['git', 'show', 'HEAD:' + str(path)]) == path.read_bytes(), path
    return dict(path=str(path), sha256=sha(path))


def interval(value):
    return '{mean:.6f} [{ci_low:.6f}, {ci_high:.6f}]'.format(**value)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--prepare', action='store_true')
    args = parser.parse_args()
    documents = reenter()
    base = Path('outputs/v16_20261108T162135Z')
    if args.prepare:
        dest = base / 'v23/f0-report-renderer-preparation-v1'
        assert not dest.exists()
        progress('PRE-STEP v23/F0 prose renderer preparation: authority=sections 2,5b,7/W.6; '
                 'duplicate check=existing report scaffold, absent prose renderer preparation; '
                 'account=none/GPU=0. Prepare formatting of saved complete gate JSON only; '
                 'no local metric, bootstrap, test, audio or scientific decision.')
        dest.mkdir(parents=True)
        shutil.copyfile(__file__, dest / Path(__file__).name)
        record = dict(utc=utc(), status='PREPARED_ORIGINAL_F0_PROSE_RENDERER', documents=documents,
                      source_sha256=sha(__file__), metric_calls=0, statistical_calls=0,
                      tests_run=0, new_jobs=0, gpu_hours=0)
        (dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
        progress('RESULT v23/F0 prose renderer prepared; evidence=' + str(dest / 'receipt.json'))
        checkpoint('v23 prepare prose from original complete F0 gates',
                   'Preserve both active F0 gates; collect terminal original reports. '
                   'Continue missing Pareto owners and complete-account seal exports.', [dest])
        return

    prepared = base / 'v23/f0-report-renderer-preparation-v1' / Path(__file__).name
    assert pin(prepared)['sha256'] == sha(__file__)
    dest = base / 'v23/f0-final-report-v1'
    assert not dest.exists(), 'Preserve original report receipt'
    report_path = Path('docs/v23/F0_RESULTS.md')
    previous_report = pin(report_path)
    original = report_path.read_text()
    records, rows, sanity, evidence = {}, [], [], []
    for arm in ('FGD', 'DFT'):
        folder = base / 'v20b' / (arm.lower() + '-f0-gate-v23')
        summary_pin = pin(folder / 'summary-collection.json')
        summary = read(summary_pin['path'])
        assert summary['status'] == 'COMPLETE'
        assert read(folder / 'latest-status.json')['status'] == 'COMPLETE'
        root = folder / 'collected-summary/final-gate-launch'
        result_pin, gate_pin = pin(root / 'result.json'), pin(root / 'gate.json')
        for item in (result_pin, gate_pin):
            assert any(p['path'] == item['path'] and p['sha256'] == item['sha256']
                       for p in summary['files'])
        result, gate = read(result_pin['path']), read(gate_pin['path'])
        inputs = read(pin(folder / 'inputs.json')['path'])
        assert result['status'] == 'COMPLETE_UNCHANGED_FULL_SUPPORT_F0_GATE'
        assert result['arm'] == arm and (result['sources'], result['samples']) == (64, 448)
        assert result['source_hashes'] == inputs['gate']['source_hashes']
        assert result['gate_sha256'] == gate_pin['sha256']
        assert all(result[k] == 0 for k in ('metric_calls', 'inference_calls', 'training_steps', 'gpu_hours'))
        assert result['fresh_test'] is gate['fresh_test_accessed'] is False
        assert result['f0_1'] == gate['f0_1'] and result['f0_2'] == gate['f0_2']
        allowed = gate['f1_allowed' if arm == 'FGD' else 'dft_f1_allowed']
        assert isinstance(allowed, bool) and result['f1_allowed'] == allowed
        delta = gate['paired_delta_vs_cv']['oracle'] if arm == 'FGD' else gate['paired_delta_vs_cv']
        rows.append('| ' + ' | '.join((arm, interval(delta['ssim']), interval(delta['visqol']),
                    gate['f0_1'], gate['f0_2'], 'Yes' if allowed else 'No')) + ' |')
        if arm == 'FGD':
            sanity = [
                '| X := C, Mel-SSIM | ' + interval(gate['table']['clean_condition']['ssim']) + ' | >=0.90 |',
                '| Matched-RMS noise, Delta Mel-SSIM vs Cv | ' + interval(gate['paired_delta_vs_cv']['noise_condition']['ssim']) + ' | >=-0.01 |',
                '| w=0 bit-exact within each original render | ' + str(gate['gate_checks']['w0_bit_exact']) + ' | True |']
        evidence.append(dict(arm=arm, collection=summary_pin, result=result_pin, gate=gate_pin))
        records[arm] = dict(f0_1=gate['f0_1'], f0_2=gate['f0_2'], f1_allowed=allowed,
                            failed_checks=gate['failed_checks'])
    progress('PRE-STEP v23/F0 final prose: authority=sections 2,5b,5e,7/W.6; '
             'duplicate check=two original COMPLETE collected gates, committed hashes, absent final prose receipt; '
             'account=none/GPU=0. Copy saved estimates, intervals and verdicts; do not recompute gates or statistics.')
    updated = original.replace('# F0 matched CPU pilot: result pending', '# F0 matched CPU pilot: complete gate results')
    updated = updated.replace(original.split('\n\n', 2)[1],
        'Both original Kaggle full-support gate reports are complete. Values and verdicts below are copied '
        'from their committed JSON after the original seal audits; no metric, bootstrap or gate is repeated.')
    updated = updated.replace('## Locked results to fill after original gate collection', '## Original locked gate results')
    for arm, row in zip(('FGD', 'DFT'), rows):
        old, = [line for line in updated.splitlines() if line.startswith('| ' + arm + ' |')]
        updated = updated.replace(old, row)
    start = updated.index('## Remaining evidence\n')
    end = updated.index('## Verified paired identities\n', start)
    updated = updated[:start] + ('## Dependent work\n\n'
        'Only an arm with its saved F1-allowed verdict may enter its authorized F1 branch. '
        'Any failed arm is parked. Complete Pareto reporting and the independent section-5e work continue. '
        'No main-method switch or fresh-test scoring is authorized by this report.\n\n') + updated[end:]
    updated += '\n## Original FGD sanity observations\n\n| Check | Stored result [95% CI where available] | Locked threshold |\n|---|---|---|\n' + '\n'.join(sanity) + '\n'
    updated += '\n## Original gate evidence\n\n'
    for item in evidence:
        updated += '- ' + item['arm'] + ': `' + item['gate']['path'] + '`, SHA256 `' + item['gate']['sha256'] + '`; failed checks: ' + json.dumps(records[item['arm']]['failed_checks']) + '.\n'
    dest.mkdir(parents=True)
    report_path.write_text(updated)
    record = dict(utc=utc(), status='REPORTED_ORIGINAL_COMPLETE_F0_GATES', documents=documents,
                  previous_report=previous_report, original_gates=evidence, verdicts=records,
                  report=dict(path=str(report_path), sha256=sha(report_path)),
                  metric_calls=0, statistical_calls=0, gate_calls=0, new_jobs=0, gpu_hours=0)
    (dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
    shutil.copyfile(__file__, dest / Path(__file__).name)
    paths = [dest, report_path]
    for arm, verdict in records.items():
        if not verdict['f1_allowed']:
            with Path('docs/v21/BLOCKED.md').open('a') as stream:
                stream.write('\n## ' + record['utc'] + ' — ' + arm + ' dependent F1 branch parked\n\n'
                    '- Item: original complete F0 verdict disallows F1; failed checks: ' + json.dumps(verdict['failed_checks']) + '.\n'
                    '- Evidence: `' + str(dest / 'receipt.json') + '` and the original gate hashes above.\n'
                    '- Attempts: original matched final 77-step CPU pilot and its unchanged gate; no additional scientific attempt.\n'
                    '- Next alternative: complete Pareto, validity, research and report work under section 5e.\n'
                    '- User decision: a new scientific direction or experiment requires its own authorization; no gate relaxation.\n')
            paths.append('docs/v21/BLOCKED.md')
    progress('RESULT v23/F0 original verdicts reported without computation; evidence=' + str(dest / 'receipt.json'))
    checkpoint('v23 report original full-support F0 verdicts',
               'Apply each original independent F1 prerequisite; continue full-support Pareto reporting and '
               'section-5e work. Keep failed branches parked and fresh-test scoring forbidden.', paths)
    print(json.dumps(dict(receipt=str(dest / 'receipt.json'), verdicts=records)), flush=True)


if __name__ == '__main__':
    main()
