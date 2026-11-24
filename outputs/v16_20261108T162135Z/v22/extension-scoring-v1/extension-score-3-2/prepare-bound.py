"""Bind original extension renders to twelve disjoint CPU metric owners."""
import argparse
import copy
import json
from pathlib import Path
import shutil
import subprocess
import sys

sys.path[:0] = ['scripts/v21', 'scripts/v20', '.qa/v21/scripts']
from phase_r_step import checkpoint, progress, read, reenter, sha, utc
from pack_job import BASE, pack
from prepare_development import dev_bundle
from extension_score_worker import validate_support, validate_summary

ROOT = BASE.parent/'v21'
DEST = BASE.parent/'v22/extension-scoring-v1'

def committed(path):
    path = Path(path)
    assert subprocess.check_output(['git', 'show', 'HEAD:'+str(path)]) == path.read_bytes(), path

def verified_result(folder, relative):
    collection = next((folder/name for name in ('metadata-collection.json', 'collection.json', 'summary-collection.json') if (folder/name).exists()), None)
    assert collection is not None, 'Original collection still pending: '+str(folder)
    committed(collection)
    assert read(collection)['status'] == 'COMPLETE'
    for pin in read(collection)['files']:
        assert sha(pin['path']) == pin['sha256'], pin['path']
    path = folder/'collected'/relative
    committed(path)
    assert any(r['path'] == str(path) and r['sha256'] == sha(path) for r in read(collection)['files'])
    return path, read(path)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['plan', 'bind'])
    parser.add_argument('--part', type=int, choices=range(1, 7))
    args = parser.parse_args()
    reenter()
    manifest = ROOT/'phase-r-extension-v1/new-sources.json'
    initial = ROOT/'phase-r-final-v1/analysis.json'
    prep = ROOT/'phase-r-extension-score-v1'
    for p in [manifest, initial, prep/'receipt.json']:
        committed(p)
    data = read(manifest)
    template = read(prep/'receipt.json')
    assert read(initial)['decision_branch'] == 'REGISTERED_EXTENSION_REQUIRED'
    if args.action == 'plan':
        assert not DEST.exists()
        progress('PRE-STEP v22/R unique extension score ownership: authority=AUTHORIZATION.md single v22 entry and registered extension; duplicate check=sixty committed new sources, all original render plans and no extension score submission; account=none/GPU=0. Planning only; no metrics or outcomes read.')
        jobs, seen, cleans = [], set(), {}
        for part in range(1, 7):
            original_plan = ROOT/'phase-r-extension-render-v1'/('part-'+str(part))/'plan.json'
            committed(original_plan)
            original = read(original_plan)
            gpu = Path(original['jobs'][0]['folder'])
            cpu = Path(original['cpu_job']['folder'])
            if part == 1:
                gpu = BASE/'extension-render-1-capacity-r1'
            if part == 4:
                cpu = BASE/'extension-codec-4-capacity-r1'
            audio = BASE/('extension-audio-'+str(part))
            audio_path, audio_result = verified_result(audio, 'prepared-audio/result.json')
            sources = sorted(audio_result['source_ids'])
            assert len(sources) == 10 and not seen & set(sources)
            seen.update(sources)
            for row in audio_result['rows']:
                digest = row['hashes']['C']['wav_sha256']
                assert row['source_id'] not in cleans or cleans[row['source_id']] == digest
                cleans[row['source_id']] = digest
            for chunk in (1, 2):
                selected = sources[(chunk-1)*5:chunk*5]
                jobs.append(dict(name=f'extension-score-{part}-{chunk}', part=part, chunk=chunk,
                    account=original['jobs'][0]['account'], source_ids=selected,
                    audio_folder=str(audio), gpu_folder=str(gpu), cpu_folder=str(cpu),
                    timeout_s=template['timeout_s'], conservative_wall_s=template['conservative_seconds']))
        assert seen == set(data['sources']) and len(cleans) == len(set(cleans.values())) == 60
        assert not seen & set(read(initial)['sources'])
        initial_clean = set()
        for pin in read(initial)['evidence']:
            assert sha(pin['path']) == pin['sha256']
            initial_clean.update(r['clean_sha256'] for r in read(pin['path'])['rows'] if r['row'] == 'R0')
        # Original raw clean is 30 s, metric reference is cropped. The mount-level
        # sealed cache remains the authoritative request-identity guard.
        DEST.mkdir(parents=True)
        record = dict(utc=utc(), status='LOCKED_DISJOINT_EXTENSION_SCORING_OWNERS',
            jobs=jobs, manifest=dict(path=str(manifest),sha256=sha(manifest)),
            original_analysis=dict(path=str(initial),sha256=sha(initial)),
            timing_evidence=dict(path=str(prep/'receipt.json'),sha256=sha(prep/'receipt.json')),
            sources=60, samples=420, whole_source_owners=12, initial_reference_identities=len(initial_clean),
            raw_clean_hashes_unique=True, metric_calls=0, new_jobs=0, gpu_hours=0)
        (DEST/'ownership.json').write_text(json.dumps(record, indent=2)+'\n')
        shutil.copyfile(__file__, DEST/'prepare.py')
        progress('RESULT v22/R ownership locked: 12 complete-source owners, no overlap with original forty sources; evidence='+str(DEST/'ownership.json'))
        checkpoint('v22 lock extension score owners', 'Bind ready original extension score inputs, verify private access and submit each new CPU owner once; finish missing part-3 render preflight.', [DEST])
        print(json.dumps(dict(status=record['status'], jobs=len(jobs))), flush=True)
        return
    assert args.part is not None
    ownership = DEST/'ownership.json'
    committed(ownership)
    jobs = [r for r in read(ownership)['jobs'] if r['part'] == args.part]
    assert len(jobs) == 2
    assert args.part == 3, 'This operational binding is only for the recovered part 3'
    recovery = BASE/'extension-render-3-private-r1'
    # Keep the immutable twelve-owner source assignment. Only replace its failed
    # generation transport with the collected, same-science recovery receipt.
    original_routes = copy.deepcopy(jobs)
    recovery_path, recovery_result = verified_result(recovery, 'extension-render/result.json')
    assert recovery_result['mode'] == 'gpu' and recovery_result['metric_calls'] == 0
    assert set(recovery_result['source_ids']) == set(jobs[0]['source_ids'] + jobs[1]['source_ids'])
    assert recovery_result['manifest_sha256'] == sha(manifest)
    for job in jobs:
        assert job['gpu_folder'] == str(BASE/'extension-render-3')
        assert not (BASE/job['name']/'submission-intent.json').exists()
        job['gpu_folder'] = str(recovery)
    files, scientific = dev_bundle()
    original = read(BASE/'ablation-score-1-1/inputs.json')
    for key in ('metric_pins','metric_sources','implementation_hashes','m1_config','cstar_config'):
        assert scientific[key] == original[key]
    for name in ('ablation_metrics.py','codec_worker.py','sensitivity_worker.py','audit_metric_cache.py'):
        files[name] = 'scripts/v20/'+name
    for name in ('extension_ablation_score.py','extension_score_worker.py','test_extension_score.py'):
        files[name] = str(prep/name)
        assert sha(files[name]) == template['source_hashes'][name]
    files.update({'extension_metadata_archive.py':'.qa/v21/scripts/extension_metadata_archive.py',
        'test_extension_metadata_archive.py':'.qa/v21/scripts/test_extension_metadata_archive.py',
        'stage_metric_cache.py':str(ROOT/'metric-cache-v1/stage_metric_cache.py'),
        'metric-cache-manifest.json':str(ROOT/'metric-cache-v1/manifest.json'),
        'offline_bootstrap_worker.py':'.qa/v21/scripts/offline_bootstrap_worker.py',
        'wheels-expected.json':str(ROOT/'offline-wheels-v1/expected.json'),
        'extension-manifest.json':str(manifest)})
    archive_test = subprocess.run(['python3','.qa/v21/scripts/test_extension_metadata_archive.py'],capture_output=True,text=True)
    assert archive_test.returncode == 0, archive_test.stdout+archive_test.stderr
    account = jobs[0]['account']
    visqol = BASE/'visqol-setup-2-localefix'
    _, build = verified_result(visqol, 'visqol-build/result.json')
    visqol_pin = {k:build[k] for k in ('version','source_commit','binary_sha256','model_sha256')}
    assert visqol_pin == original['visqol']
    bootstrap = copy.deepcopy(read(BASE/'baseline-score-dev-pilot/inputs.json')['offline_bootstrap'])
    bootstrap['account'] = account
    if account == 'sirvesta128':
        runtime = BASE/'bootstrap-sir-offline/collected/offline-bootstrap/result.json'
        datasets = read(BASE/'baseline-score-dev-pilot/spec.json')['datasets']
        assert read(ROOT/'metric-cache-v1/verified.json')['status'] == 'VERIFIED_PRIVATE_CACHE_METADATA'
    else:
        cache = ROOT/'combined-cache-lq-v1'
        runtime_index = cache/'runtime-verified.json'
        committed(runtime_index)
        pin = read(runtime_index)['accounts'][account]
        assert sha(pin['path']) == pin['sha256']
        runtime = Path(pin['path'])
        datasets = [read(cache/'manifest.json')['dataset']]
    assert read(runtime)['status'] == 'PASS_OFFLINE_PINNED_BOOTSTRAP'
    assert read(runtime)['target_account'] == account
    input_pins, refs = [], []
    for key, kind in [('audio_folder','audio'),('gpu_folder','gpu'),('cpu_folder','cpu')]:
        folder = Path(jobs[0][key])
        pattern = 'prepared-audio/result.json' if kind == 'audio' else 'extension-render/result.json'
        result_path, value = verified_result(folder, pattern)
        pin = dict(kind=kind,pattern=pattern,status=value['status'],path=str(result_path),sha256=sha(result_path))
        validate_summary(value, pin, set(jobs[0]['source_ids']+jobs[1]['source_ids']), sha(manifest))
        input_pins.append(pin)
        refs.append(read(folder/'submission.json')['ref'].removeprefix('/code/'))
    refs.append(read(visqol/'submission.json')['ref'].removeprefix('/code/'))
    for job in jobs:
        name = job['name']
        if (BASE/name).exists():
            assert (DEST/name/'distribution.json').exists(), 'Reconcile existing incomplete preparation first'
            print(json.dumps(dict(name=name,status='EXISTING_BUNDLE_PRESERVED')),flush=True)
            continue
        progress('PRE-STEP v22/R bind '+name+': authority=AUTHORIZATION.md v22 Phase R; duplicate check=committed 12-owner source plan, original full collection hashes, absent bundle/intent; account='+account+', CPU/GPU=0. Same metric implementation/runtime; no scoring during packaging.')
        local = DEST/name
        local.mkdir()
        selected = set(job['source_ids'])
        spec = dict(scientific, rows=[r for r in data['rows'] if r['source_id'] in selected],
            manifest_sha256=sha(manifest), initial_sources=read(initial)['sources'],
            source_partition=dict(shard=args.part,chunk=job['chunk'],sources=job['source_ids']),
            supplement_scope='INITIAL_40_ONLY',training=False,fresh_test=False,
            visqol=visqol_pin, input_results=input_pins, offline_bootstrap=bootstrap,
            metric_cache_manifest_sha256=sha(files['metric-cache-manifest.json']),
            source_hashes={name:sha(path) for name,path in files.items()})
        validate_support(spec, data)
        entry = ('from offline_bootstrap_worker import main as bootstrap\nbootstrap(bundle["spec"]["offline_bootstrap"])\n'
                 'import subprocess\nsubprocess.run([sys.executable,"test_extension_score.py"],check=True)\n'
                 'subprocess.run([sys.executable,"test_extension_metadata_archive.py"],check=True)\n'
                 'from stage_metric_cache import main as stage_cache\nstage_cache(bundle["spec"])\n'
                 'from extension_score_worker import main\nmain(bundle["spec"])\n'
                 'from extension_metadata_archive import export_metadata\nexport_metadata('+repr(name)+')')
        folder = pack(name, account, files, entry, spec, timeout=job['timeout_s'], datasets=datasets, kernels=refs)
        plan = dict(utc=utc(),status='PREPARED_REQUIRES_PRIVATE_INPUT_VERIFICATION',jobs=[dict(job,
            folder=str(folder),source_refs=refs,datasets=datasets,spec_sha256=sha(folder/'spec.json'),
            ownership=dict(path=str(ownership),sha256=sha(ownership)),
            required_bootstrap=dict(path=str(runtime),sha256=sha(runtime)))],metric_calls=0,new_jobs=0,gpu_hours=0)
        plan['recovered_input_binding'] = dict(
            original_route=next(row for row in original_routes if row['name'] == name),
            recovery_result=dict(path=str(recovery_path), sha256=sha(recovery_path)),
            reason='Original render failed before metrics; same-science private recovery COMPLETE and collected. Source partition and original CPU/audio owners are unchanged.')
        (local/'distribution.json').write_text(json.dumps(plan,indent=2)+'\n')
        shutil.copyfile(__file__, local/'prepare-bound.py')
        (local/'archive-tests.log').write_text(archive_test.stdout+archive_test.stderr)
        progress('RESULT v22/R bound '+name+' with original input hashes and sealed metadata export; evidence='+str(local/'distribution.json'))
        checkpoint('v22 bind '+name, 'Verify private recipient access then submit this unique CPU scorer once; no F0 before the complete combined extension analysis.', [local,folder])
        print(json.dumps(dict(name=name,status=plan['status'],plan=str(local/'distribution.json'))),flush=True)

if __name__ == '__main__':
    main()
