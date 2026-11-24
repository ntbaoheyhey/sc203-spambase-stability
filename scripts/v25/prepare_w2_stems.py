"""Hash-lock diagnostic stem assets; packaging and metadata only on the Mac."""
import ast,base64,hashlib,json,subprocess,zlib
from datetime import datetime,timezone
from pathlib import Path
from prepare_t0 import unpack
from prepare_ear_pair import verified,sha


def main():
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    proof=Path('outputs/v25/provenance/w2_stem_inputs_aajayagh.json')
    access=json.loads(proof.read_text());assert access['account']=='aajayagh' and not access['sharing_changes']
    readable={r['ref'] for r in access['rows'] if r['private_verified'] and r['metadata_read']}
    reuse={key:row for key,row in access['C_stem_reuse'].items() if row['kernel_ref'] in readable}
    assert len(reuse)==78 and len(access['C_stem_reuse'])==192
    receipt_path=Path('outputs/v25/provenance/analysis_wheels_aajayagh.json')
    receipt=json.loads(receipt_path.read_text());assert receipt['private_verified'] and not receipt['sharing_changes']
    w1,wm,wr=verified('w1-audio-aajayagh-r2','w1-audio/result.json')
    runtime,rm,_=verified('k0-stage-aajayagh-r1','k0-stage/result.json')
    assert access['w1_sha256']==sha(w1)
    t5=unpack(Path('outputs/v25/jobs/t5-assets-r2/run.py'))
    for row in reuse.values():
        assert row['checkpoints']==t5['spec']['demucs_checkpoints']
    settings=next(iter(reuse.values()))['settings']
    assert all(row['settings']==settings for row in reuse.values())
    files={'kaggle_runtime.py':t5['files']['kaggle_runtime.py']}
    for name,path in {'stems.py':'src/v25/toolkit/stems.py','runlog.py':'src/v25/engine/runlog.py',
                      'test_stems.py':'tests/v25/test_stems.py','w2_stems_worker.py':'scripts/v25/w2_stems_worker.py'}.items():
        files[name]=Path(path).read_text();ast.parse(files[name],filename=name)
    assert files['stems.py']==t5['files']['stems.py'],'Keep the calibration separator unchanged'
    job='w2-stems-r1';owner='aajayagh';ref=owner+'/sc203-v25-'+job
    spec=dict(job=job,account=owner,kernel_ref=ref,code_commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
              w1_sha256=sha(w1),sample_sha256=wr['sample_sha256'],runtime_sha256=sha(runtime),
              C_reuse=reuse,settings=settings,wheels=t5['spec']['wheels'],
              analysis_wheels=t5['spec']['analysis_wheels'],demucs_checkpoints=t5['spec']['demucs_checkpoints'],
              source_hashes={name:hashlib.sha256(source.encode()).hexdigest() for name,source in files.items()})
    refs=sorted({r['kernel_ref'] for r in reuse.values()}|{wm['kernel_ref'],rm['kernel_ref']})
    assert set(refs)<=readable
    blob=base64.b64encode(zlib.compress(json.dumps(dict(files=files,spec=spec)).encode(),9)).decode()
    source='''import base64,json,sys,zlib
from pathlib import Path
BLOB="__BLOB__"
if __name__=='__main__':
    b=json.loads(zlib.decompress(base64.b64decode(BLOB)))
    for name,source in b['files'].items():Path(name).write_text(source)
    sys.path.insert(0,str(Path.cwd()))
    from w2_stems_worker import main
    main(b['spec'])
'''.replace('__BLOB__',blob)
    ast.parse(source);folder=Path('outputs/v25/jobs')/job;folder.mkdir(exist_ok=False);(folder/'run.py').write_text(source)
    metadata=dict(id=ref,title='SC203 v25 '+job,code_file='run.py',language='python',kernel_type='script',
                  is_private=True,enable_gpu=True,enable_internet=False,dataset_sources=[receipt['ref']],kernel_sources=refs)
    manifest=dict(account=owner,kernel_ref=ref,code_commit=spec['code_commit'],
                  inputs=[dict(ref=str(p),sha256=sha(p)) for p in [w1,runtime,proof,receipt_path,Path('docs/v25/learn/W2_STEMS.md')]],
                  source_hashes=spec['source_hashes'],script_sha256=sha(folder/'run.py'),outputs=[],start_utc=None,end_utc=None,
                  gpu_hours=0,cpu_hours=0,status='PREPARED',failure_cause=None,timeout_s=7200,attempt=1,
                  created_utc=datetime.now(timezone.utc).isoformat(),result_path='w2-stems/result.json',
                  collect_roots=['w2-stems','runtime-lock.json'],
                  collect_paths=['w2-stems/result.json','w2-stems/RUN_REGISTRY.csv','w2-stems/tests.log','runtime-lock.json'],
                  budget_scope='mentor diagnosis, separate from Phase A',threshold_fitting=False,method_selection=False,
                  precision_policy=dict(separator='HTDemucs FP32; TF32 allowed as T5',active_gpus=2))
    for name,value in [('manifest.json',manifest),('kernel-metadata.json',metadata)]:
        (folder/name).write_text(json.dumps(value,indent=2)+'\n')
    print(job,'PREPARED: 192 items, reuse78 C stems, no local scientific calls')


if __name__=='__main__':main()
