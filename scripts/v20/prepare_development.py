"""Package train feasibility and descriptive codec jobs from frozen manifests."""
import argparse
from pathlib import Path
from pack_job import pack, BASE
from prepare_phase_b_jobs import metric_bundle, read, sha


def dev_bundle():
    files, spec = metric_bundle()
    files.update({p: 'scripts/v20/'+p for p in ('dev_worker.py', 'm1.py', 's2_lite.py')})
    files.update({p: 'scripts/v16/'+p for p in ('b1_transfer.py', 'b1_selection_transform.py', 'b1_selected_transfer.py')})
    spec['m1_config'] = dict(steps=40, loudness_weight=.1, envelope_weight=.1)
    spec['cstar_config'] = read('FROZEN_SELECTION_v18.json')['config']
    spec['implementation_hashes'] = {p: sha(v) for p, v in files.items()}
    return files, spec


def completed_codec_scores(shard):
    from codec_score_owners import completed_owner_folders
    expected = {r['id']:r['source_id'] for r in read(BASE/'data/dev.json')['rows'] if r['role']=='dev-'+str(shard)}
    folders = completed_owner_folders(BASE, shard)
    assert folders, 'No completed dev codec score bundle'
    seen = set()
    for folder in folders:
        assert read(folder/'latest-status.json')['status'] == 'COMPLETE', str(folder)
        result = read(folder/'collected/codec/result.json')
        assert result['status'] == 'COMPLETE_DESCRIPTIVE' and result['cohort'] == 'dev'
        rows = result['rows']; ids = {r['sample_id'] for r in rows}
        assert len(ids) == len(rows) == result['samples'] and not ids & seen
        assert ids == {r['sample_id'] for r in read(folder/'inputs.json')['rows']}
        assert all(r['sample_id'] in expected and r['source_id']==expected[r['sample_id']] for r in rows)
        assert all(sum(r['source_id']==s for r in rows)==7 for s in {r['source_id'] for r in rows})
        seen |= ids
    assert seen == set(expected) and len(seen) == 168
    return folders


def g1():
    pilot = BASE/'generation-pilot'
    result = read(pilot/'collected/generated/result.json')
    assert result['status'] == 'COMPLETE' and result['completed'] == result['expected'] == 70
    files, spec = dev_bundle()
    spec.update(phase='G1', rows=read(pilot/'inputs.json')['rows'])
    assert all(r['official_split'] == 'train' for r in spec['rows'])
    return [pack('g1', 'aajayagh', files,
        'from kaggle_runtime import configure\nconfigure()\nfrom dev_worker import main\nmain(bundle["spec"])',
        spec, timeout=21600, kernels=[read(BASE/(name+'/submission.json'))['ref'].removeprefix('/code/')
            for name in ('inputs-1-headerfix', 'generation-pilot')])]


def g2():
    first=read(BASE/'g1/collected/dev-results/result.json')
    assert first['status']=='PASS' and first['sources']==10 and first['samples']==70
    assert set(first['power'])=={'ssim','pq'}
    assert read(BASE/'generation-remaining-1/collected/generated/result.json')['status']=='COMPLETE'
    codec_folders = completed_codec_scores(1)
    assert (BASE/'pre-g2-review.json').is_file(), 'Commit power and codec interpretation before G2'
    review=read(BASE/'pre-g2-review.json')
    causal=review['causal_analysis']
    assert sha(causal['path'])==causal['sha256']
    decision=read(causal['path'])
    assert decision['status']=='COMPLETE' and decision['g2_allowed'] is True
    assert decision['decision_branch']=='CODEC_G2_ALLOWED'
    assert decision['extension_required'] is False
    # The decision and report must already be committed before packaging G2.
    import subprocess
    for path in (str(BASE/'pre-g2-review.json'),causal['path'],'docs/v20/CAUSAL_ABLATION.md'):
        assert subprocess.check_output(['git','show','HEAD:'+path])==Path(path).read_bytes()
    ablation=[]
    inherited_codec_refs=set()
    for chunk in range(1,5):
        folder=BASE/('ablation-score-1-'+str(chunk))
        assert read(folder/'latest-status.json')['status']=='COMPLETE'
        assert read(folder/'collected/ablation-scored/result.json')['status']=='COMPLETE'
        ablation.append(read(folder/'submission.json')['ref'].removeprefix('/code/'))
        inherited_codec_refs.update(read(folder/'spec.json')['kernels'])
    codec_refs={read(folder/'submission.json')['ref'].removeprefix('/code/') for folder in codec_folders}
    assert codec_refs <= inherited_codec_refs, 'Every codec cache must be inherited through ablation outputs'
    files,spec=dev_bundle()
    spec.update(phase='G2',causal_analysis=causal,
        rows=[r for r in read(BASE/'data/dev.json')['rows'] if r['role']=='dev-1'])
    assert len(spec['rows'])==168
    return [pack('g2','aajayagh',files,
        'from kaggle_runtime import configure\nconfigure()\nfrom dev_worker import main\nmain(bundle["spec"])',
        spec,timeout=43200,kernels=['aajayagh/sc203-v20-'+name+'-20261110' for name in
            ('inputs-1-headerfix','generation-pilot','generation-remaining-1','g1')]+ablation)]


def codec():
    assets = read('outputs/v5_panel_20261106T025157Z/accounts/lquangnhtt/sc203-frozen-assets-20261106/payload/SC203_ASSETS.json')
    assets['files'] = [r for r in assets['files'] if r['role'] == 'vae']
    assets['models'] = {k: v for k, v in assets['models'].items() if k == 'vae'}
    manifest = read(BASE.parent/'official-execution-preflight-v2/test_manifest.json')['rows']
    grouped = {}
    for row in sorted(manifest, key=lambda r: r['sample_id']):
        source = row['source_id']; pin = row['audio']['clean']['sha256']
        if source in grouped:
            assert grouped[source]['clean_sha256'] == pin
        else:
            grouped[source] = dict(source_id=source, sample_id=row['sample_id'],
                clean_sha256=pin, official_split='test')
    assert len(grouped) == 200
    dev = read(BASE/'data/dev.json')['rows']
    folders = []
    for i, account in enumerate(('aajayagh', 'lquangnhtt'), 1):
        rows = list(grouped.values()) if i == 1 else []
        selected = {}
        for row in sorted(dev, key=lambda r: r['id']):
            if row['role'] == 'dev-'+str(i):
                selected.setdefault(row['source_id'], dict(source_id=row['source_id'],
                    sample_id=row['id'], official_split='train'))
        assert len(selected) == 24
        rows += list(selected.values())
        kernels = [account+'/sc203-v20-inputs-'+str(i)+'-headerfix-20261110']
        if i == 1: kernels += ['aajayagh/sonicmaster-1400-infer-'+str(j) for j in range(1, 5)]
        files = {p: 'scripts/v20/'+p for p in ('codec_generate.py', 'generation_worker.py', 'kaggle_runtime.py')}
        folders.append(pack('codec-generate-'+str(i), account, files,
            'from kaggle_runtime import configure\nconfigure()\nfrom codec_generate import main\nmain(bundle["spec"])',
            dict(rows=rows, assets=assets), timeout=43200,
            datasets=[account+('/sonicmaster-private-vae-f21265c1' if i == 1 else '/sc203-frozen-assets-20261106')], kernels=kernels))
    return folders


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('step', choices=['g1', 'g2', 'codec'])
    for folder in {'g1':g1,'g2':g2,'codec':codec}[parser.parse_args().step](): print(folder)
