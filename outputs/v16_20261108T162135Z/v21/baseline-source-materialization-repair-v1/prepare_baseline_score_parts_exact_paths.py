"""Lock disjoint whole-source baseline ownership, then bind ready parts."""
import argparse
import ast
import base64
import copy
import json
import math
from pathlib import Path
import shutil
import subprocess
import sys
import zlib

sys.path[:0] = ['scripts/v21','scripts/v20']
from phase_r_step import reenter, progress, checkpoint, read, sha, utc
from pack_job import BASE, pack

ROOT = BASE.parent/'v21'
DEST = ROOT/'baseline-score-parts-v1'
PILOT = BASE/'baseline-score-dev-pilot'

def committed(path):
    path=Path(path)
    assert subprocess.check_output(['git','show','HEAD:'+str(path)]) == path.read_bytes(),path

def verified_result(folder,name):
    assert read(folder/'latest-status.json')['status'] == 'COMPLETE',folder
    receipt=next((folder/name for name in ['metadata-collection.json','collection.json','summary-collection.json'] if (folder/name).exists()),None)
    assert receipt is not None,folder
    committed(receipt)
    for pin in read(receipt)['files']:
        assert sha(pin['path']) == pin['sha256'],pin['path']
    path=folder/'collected'/name
    committed(path)
    assert any(pin['path'] == str(path) and pin['sha256'] == sha(path) for pin in read(receipt)['files'])
    return path,read(path)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=['plan','bind'])
    parser.add_argument('--name')
    args=parser.parse_args()
    docs=reenter()
    pilot_path,pilot=verified_result(PILOT,'fgd-baseline-scored/result.json')
    assert pilot['status'] == 'COMPLETE_FIXED_TRAIN_DEV_BASELINES'
    assert pilot['sources'] == 1 and pilot['samples'] == 7
    audit=read(pilot_path.parent/'metric-audit.json')
    assert audit['status'] == 'PASS' and sha(pilot_path.parent/'metric-audit.json') == pilot['metric_audit_sha256']
    manifest=ROOT/'fgd-data-v2/fgd-dev.json'
    committed(manifest)
    expected=read(manifest)
    pilot_sources={r['source_id'] for r in pilot['rows']}
    if args.action == 'plan':
        assert not DEST.exists()
        progress('PRE-STEP 5e/disjoint baseline source ownership: authority=AUTHORIZATION.md fix-3 train-dev baseline queue; duplicate check=retained pilot source, original generation partitions and no other remaining score owner; account=none/GPU=0. Use metadata and measured timing only; no quality statistics or new metric.')
        DEST.mkdir()
        assignments={1:['mnhcutephoomaique','sirvesta128'],2:['tietietie','lquangnhtt'],
                     3:['vientaifjs','sirvesta128','lquangnhtt'],4:['aajayagh','lquangnhtt']}
        jobs=[]
        seen=set(pilot_sources)
        for part,accounts in assignments.items():
            generated=BASE/('baseline-gen-dev'+str(part)+'-assets')
            inputs=generated/'inputs.json'
            committed(inputs)
            rows=read(inputs)['rows']
            sources=sorted({r['source_id'] for r in rows})
            assert not seen & set(sources)
            seen.update(sources)
            for index,account in enumerate(accounts):
                selected=sources[index::len(accounts)]
                assert 1 <= len(selected) <= 8
                bound=2*len(selected)*pilot['wall_s']+900
                assert bound < 32400
                jobs.append(dict(name='baseline-score-dev'+str(part)+'-part'+str(index+1),
                    account=account,generated_folder=str(generated),source_ids=selected,
                    sources=len(selected),samples=7*len(selected),timeout_s=32400,
                    conservative_wall_s=bound,source_rule='Whole sources, sorted and balanced within original generation shard'))
        assert seen == {r['source_id'] for r in expected['rows']} and len(seen) == expected['sources'] == 64
        all_sources=[s for job in jobs for s in job['source_ids']]
        assert len(all_sources) == len(set(all_sources)) == 63
        # Cross-source identical clean PCM would duplicate clean metric requests.
        cleans={}
        for folder in sorted(BASE.glob('fgd-audio-dev-*')):
            path=folder/'collected/fgd-audio/result.json'
            if not path.exists(): continue
            for row in read(path)['rows']:
                source=row['source_id']; digest=row['hashes']['C']['pcm16_wav_sha256']
                if source in cleans: assert cleans[source] == digest
                cleans[source]=digest
        assert set(cleans) == seen and len(set(cleans.values())) == len(cleans), 'Inspect cross-source duplicate clean ownership before scheduling'
        result=dict(utc=utc(),status='LOCKED_DISJOINT_REMAINING_BASELINE_OWNERS',jobs=jobs,
            manifest=dict(path=str(manifest),sha256=sha(manifest)),pilot=dict(path=str(pilot_path),sha256=sha(pilot_path),source_ids=sorted(pilot_sources)),
            pilot_wall_s=pilot['wall_s'],sources=63,samples=441,total_sources_with_pilot=64,
            metric_calls=0,gpu_hours=0,selection=False,clean_hashes_unique=True)
        (DEST/'ownership.json').write_text(json.dumps(result,indent=2)+'\n')
        shutil.copyfile(__file__,DEST/'prepare_baseline_score_parts.py')
        with Path('docs/v21/BASELINES_TRAIN_DEV.md').open('a') as stream:
            stream.write('\n## '+utc()+' — remaining source ownership locked\n\n'
                'Nine disjoint CPU owners cover the remaining 63 sources / 441 variants, with at most eight whole sources each. '
                'All 64 clean PCM identities are distinct across sources; the original seven-variant pilot is excluded from every new owner. '
                'Each bound is twice the measured pilot source time plus 900 seconds, below its nine-hour CPU limit. '
                'Actual bundles bind only completed generation receipts and verified private runtime/cache access; no scoring, quality comparison or selection occurred during planning. '
                'Evidence: `'+str(DEST/'ownership.json')+'`.\n')
        progress('RESULT 5e/baseline ownership locked; 63 sources in nine unique remaining owners, pilot retained. Evidence='+str(DEST/'ownership.json'))
        checkpoint('v21 lock disjoint remaining baseline score owners',
            'Bind ready owner-local sirvesta128 parts to original generation/audio receipts while the alternate private cache is provisioned.',
            [DEST,'docs/v21/BASELINES_TRAIN_DEV.md'])
        print(json.dumps(dict(status=result['status'],jobs=len(jobs),sources=63)),flush=True)
        return
    ownership=DEST/'ownership.json'
    committed(ownership)
    job,=[j for j in read(ownership)['jobs'] if j['name'] == args.name]
    account=job['account']
    assert not (BASE/job['name']).exists()
    generated=Path(job['generated_folder'])
    generated_path,generated_data=verified_result(generated,'fgd-baseline-generated/result.json')
    assert generated_data['status'] == 'COMPLETE_FIXED_BASELINE_GENERATION'
    assert generated_data['metric_calls'] == generated_data['training_steps'] == 0
    wanted=read(generated/'inputs.json')['input_result_sha256']
    audio_paths=[p for p in BASE.glob('fgd-audio-dev-*/collected/fgd-audio/result.json') if sha(p) == wanted]
    audio_path,=audio_paths
    audio=audio_path.parents[2]
    verified_result(audio,'fgd-audio/result.json')
    visqol=BASE/'visqol-setup-2-localefix'
    verified_result(visqol,'visqol-build/result.json')
    # Recover immutable pilot bundle sources as data; never execute source here.
    tree=ast.parse(Path(read(PILOT/'spec.json')['script']).read_text())
    encodings=[n.args[0].value for n in ast.walk(tree) if isinstance(n,ast.Call)
               and isinstance(n.func,ast.Attribute) and n.func.attr == 'b64decode']
    encoded,=encodings
    payload=json.loads(zlib.decompress(base64.b64decode(encoded)))
    assert payload['spec'] == read(PILOT/'inputs.json')
    spec=copy.deepcopy(payload['spec'])
    assert {name:__import__('hashlib').sha256(source.encode()).hexdigest() for name,source in payload['files'].items()} == spec['source_hashes']
    bootstrap=None
    if account == 'sirvesta128':
        datasets=read(PILOT/'spec.json')['datasets']
        bootstrap=BASE/'bootstrap-sir-offline/collected/offline-bootstrap/result.json'
        assert read(bootstrap)['status'] == 'PASS_OFFLINE_PINNED_BOOTSTRAP'
        assert read(ROOT/'metric-cache-v1/verified.json')['status'] == 'VERIFIED_PRIVATE_CACHE_METADATA'
    else:
        cache=ROOT/'combined-cache-lq-v1'
        assert read(cache/'verified.json')['status'] == 'VERIFIED_PRIVATE_CACHE_METADATA'
        ready=read(cache/'runtime-verified.json')
        pin=ready['accounts'][account]
        assert sha(pin['path']) == pin['sha256']
        bootstrap=Path(pin['path'])
        assert read(bootstrap)['status'] == 'PASS_OFFLINE_PINNED_BOOTSTRAP'
        datasets=[read(cache/'manifest.json')['dataset']]
    selected=set(job['source_ids'])
    rows=[r for r in expected['rows'] if r['source_id'] in selected]
    assert len(rows) == job['samples'] and not selected & pilot_sources
    assert {r['id'] for r in rows} <= {r['id'] for r in generated_data['rows']}
    progress('PRE-STEP 5e/bind unique baseline score '+job['name']+': authority=AUTHORIZATION.md fix-3; duplicate check=committed complete-cohort ownership, pilot exclusion, original collection seals and absent score bundle/intent; account='+account+', CPU/GPU=0. Scientific sources remain byte-identical to successful pilot; input permissions checked before launch.')
    local=DEST/job['name']; local.mkdir()
    files={}
    for name,source in payload['files'].items():
        path=local/'sources'/name; path.parent.mkdir(parents=True,exist_ok=True); path.write_text(source)
        files[name]=str(path)
        assert sha(path) == spec['source_hashes'][name]
    spec.update(status='BOUND_FIXED_TRAIN_DEV_BASELINE_PART',rows=rows,
        audio_results=[dict(path=str(audio_path),sha256=sha(audio_path))],
        generated_results=[dict(path=str(generated_path),sha256=sha(generated_path))],
        purpose='Unique disjoint fixed baseline owner from committed remaining-support plan; descriptive only')
    spec['offline_bootstrap']['account']=account
    refs=[read(folder/'submission.json')['ref'].removeprefix('/code/') for folder in [audio,generated,visqol]]
    entry='from offline_bootstrap_worker import main as bootstrap\nbootstrap(bundle["spec"]["offline_bootstrap"])\nfrom stage_metric_cache import main as stage_cache\nstage_cache(bundle["spec"])\nfrom train_dev_baseline_score_worker import main\nmain(bundle["spec"])'
    folder=pack(job['name'],account,files,entry,spec,timeout=job['timeout_s'],datasets=datasets,kernels=refs)
    plan=dict(utc=utc(),status='PREPARED_REQUIRES_PRIVATE_INPUT_ACCESS',jobs=[dict(job,folder=str(folder),source_refs=refs,datasets=datasets,
        spec_sha256=sha(folder/'spec.json'),ownership=dict(path=str(ownership),sha256=sha(ownership)),
        required_bootstrap=dict(path=str(bootstrap),sha256=sha(bootstrap)))],metric_calls=0,gpu_hours=0,selection=False)
    (local/'distribution.json').write_text(json.dumps(plan,indent=2)+'\n')
    progress('RESULT 5e/unique baseline part bound with original sealed inputs and unchanged metric/DSP source bytes. Evidence='+str(local/'distribution.json'))
    checkpoint('v21 bind unique baseline score '+job['name'],
        'Verify original private inputs for this single owner, then submit once after local publication/upload locks release; keep scientific gates closed.',[local/'distribution.json',folder])
    print(json.dumps(dict(status=plan['status'],folder=str(folder),plan=str(local/'distribution.json'))),flush=True)

if __name__ == '__main__':
    main()
