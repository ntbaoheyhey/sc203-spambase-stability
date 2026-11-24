"""Run each complete-support stored-baseline closeout once; never score audio."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys

sys.path.insert(0, 'scripts/v21')
from phase_r_step import reenter, progress, checkpoint, read, sha, utc

BASE = Path('outputs/v16_20261108T162135Z')
ROOT = BASE/'v21'
DEST = ROOT/'baseline-final-v1'
MANIFEST = ROOT/'fgd-data-v2/fgd-dev.json'
OWNERSHIP = ROOT/'baseline-score-parts-v1/ownership.json'


def committed(path):
    path = Path(path)
    assert subprocess.check_output(['git','show','HEAD:'+str(path)]) == path.read_bytes(), str(path)


def verify_original(folder):
    receipt = folder/'metadata-collection.json'
    result_path = folder/'collected/fgd-baseline-scored/result.json'
    for path in [folder/'spec.json',folder/'submission.json',receipt,result_path]:
        committed(path)
    assert read(folder/'latest-status.json')['status'] == read(receipt)['status'] == 'COMPLETE'
    pins = read(receipt)['files']
    assert pins and all(sha(pin['path']) == pin['sha256'] for pin in pins)
    assert any(pin['path'] == str(result_path) and pin['sha256'] == sha(result_path) for pin in pins)
    result = read(result_path)
    assert result['status'] == 'COMPLETE_FIXED_TRAIN_DEV_BASELINES'
    assert result['official_split'] == 'train' and result['manifest_sha256'] == sha(MANIFEST)
    assert result['selection'] is result['training'] is False
    return dict(folder=str(folder), collection=dict(path=str(receipt),sha256=sha(receipt)),
        result=dict(path=str(result_path),sha256=sha(result_path)),
        sources=sorted({row['source_id'] for row in result['rows']}))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['analyze','report'])
    args = parser.parse_args()
    docs = reenter()
    for path in [MANIFEST,OWNERSHIP]:
        committed(path)
    owners = read(OWNERSHIP)
    assert owners['status'] == 'LOCKED_DISJOINT_REMAINING_BASELINE_OWNERS'
    assert owners['total_sources_with_pilot'] == 64
    names = ['baseline-score-dev-pilot']+[job['name'] for job in owners['jobs']]
    assert len(names) == len(set(names)) == 10
    evidence = [verify_original(BASE/'v20b'/name) for name in names]
    expected = {row['source_id'] for row in read(MANIFEST)['rows']}
    actual = [source for pin in evidence for source in pin['sources']]
    assert len(actual) == len(set(actual)) == 64 and set(actual) == expected
    for job in owners['jobs']:
        pin, = [pin for pin in evidence if Path(pin['folder']).name == job['name']]
        assert set(pin['sources']) == set(job['source_ids'])
    source_name = 'analyze_train_dev_baselines.py' if args.action == 'analyze' else 'report_train_dev_baselines.py'
    prep_name = 'baseline-analysis-preparation-v1' if args.action == 'analyze' else 'baseline-report-preparation-v1'
    prepared = ROOT/prep_name/'receipt.json'
    committed(prepared)
    source = Path('.qa/v21/scripts')/source_name
    assert sha(source) == read(prepared)['files'][source_name]
    DEST.mkdir(exist_ok=True)
    intent = DEST/(args.action+'-intent.json')
    assert not intent.exists(), 'Preserve and reconcile existing stage intent; never repeat blindly'
    result_path = DEST/'analysis.json'
    if args.action == 'analyze':
        assert not result_path.exists()
        command = [str(source),str(MANIFEST),str(result_path),*[str(BASE/'v20b'/name) for name in names]]
    else:
        committed(result_path)
        result = read(result_path)
        assert result['status'] == 'COMPLETE_DESCRIPTIVE_TRAIN_DEV_BASELINES'
        assert result['sources'] == 64 and result['samples'] == 448
        assert result['selection'] is result['scientific_gate_opened'] is False
        assert {(pin['folder'],pin['metadata_collection_sha256']) for pin in result['evidence']} == {(pin['folder'],pin['collection']['sha256']) for pin in evidence}
        assert not (DEST/'report').exists()
        command = [str(source),str(result_path),str(DEST/'report')]
    progress('PRE-STEP 5e/final train-dev baseline '+args.action+': authority=AUTHORIZATION.md fix-3 independent baseline/report queue; duplicate check=all ten committed original owners, all 64 sources/448 variants, immutable prepared source and absent stage intent; account=none/GPU=0. Stored metrics only, no selection or scientific gate opening.')
    with intent.open('x') as stream:
        json.dump(dict(utc=utc(),action=args.action,documents=docs,evidence=evidence,
            manifest_sha256=sha(MANIFEST),ownership_sha256=sha(OWNERSHIP),
            implementation=dict(path=str(source),sha256=sha(source)),metric_calls=0,gpu_hours=0,selection=False),stream,indent=2)
    checkpoint('v21 bind sole baseline '+args.action+' stage',
        'Execute only this committed stored-score stage; preserve any interrupted intent and diagnose before resuming.',[intent])
    log = DEST/(args.action+'.log')
    with log.open('x') as stream:
        run = subprocess.run(['.qa/v14-device/bin/python',*command],
            env=dict(os.environ,PYTHONPATH='src:scripts/v20:scripts/v16'),stdout=stream,stderr=subprocess.STDOUT)
    assert run.returncode == 0, 'Inspect preserved stage log before any recovery: '+str(log)
    paths = [log, result_path if args.action == 'analyze' else DEST/'report']
    if args.action == 'report':
        with Path('docs/v21/BASELINES_TRAIN_DEV.md').open('a') as stream:
            stream.write('\n## '+utc()+' — complete descriptive train-dev report\n\n'
                'All 64 official-train sources / 448 variants passed the original-owner/collection audit. '
                'The stored-score analysis and report are complete: `'+str(result_path)+'` (SHA256 `'+sha(result_path)+'`), '
                'report `'+str(DEST/'report/REPORT.md')+'`. '
                'The fixed M1/B1-0 comparisons report all 19 degradation types and source-bootstrap uncertainty, without choosing a method, opening a scientific gate or accessing fresh test.\n')
        paths.append('docs/v21/BASELINES_TRAIN_DEV.md')
    progress('RESULT 5e/final baseline '+args.action+': complete support, immutable original scores only; evidence='+str(DEST)+'; metric_calls=0/GPU=0.')
    checkpoint('v21 complete train-dev baseline '+args.action,
        'Render and inspect the committed baseline figures if needed; continue the highest unblocked section-5e work without waiving Phase R/F0 gates.',paths)
    print(json.dumps(dict(action=args.action,status='COMPLETE',evidence=str(DEST),metric_calls=0)),flush=True)


if __name__ == '__main__':
    main()
