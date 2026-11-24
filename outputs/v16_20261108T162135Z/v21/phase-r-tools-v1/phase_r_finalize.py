"""Run one complete-support Phase R closeout stage, never a metric request."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys

sys.path[:0] = ['scripts/v21', 'scripts/v20']
from phase_r_step import reenter, progress, checkpoint, read, sha, utc
from codec_score_owners import completed_owner_folders

BASE = Path('outputs/v16_20261108T162135Z')
JOBS = BASE/'v20b'
DEST = BASE/'v21/phase-r-final-v1'
MANIFEST = BASE/'v20c/ablation-manifest.json'
PYTHON = '.qa/v14-device/bin/python'


def committed(path):
    path = Path(path)
    assert subprocess.check_output(['git', 'show', 'HEAD:'+str(path)]) == path.read_bytes(), path


def verify_collection(folder, result_name):
    assert read(folder/'latest-status.json')['status'] == 'COMPLETE', folder
    receipt = folder/'metadata-collection.json'
    committed(receipt)
    data = read(receipt)
    assert data['status'] == 'COMPLETE' and data['files'], folder
    for item in data['files']:
        assert sha(item['path']) == item['sha256'], item['path']
    result = folder/'collected'/result_name
    assert any(item['path'] == str(result) and item['sha256'] == sha(result) for item in data['files'])
    committed(result)
    return result


def run(command, output):
    env = dict(os.environ, PYTHONPATH='src:scripts/v20:scripts/v16')
    with output.open('x') as stream:
        result = subprocess.run([PYTHON, *map(str, command)], env=env,
            stdout=stream, stderr=subprocess.STDOUT)
    assert result.returncode == 0, 'Inspect preserved stage log before any recovery: '+str(output)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['audit', 'analyze', 'reports', 'codec'])
    args = parser.parse_args()
    docs = reenter()
    folders = [JOBS/f'ablation-score-{shard}-{part}' for shard in (1, 2) for part in range(1, 5)]
    committed(MANIFEST)
    if args.action == 'codec':
        codec_run = [JOBS/f'codec-score-run1400-4part-{part}' for part in range(1, 5)]
        codec_dev = completed_owner_folders(JOBS, 1)+completed_owner_folders(JOBS, 2)
        run_results = [verify_collection(folder, 'codec/result.json') for folder in codec_run]
        dev_results = [verify_collection(folder, 'codec/result.json') for folder in codec_dev]
        result_path = DEST/'codec-descriptive.json'
        assert not result_path.exists() and not Path('docs/v20/CODEC_CEILING.md').exists()
    else:
        results = [verify_collection(folder, 'ablation-scored/result.json') for folder in folders]
    DEST.mkdir(exist_ok=True)
    intent = DEST/(args.action+'-intent.json')
    assert not intent.exists(), 'Reconcile original stage intent; never start a second analysis blindly'
    if args.action in ['analyze', 'reports']:
        audit_path = DEST/'audit.json'
        committed(audit_path)
        audit = read(audit_path)
        assert audit['status'] == 'PASS' and audit['sources'] == 40
        assert audit['manifest_sha256'] == sha(MANIFEST)
        assert {(p['path'], p['sha256']) for p in audit['evidence']} == {(str(p), sha(p)) for p in results}
    if args.action == 'analyze':
        assert not (DEST/'analysis.json').exists()
    if args.action == 'reports':
        committed(DEST/'analysis.json')
        analysis = read(DEST/'analysis.json')
        assert analysis['status'] == 'COMPLETE' and len(analysis['sources']) == 40
        assert {(p['path'], p['sha256']) for p in analysis['evidence']} == {(str(p), sha(p)) for p in results}
        assert not (DEST/'figures').exists()
        for name in ['CAUSAL_ABLATION.md', 'METRIC_VALIDITY.md']:
            assert '<!-- v20c generated results -->' not in Path('docs/v20', name).read_text(), 'Preserve any completed report'
    progress('PRE-STEP R/final '+args.action+': authority=HANDOFF_v20 steps 5-6 and AUTHORIZATION.md fix-3; duplicate check=complete original owner receipts/hash seals and absent stage intent; account=none/GPU=0. Stored-score operations only; no partial group statistics or new metrics.')
    with intent.open('x') as stream:
        json.dump(dict(utc=utc(), action=args.action, documents=docs, manifest_sha256=sha(MANIFEST),
            input_paths=[str(p) for p in (run_results+dev_results if args.action == 'codec' else results)],
            metric_calls=0, gpu_hours=0, selection=False), stream, indent=2)
    checkpoint('v21 bind sole Phase R '+args.action+' stage', 'Execute the committed original '+args.action+' intent; inspect any interrupted stage before recovery.', [intent])
    log = DEST/(args.action+'.log')
    paths = [log]
    if args.action == 'audit':
        run(['scripts/v20/audit_ablation.py', MANIFEST, DEST/'audit.json', *folders], log)
        paths.append(DEST/'audit.json')
        next_action = 'Run the sole full-support registered ablation analysis against the committed PASS audit.'
    elif args.action == 'analyze':
        run(['scripts/v20/analyze_ablation.py', MANIFEST, DEST/'analysis.json', *results], log)
        paths.append(DEST/'analysis.json')
        next_action = 'Render Phase R reports and interpret the complete train result; FGD stays closed unless every codec-branch prerequisite passes.'
    elif args.action == 'reports':
        run(['scripts/v20/report_ablation.py', DEST/'analysis.json', '--output', DEST/'figures'], log)
        paths += [DEST/'figures', 'docs/v20/CAUSAL_ABLATION.md', 'docs/v20/METRIC_VALIDITY.md']
        table = analysis['row_table']
        values = {label: table[row]['ssim']['mean'] for label, row in [('X','R5'),('V','R6'),('S','R7'),('Cv','R2')]}
        observed_order = sorted(values, key=values.get, reverse=True)
        delta = table['R2']['visqol']['mean']-table['R0']['visqol']['mean']
        text = ('\n## '+utc()+' — full forty-source interpretation\n\n'
            'Evidence: `'+str(DEST/'analysis.json')+'`, SHA256 `'+sha(DEST/'analysis.json')+'`. '
            'Full train Mel-SSIM: '+', '.join(k+'='+format(v,'.6f') for k,v in values.items())+'. '
            'The full-support point estimates '+('confirm' if observed_order == ['X','Cv','S','V'] else 'do not confirm')
            +' the initial dev-2 ordering X > Cv > S > V. This compares ordering on forty causal sources; the descriptive codec cohort contains forty-eight.\n\n'
            'R0 clean ViSQOL='+format(table['R0']['visqol']['mean'],'.6f')
            +'; R2 clean-codec ViSQOL='+format(table['R2']['visqol']['mean'],'.6f')
            +'; R2−R0='+format(delta,'.6f')+'. Thus ViSQOL '+('also declines' if delta < 0 else 'does not decline')
            +' at the full-support point-estimate level. Source-bootstrap row intervals are in the registered table; these are objective metric observations, not a human listening verdict. '
            'Cv is a measured reconstruction reference, not a bound on every possible D(z).\n\n'
            'Registered branch: **'+analysis['decision_branch']+'**. Measurement diagnosis required: '
            +str(analysis['measurement_check']['requires_diagnosis'])+'; extension required: '+str(analysis['extension_required'])+'.\n')
        with Path('docs/v21/REPORT_v21.md').open('a') as stream:
            stream.write(text)
        paths.append('docs/v21/REPORT_v21.md')
        if analysis['decision_branch'] != 'CODEC_G2_ALLOWED':
            with Path('docs/v21/BLOCKED.md').open('a') as stream:
                stream.write('\n## '+utc()+' — FGD branch remains closed after Phase R\n\n'
                    '- Item: registered branch '+analysis['decision_branch']+'.\n'
                    '- Evidence: `'+str(DEST/'analysis.json')+'`, SHA256 `'+sha(DEST/'analysis.json')+'`; complete forty-source audit PASS.\n'
                    '- Attempts: one full-support stored-score analysis; zero FGD training attempts.\n'
                    '- Next alternative: complete any registered measurement diagnosis/extension and independent baseline/report work; no FGD training under this result.\n'
                    '- User decision: any main-direction switch or scientific gate waiver remains unapproved.\n')
            paths.append('docs/v21/BLOCKED.md')
        next_action = 'Finish descriptive codec reporting; follow the registered Phase R branch and continue independent section-5e work without waiving gates.'
    else:
        run(['scripts/v20/report_codec.py', '--run1400', *run_results, '--dev', *dev_results,
             '--result', result_path], log)
        paths += [result_path, 'docs/v20/CODEC_CEILING.md']
        next_action = 'Continue the highest unblocked section-5e task; test descriptive values never choose a method or open a training gate.'
    progress('RESULT R/final '+args.action+': stage complete, original stored scores only; evidence='+str(DEST)+'; metric_calls=0/GPU=0.')
    checkpoint('v21 complete Phase R '+args.action, next_action, paths)
    print(json.dumps(dict(action=args.action, status='COMPLETE', evidence=str(DEST), metric_calls=0)))


if __name__ == '__main__':
    main()
