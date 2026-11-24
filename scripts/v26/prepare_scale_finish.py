"""Package only verified scalar summaries and all ten FAD draw tables; no local CI."""
import hashlib
import json
from pathlib import Path
from prepare_scale_analysis import package,unpack,verified


def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def collected_file(result_path,manifest,relative):
    path=result_path.parent/relative
    assert any(o['path']==str(path) and o['sha256']==sha(path) for o in manifest['outputs'])
    return path


def main():
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    cp=Path('outputs/v26/cohorts/k1plus_train64.json');cohort=json.loads(cp.read_text());ids=cohort['source_ids']
    proof,fm,fr=verified('v26-k1plus-scale-tests-r1','scale-tests/result.json')
    assert fr['all_pass'] and fr['tests']==17
    for name,path in [('scale_contract.py','scripts/v26/scale_contract.py'),('test_scale_contract.py','tests/v26/test_scale_contract.py')]:assert sha(path)==fm['source_hashes'][name]
    dp,dm,desc=verified('v26-k1plus-scale-descriptive-r1','scale-descriptive/result.json')
    assert desc['status']=='COMPLETE_FRESH_SCALE_DESCRIPTIVE' and desc['source_ids']==ids and desc['n_sources']==64
    assert desc['cohort_sha256']==sha(cp) and desc['bootstrap_draws']==10000 and desc['seed']==20261117
    inputs=[cp,proof,dp,Path('docs/v26/prereg/K1plus.md'),Path('docs/v26/prereg/K1PLUS_SCALE_IMPLEMENTATION.md')]
    files={'descriptive-result.json':dp.read_text()};selected={k:{r:{} for r in ['tail','whole']} for k in ['raw','aligned']}
    for metric in ['pq','visqol','mel_ssim','kl']:
        path=collected_file(dp,dm,f'contrasts-{metric}.jsonl');inputs.append(path)
        assert any(r['path']==path.name and r['sha256']==sha(path) for r in desc['files'])
        for line in path.read_text().splitlines():
            row=json.loads(line)
            if row['contrast']!='S_on-S_off' or row['region'] not in ['tail','whole']:continue
            if row['region']=='tail' and metric not in ['pq','visqol']:continue
            target=selected['aligned' if row['aligned'] else 'raw'][row['region']]
            assert metric not in target;target[metric]=row
    for alignment in selected.values():
        assert set(alignment['tail'])=={'pq','visqol'}
        assert set(alignment['whole'])=={'pq','visqol','mel_ssim','kl'}
    files['primary-scalars.json']=json.dumps(selected,sort_keys=True,allow_nan=False)
    rp=collected_file(dp,dm,'inference-runtime.json');inputs.append(rp);files['inference-runtime.json']=rp.read_text()
    assert any(r['path']==rp.name and r['sha256']==sha(rp) for r in desc['files'])
    expected=None;shard_provenance=[]
    for part in range(10):
        p,m,r=verified(f'v26-k1plus-scale-fad-p{part}-r1','scale-fad/result.json')
        assert r['status']=='COMPLETE_K1PLUS_SCALE_FAD_SHARD' and r['part']==part
        assert r['source_ids']==ids and r['n_sources']==64 and r['cohort_sha256']==sha(cp)
        assert r['evaluator_binding']==desc['evaluator_binding'] and r['contract_sha256']==sha('scripts/v26/scale_contract.py')
        assert r['pinned_fad_sha256']==fm['source_hashes']['pinned_fad.py']
        binding={key:r[key] for key in ['source_ids','cohort_sha256','evaluator_binding','embeddings_sha256','pinned_fad_sha256','contract_sha256']}
        if expected is None:expected=binding
        assert binding==expected
        table=collected_file(p,m,'draws.jsonl');assert sha(table)==r['draw_table_sha256']
        inputs.extend([p,table]);files[f'fad-{part}-result.json']=p.read_text();files[f'fad-{part}-draws.jsonl']=table.read_text()
        shard_provenance.append(dict(kernel_ref=m['kernel_ref'],result_sha256=sha(p),draws_sha256=sha(table)))
    payload_hashes={n:hashlib.sha256(s.encode()).hexdigest() for n,s in files.items()}
    old=unpack(Path('outputs/v25/jobs/t0-score-r2/run.py'))
    files.update({n:old['files'][n] for n in ['offline_bootstrap_worker.py','kaggle_runtime.py','wheels-expected.json']})
    for name in ['scale_contract.py','scale_finish_worker.py']:files[name]=Path('scripts/v26',name).read_text()
    spec=dict(item='k1plus',expected=expected,source_ids=ids,payload_hashes=payload_hashes,
        provenance=dict(descriptive_ref=dm['kernel_ref'],descriptive_sha256=sha(dp),fad_shards=shard_provenance,
                        fixtures_sha256=sha(proof),selected_scalars_source_hashes={str(p):sha(p) for p in inputs}))
    result=package('v26-k1plus-scale-finish-r1','sirvesta128',files,spec,inputs,'scale-finish')
    folder=Path('outputs/v25/jobs')/result['job'];folder.mkdir(exist_ok=False);(folder/'run.py').write_text(result['code'])
    for name,key in [('manifest.json','manifest'),('kernel-metadata.json','metadata')]:(folder/name).write_text(json.dumps(result[key],indent=2)+'\n')
    print(json.dumps(dict(job=result['job'],n_sources=64,shards=10,numerical_execution=False,submitted=False)))


if __name__=='__main__':main()
