"""Correct metadata interpretation of fixed ASR outputs, with no model calls."""
from collections import Counter
import copy,csv,hashlib,json,time,unittest
from pathlib import Path
from types import SimpleNamespace


def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main(spec):
    assert Path('/kaggle/input').exists(),'Kaggle-only analysis'
    from asr_cap import correct_record
    from ear_validation import validate_ear
    from runlog import append_run,FIELDS
    for name,digest in spec['source_hashes'].items():assert sha(name)==digest
    began=time.monotonic();out=Path('asr-cap-analysis');out.mkdir()
    with (out/'tests.log').open('w') as log:
        tests=unittest.TextTestRunner(stream=log,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromName('test_asr_cap'))
    assert tests.wasSuccessful() and tests.testsRun==4
    raw=Path('asr-raw-records.jsonl').read_bytes();assert hashlib.sha256(raw).hexdigest()==spec['records_sha256']
    originals=[json.loads(line) for line in raw.decode().splitlines()]
    identities=lambda rows:[tuple(r[k] for k in ['source_id','substrate','case','injection_code','level','view','swapped']) for r in rows]
    assert len(originals)==200 and len(set(identities(originals)))==200
    assert set(r['source_id'] for r in originals)==set(spec['source_ids'])
    corrected=[]
    cfg=SimpleNamespace(mode='ASR_METADATA_CAP_CORRECTION',persistent=False,two_gpu=False,vae_fp16=False,amp=False,
        skip_redundant=True,steps=0,solver='none',guidance=1.,seed=20261115,vae_mode='none',prompt_mode='none',input_gain='none',clamp=False,stitch='none')
    for index,original in enumerate(originals):
        start=time.monotonic();row=correct_record(original)
        retained=copy.deepcopy(row)
        for role in ['reference','candidate']:retained[role]['truncated']=original[role]['truncated']
        retained['asr']=original['asr'];retained['scores']['cer']=original['scores']['cer']
        assert retained==original
        corrected.append(row)
        append_run(out/'RUN_REGISTRY.csv',spec,cfg,dict(id=str(index),source_id=row['source_id'],official_split='train'),
            time.monotonic()-start,dict(operation='ASR_metadata_cap_correction',source_id=row['source_id'],
                original_records_sha256=spec['records_sha256'],parent_job=spec['parent_job'],audio_calls=0,model_calls=0))
    assert identities(corrected)==identities(originals)
    (out/'records.jsonl').write_text(''.join(json.dumps(r,allow_nan=False)+'\n' for r in corrected))
    validations={}
    for ear,key in [('Whisper_CER','cer'),('ViSQOL_shared_headroom','quality')]:
        validations[ear]=validate_ear(corrected,{'EINT':key},ear,expected_sources=40,phase='pilot')
    (out/'validation.json').write_text(json.dumps(validations,indent=2,allow_nan=False)+'\n')
    coverage=[]
    for sid in spec['source_ids']:
        for substrate in ['C','Cv']:
            selected=[r for r in corrected if r['source_id']==sid and r['substrate']==substrate]
            coverage.append(dict(source_id=sid,substrate=substrate,n_records=len(selected),
                n_cer_valid=sum(r['scores']['cer'] is not None for r in selected),
                reasons=dict(Counter(r['asr']['reason'] for r in selected))))
    with (out/'RUN_REGISTRY.csv').open() as f:registry=list(csv.DictReader(f))
    for r in registry:r['gpu_h']='0';r['metrics_ref']=spec['kernel_ref']+'/asr-cap-analysis/validation.json'
    with (out/'RUN_REGISTRY.csv').open('w',newline='') as f:\n+        writer=csv.DictWriter(f,fieldnames=FIELDS);writer.writeheader();writer.writerows(registry)
    result=dict(status='COMPLETE_ASR_CAP_ANALYSIS',tests=tests.testsRun,all_pass=tests.wasSuccessful(),
        n_sources=4,n_records=200,coverage=coverage,source_ids=spec['source_ids'],
        total_valid_cer=sum(r['scores']['cer'] is not None for r in corrected),
        pilot_complete_coverage=all(r['scores']['cer'] is not None for r in corrected),
        raw_records_sha256=spec['records_sha256'],records_sha256=sha(out/'records.jsonl'),
        validation_sha256=sha(out/'validation.json'),adopted_ears=[],
        scientific_scope='pilot metadata correction only; original evidence unchanged',
        audio_calls=0,model_calls=0,wall_s=time.monotonic()-began,gpu_h=0)
    (out/'result.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
    print(json.dumps(result),flush=True)
