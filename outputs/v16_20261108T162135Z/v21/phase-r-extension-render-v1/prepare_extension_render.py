"""Prepare immutable extension render bundles from completed original audio."""
import argparse
import copy
import json
import math
from pathlib import Path
import shutil
import subprocess
import sys
sys.path[:0] = ['scripts/v21','scripts/v20']
from phase_r_step import checkpoint, progress, read, reenter, sha, utc
from pack_job import pack, BASE

p = argparse.ArgumentParser(description=__doc__)
p.add_argument('part', type=int, choices=range(0,7))
args = p.parse_args()
reenter()
root = BASE.parent/'v21'
common = root/'phase-r-extension-render-v1'
manifest = root/'phase-r-extension-v1/new-sources.json'
old = read(BASE/'generation-pilot/inputs.json')
if args.part == 0:
    assert not common.exists()
    progress('PRE-STEP R/extension render preparation: authority=AUTHORIZATION.md v20c single registered extension and fix-3; duplicate check=frozen sixty new sources and absent render owners; account=none/GPU=0. Preserve scientific worker calculations; add only local generated-file discovery and strict mounted checkpoint verification. No model or metric call.')
    common.mkdir()
    files = ['extension_render_worker.py','test_extension_render.py','prepare_extension_render.py']
    for name in files:
        shutil.copyfile(Path('.qa/v21/scripts')/name, common/name)
    original = Path('scripts/v20/ablation_generate.py').read_text()
    needle = "for p in Path('/kaggle/input').rglob('generated/*/receipt.json'):"
    replacement = "for p in list(Path('/kaggle/input').rglob('generated/*/receipt.json')) + list(Path('generated').glob('*/receipt.json')):"
    assert original.count(needle) == 1
    patched = original.replace(needle,replacement)
    assert patched.replace(replacement,needle) == original
    temporary = Path('.qa/v21/scripts/extension_ablation_generate.py')
    temporary.write_text(patched)
    subprocess.run(['python3','-m','py_compile',str(temporary),*[str(Path('.qa/v21/scripts')/name) for name in files]],check=True)
    shutil.copyfile(temporary,common/'ablation_generate.py')
    test = subprocess.run(['python3','.qa/v21/scripts/test_extension_render.py'],capture_output=True,text=True)
    assert test.returncode == 0
    (common/'tests.log').write_text(test.stdout+test.stderr)
    timing = {}
    for stage, name, sub in [('vs','generation-pilot','generated'),('ablation','ablation-generate-1','ablation-generated'),('codec','codec-generate-2','codec-generated'),('ms','codec-ms-cpu-1','codec-ms-cpu')]:
        path = BASE/name/'collected'/sub/'result.json'
        result = read(path)
        assert result['status'] == 'COMPLETE'
        seconds = [row['seconds'] for row in result['rows']]
        assert all(math.isfinite(s) and s > 0 for s in seconds)
        units = {'vs':70,'ablation':180,'codec':10,'ms':10}[stage]
        timing[stage] = dict(path=str(path),sha256=sha(path),observed_max_seconds=max(seconds),
            observed_wall_seconds=result['wall_s'],units_per_owner=units,
            conservative_stage_seconds=math.ceil(2*units*max(seconds)+600))
    receipt = dict(utc=utc(),status='PREPARED_UNSUBMITTED',tests=8,metric_calls=0,model_calls=0,gpu_hours=0,
        original_ablation_worker_sha256=sha('scripts/v20/ablation_generate.py'),
        adapted_ablation_worker_sha256=sha(common/'ablation_generate.py'),
        only_ablation_change='Input discovery also includes the same owner local generated/*/receipt.json; all numeric code identical.',
        model_loading='Identical frozen weights, seed, solver, precision and source code. Strict mounted hashes replace optional network fallback.',
        timing=timing,manifest_sha256=sha(manifest))
    (common/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
    with Path('docs/v21/PHASE_R_EXTENSION.md').open('a') as stream:
        stream.write('\n## '+utc()+' — registered render preparation\n\n'
            'Eight synthetic input/asset-integrity tests pass. Each ten-source GPU owner will run the original fixed V/S generation then the registered ablations in separate child processes; only ablation discovery additionally reads that owner\'s local V/S receipts. Numeric worker code and model settings are unchanged. Separate CPU owners run the original clean L/R and M/S codec workers. Strict mounted checkpoint hashes prohibit fallback downloads. Every immutable owner requires its original completed audio receipt, verified private datasets, passing offline bootstrap, and fresh quota before GPU launch. Stage limits use twice the observed maximum per-item runtime plus 600 seconds; they are checked against total session limits. No render or metric has run. Evidence: `'+str(common/'receipt.json')+'`.\n')
    progress('RESULT R/extension render preparation: eight synthetic tests pass; mounted-only asset loading and numerical-worker identity recorded; unique bundles await completed audio owners. Evidence='+str(common/'receipt.json'))
    checkpoint('v21 prepare pinned extension rendering and integrity guards',
        'Collect completed extension-audio owners once; bind their original receipt hashes into unique CPU/GPU bundles, verify private inputs/models and current quota before launch.',[common,'docs/v21/PHASE_R_EXTENSION.md'])
else:
    index = args.part
    audio = BASE/('extension-audio-'+str(index))
    source = read(audio/'inputs.json')
    account = source['account']
    dest = common/('part-'+str(index))
    assert not dest.exists()
    receipt_path = audio/'metadata-collection.json'
    assert receipt_path.is_file(), 'Await original audio collection'
    collection = read(receipt_path)
    assert all(sha(pin['path']) == pin['sha256'] for pin in collection['files'])
    audio_result = audio/'collected/prepared-audio/result.json'
    result = read(audio_result)
    assert result['status'] == 'COMPLETE' and result['sources'] == 10
    assert result['expected'] == result['completed'] == 70 and result['metric_calls'] == 0
    assert result['manifest_sha256'] == sha(manifest) and result['official_split'] == 'train'
    progress('PRE-STEP R/extension render owner '+str(index)+': authority=AUTHORIZATION.md registered extension and fix-3; duplicate check=unique new train sources, original complete audio hash receipt, absent render owner folders; account='+account+', GPU=0 preparation only. GPU launch still requires fresh quota, exact recipient access and private model verification.')
    dest.mkdir()
    common_receipt = read(common/'receipt.json')
    files = {name:str(common/name) for name in ['extension_render_worker.py','test_extension_render.py','ablation_generate.py']}
    files.update({name:'scripts/v20/'+name for name in ['generation_worker.py','codec_generate.py','codec_ms_cpu.py','kaggle_runtime.py']})
    files['offline_bootstrap_worker.py'] = '.qa/v21/scripts/offline_bootstrap_worker.py'
    files['wheels-expected.json'] = str(root/'offline-wheels-v1/expected.json')
    files['extension-manifest.json'] = str(manifest)
    for name in old['source_hashes']:
        path = 'vendor/sonicmaster/'+name
        assert sha(path) == old['source_hashes'][name]
        files[name] = path
    dataset_pin = Path('outputs/v5_panel_20261106T025157Z/accounts/lquangnhtt/sc203-frozen-assets-20261106/verified.json')
    model_dataset = read(dataset_pin)['dataset']
    assert read(dataset_pin)['status'] == 'verified_private'
    datasets = [model_dataset,*read(audio/'spec.json')['datasets']]
    ref = read(audio/'submission.json')['ref'].removeprefix('/code/')
    entry = ('from offline_bootstrap_worker import main as bootstrap\nbootstrap(bundle["spec"]["offline_bootstrap"])\n'
        'import unittest\nfrom test_extension_render import ExtensionRenderTests\n'
        'tested=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(ExtensionRenderTests))\n'
        'assert tested.wasSuccessful() and tested.testsRun==8\n'
        'from extension_render_worker import main\nmain(bundle["spec"])')
    jobs = []
    for mode, stages in [('gpu',['vs','ablation']),('cpu',['codec','ms'])]:
        bounds = {stage:common_receipt['timing'][stage]['conservative_stage_seconds'] for stage in stages}
        timeout = sum(bounds.values())+300
        assert timeout+600 < 10800
        spec = dict(rows=source['rows'],source_ids=source['source_ids'],dataset_revision=source['dataset_revision'],
            assets=old['assets'],code_commit=old['code_commit'],source_hashes=old['source_hashes'],
            manifest_sha256=sha(manifest),audio_result_sha256=sha(audio_result),
            bundle_sources={name:sha(path) for name,path in files.items()},
            offline_bootstrap=source['offline_bootstrap'],stage_bounds_seconds=bounds,
            worker_timeout_s=timeout,mode=mode,training=False,metric_calls=0,model_downloads_allowed=False,
            registered_extension_only=True)
        folder = pack('extension-'+('render-' if mode=='gpu' else 'codec-')+str(index),
            account,files,entry,spec,gpu=mode=='gpu',timeout=timeout+600,datasets=datasets,kernels=[ref])
        mapping = dest/'asset-mapping.json'
        meta = read(folder/'spec.json'); meta['asset_mapping']=str(mapping)
        (folder/'spec.json').write_text(json.dumps(meta,indent=2)+'\n')
        jobs.append(dict(account=account,folder=str(folder),source_refs=[ref],dataset=model_dataset,
            asset_mapping=str(mapping),dataset_evidence=dict(path=str(dataset_pin),sha256=sha(dataset_pin)),
            audio_result=dict(path=str(audio_result),sha256=sha(audio_result)),
            source_ids=source['source_ids'],spec_sha256=sha(folder/'spec.json'),mode=mode,
            required_bootstrap=source['required_bootstrap']))
    plan = dict(utc=utc(),status='PREPARED_REQUIRES_PRIVATE_ACCESS_AND_FRESH_QUOTA',jobs=[jobs[0]],
        cpu_job=jobs[1],sources=10,samples=70,training=False,metric_calls=0,gpu_hours=0)
    (dest/'plan.json').write_text(json.dumps(plan,indent=2)+'\n')
    progress('RESULT R/extension render owners prepared: part '+str(index)+' on '+account+', CPU/GPU owners fixed to original audio and unchanged scientific source hashes; no submission or metric call. Evidence='+str(dest/'plan.json'))
    checkpoint('v21 bind extension render owners '+str(index),
        'Verify private input and model/wheel mappings, then launch each unique registered extension owner only after quota/session checks; retain all original collectors.',[dest,*[j['folder'] for j in jobs]])
    print(json.dumps(dict(plan=str(dest/'plan.json'),jobs=[j['folder'] for j in jobs])),flush=True)
