"""Package one fixed TRAIN16 paired execution for each preregistered model."""
import argparse
import json
from pathlib import Path
import sys
sys.path[:0]=['scripts/v25','scripts/v30']
from package_h3 import package,sha
from prepare_ear_pair import verified


def main():
    parser=argparse.ArgumentParser();parser.add_argument('model',choices=['audiosr','resemble','apollo'])
    args=parser.parse_args();model=args.model
    cp=Path('outputs/v30/cohorts/h3_train16.json');cohort=json.loads(cp.read_text())
    pinpath=Path('outputs/v30/provenance/h3_source_pins.json');pins=json.loads(pinpath.read_text())
    sp,sm,stage=verified('v26-k1plus-stage-pilot-r1','fresh-stage/result.json')
    assert [r['source_id'] for r in stage['rows']]==cohort['source_ids']
    assert stage['cohort_sha256']==cohort['parent_sha256']
    inputs=[cp,pinpath,sp];kernels=[sm['kernel_ref']]
    if model=='audiosr':
        ep,em,env=verified('v26-generality-audiosr-env-r2','audiosr-env/result.json')
        proof=Path('outputs/v29/provenance/audiosr_dependency_remedy_verified.json')
        p=json.loads(proof.read_text());assert p['result_sha256']==sha(ep)
        lock_sha=p['requirements_lock_sha256']
        source=Path('.qa/v29/audiosr-source')/('versatile_audio_super_resolution-'+pins['audiosr_source']['commit'])
        model_pin=pins['models']['haoheliu/audiosr_basic'];repo='haoheliu/audiosr_basic'
        weight=model_pin['weights'][0]
    else:
        ep,em,env=verified('v30-h3-environment-r1','h3-environment/result.json')
        proof=Path('outputs/v30/provenance/v30-h3-environment-r1_verified.json')
        assert json.loads(proof.read_text())['result_sha256']==sha(ep)
        lock=ep.parent/'requirements-lock.txt';lock_sha=sha(lock);inputs.append(lock)
        source=Path('.qa/v30/h3-source')/model
        if model=='resemble':
            model_pin=pins['models']['ResembleAI/resemble-enhance'];repo='ResembleAI/resemble-enhance'
            weight=next(w for w in model_pin['weights'] if w['rfilename'].endswith('.pt'))
        else:
            model_pin=pins['apollo_model'];repo='JusperLee/Apollo'
            weight=next(w for w in model_pin['files'] if w['rfilename']=='pytorch_model.bin')
    inputs += [ep,proof];kernels.append(em['kernel_ref'])
    checkpoint=dict(url=f'https://huggingface.co/{repo}/resolve/{model_pin["revision"]}/{weight["rfilename"]}',
        sha256=weight['lfs']['sha256'],bytes=weight['lfs']['size'],repository=repo,revision=model_pin['revision'])
    files=[Path('scripts/v30')/n for n in ['h3_inference_worker.py','h3_model_worker.py','package_h3.py']]
    upstream={str(p.relative_to(source)):sha(p) for p in sorted(source.rglob('*.py')) if '__pycache__' not in p.parts}
    assert upstream
    settings=dict(dtype='float32',seed=42,input_seconds=28,chunk_seconds=15,overlap_seconds=2,
        bootstrap_draws=10000,bootstrap_seed=20261119,models_locked=True,
        audiosr=dict(ddim_steps=50,guidance=3.5,ddim_eta=1.0),
        resemble=dict(nfe=32,solver='midpoint',lambd=0.5,tau=0.5),
        apollo=dict(chunk_batch_size=1,chunk_pad_samples=0),
        feasibility='FINITE_FULL_SUPPORT_WITHIN_ACTUAL_T4_TOTAL',quality_gate='docs/v30/prereg/H3.md')
    spec=dict(source_ids=cohort['source_ids'],parent_cohort_sha256=cohort['parent_sha256'],
        stage=dict(kernel_ref=sm['kernel_ref'],sha256=sha(sp)),settings=settings,
        environment=dict(kernel_ref=em['kernel_ref'],sha256=sha(ep),result_path=em['result_path'],
            archive=env['environment_archive'],requirements_lock_sha256=lock_sha),
        checkpoint=checkpoint,upstream_file_hashes=upstream)
    if model=='resemble':
        hp=Path('.qa/v30/h3-source/resemble/hparams-stage2.yaml')
        spec['hparams']=dict(url=f'https://huggingface.co/{repo}/resolve/{model_pin["revision"]}/enhancer_stage2/hparams.yaml',
            sha256=sha(hp),bytes=hp.stat().st_size)
    package(f'v30-h3-{model}-infer-r1','inference',model,{p.name:p.read_text() for p in files},spec,
        [*inputs,*files,Path('scripts/v30/prepare_h3_inference.py')],kernels,
        'h3-inference','h3_inference_worker',gpu=True,internet=True)


if __name__=='__main__':main()
