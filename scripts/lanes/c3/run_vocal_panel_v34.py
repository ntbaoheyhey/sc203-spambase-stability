"""Stage the vocal endpoint's existing reference and delivered arm waveforms."""
import argparse
import hashlib
import json
import math
from pathlib import Path
from devfit32_inputs_v34 import cohort,OUT
from kaggle_v34 import program,submit,collect
from guard_c3 import guard


def compact_resume(records,rows,models,recipe):
    """Transport measured scalars after binding them to the current waveform and separator pins."""
    packed={}
    for record in records:
        key,arm,model=(record[k] for k in ('row_id','arm','model'))
        row=rows[key]
        if (record['source_id']!=row['source_id'] or record['recipe']!=recipe or model not in models
                or record['clean_sha']!=row['arms']['C']['sha256'] or record['arm_sha']!=row['arms'][arm]['sha256']):
            raise ValueError('Vocal checkpoint has a different source, waveform or separator recipe')
        values=record['distance'],record['floor']
        if not all(v is None or math.isfinite(v) for v in values):
            raise ValueError('Nonfinite vocal checkpoint')
        packed.setdefault((key,arm,model),values)
    return [[*slot,*values] for slot,values in packed.items()]


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('action',choices=('submit','collect'));p.add_argument('owner');p.add_argument('name')
    p.add_argument('--request',type=Path,action='append',default=[])
    p.add_argument('--resume',action='append',default=[]);p.add_argument('--seconds',type=int,default=2100)
    p.add_argument('--paired-controls',action='store_true',help='Collect same-w vocal contrasts for delivered controls')
    p.add_argument('--arm',action='append',default=[],help='Measure only these delivered arms. C is always the clean anchor.')
    p.add_argument('--focus-eq-panel',action='store_true',help='Use only the nine vocal variants in the locked DeepAFx panel')
    p.add_argument('--summary-only',action='store_true',help='Join collected distance checkpoints on Kaggle CPU')
    p.add_argument('--focus-eq-table',action='store_true',help='Collect vocal contrasts for the DeepAFx panel')
    p.add_argument('--source-table',action='store_true',help='Collect source-level distances and recovery components')
    p.add_argument('--oracle-table',action='store_true',help='Collect the E2 clean-roundtrip recovery contrast')
    args=p.parse_args()
    if args.action=='collect':
        files={'vocal_summary.csv','result.json'}
        if not args.summary_only:files.add('distances.jsonl')
        if args.focus_eq_table:files.add('vocal_focus_eq.csv')
        if args.source_table:files.add('vocal_sources.csv')
        if args.oracle_table:files.add('oracle_vocal_summary.csv')
        if args.paired_controls:files.add('vocal_paired.csv')
        collect(args.owner,args.name,files,'vocal_panel',OUT/'devfit32_v34'/args.name,include_failed=True,
                optional_on_failure=() if args.summary_only else files-{'distances.jsonl'})
    else:
        lock,membership=cohort()
        pin=json.loads(Path('src/lanes/c3/eval/separator_pins.json').read_text())
        bundle=json.loads(Path('src/lanes/c3/eval/separator_sources.json').read_text())
        kernels=set(pin['kernel_sources']);datasets=set(pin['dataset_sources'])
        rows={k:dict(row_id=k,source_id=v['source_id'],arms={}) for k,v in membership.items() if v['vocal_label']=='vocal'}
        assert len(rows)==119 and len({r['source_id'] for r in rows.values()})==17
        eq_keys={k for k in rows if membership[k]['types'] in (['dark'],['xband'])
                 and not membership[k]['hidden_clipping'][0]}
        if args.focus_eq_panel:
            rows={k:r for k,r in rows.items() if k in eq_keys}
        selected=set(args.arm)
        wave_refs={}
        for sn in ['latent-fit4-r1','latent-fit-p001-r2']:
            folder=OUT/'jobs'/('c3-v33-'+sn)
            source=json.loads((folder/'manifest.json').read_text())['kernel_ref']
            kernels.add(source)
            for path in folder.glob('collected/c3-v33-latents/items/*/record.json'):
                r=json.loads(path.read_text());k=r['row_id']
                if k not in rows:continue
                files={f['name']:f['sha256'] for f in r['files']}
                for a,filename in [('C','C.flac'),('S','S.wav'),('X','X.flac'),('Cv_FLOAT','Cv_FLOAT.wav')]:
                    rows[k]['arms'][a]=dict(path=f'c3-v33-latents/items/{k}/{filename}',sha256=files[filename])
                    wave_refs[k,a]=source
        assert all(len(r['arms'])==4 for r in rows.values())
        def add_pin(arms,name,pin):
            stored=arms.setdefault(name,{f:pin[f] for f in ('path','sha256')})
            assert stored['sha256']==pin['sha256']
            if pin.get('pcm_float32_sha256'):
                assert stored.setdefault('pcm_float32_sha256',pin['pcm_float32_sha256'])==pin['pcm_float32_sha256']
        for path in args.request:
            request=json.loads(path.read_text());assert request['split_lock_sha256']==lock and request['split']=='DEV_FIT'
            kernels.update(request['kernel_sources']);datasets.update(request.get('dataset_sources',[]))
            correct=request.get('requested_comparisons',{}).get('reference',{})
            kernels.update(correct.get('raw_comparison_mounts',[]))
            for item in request['items']:
                k=item['row_id']
                if k not in rows:continue
                for a in request['candidate_arms']:
                    if selected and a not in selected:continue
                    add_pin(rows[k]['arms'],a,item['arms'][a])
                    wave_refs.setdefault((k,a),item['arms'][a].get('kernel_ref'))
                    if a in item.get('paired_correct_x',{}):
                        correct_arm=correct['per_strength'][a]
                        paired_pin=item['paired_correct_x'][a]
                        add_pin(rows[k]['arms'],correct_arm,paired_pin)
                        wave_refs.setdefault((k,correct_arm),paired_pin.get('kernel_ref'))
        if selected:
            for r in rows.values():
                r['arms']={a:pin for a,pin in r['arms'].items() if a=='C' or a in selected}
            rows={k:r for k,r in rows.items() if len(r['arms'])>1}
            if selected - {a for r in rows.values() for a in r['arms']}:
                raise ValueError('Missing one or more selected vocal arms')
            needed={wave_refs[k,a] for k,r in rows.items() for a in r['arms']}
            if None not in needed:
                if not needed<=kernels:
                    raise ValueError('Vocal waveform source missing from the delivered request')
                kernels=set(pin['kernel_sources']) | needed
        eq_present={k for k,r in rows.items() if 'DEEPAFX_ST_EQ' in r['arms']}
        if eq_present and eq_present != eq_keys:
            raise ValueError('The delivered DeepAFx vocal rows differ from the locked subset')
        rows=dict(sorted(rows.items(),key=lambda kv:(kv[0] not in eq_present,kv[1]['source_id'],kv[0])))
        resume_rows, resume_refs = [], []
        for ref in args.resume:
            owner,slug=ref.split('/')
            guard(owner,ref)
            assert slug.startswith('sc203-c3-v34-vocal')
            previous = OUT/'devfit32_v34'/ref.split('/')[1]
            checkpoint=previous/'distances.jsonl'
            # A terminated worker may have flushed more measurements than its last progress record.
            with checkpoint.open() as stream:
                saved=[json.loads(line) for line in stream]
            manifest=previous/'result.json'
            if manifest.is_file():
                body=json.loads(manifest.read_text())
                assert body['status'] in ('PARTIAL','COMPLETE')
                if body['status']=='COMPLETE':
                    assert body['complete']==len(saved)
                else:
                    assert body['complete']<=len(saved)
            if args.summary_only and owner==args.owner:
                resume_refs.append(dict(ref=ref,complete=len(saved)))
            else:
                resume_rows.extend(r for r in saved if r['row_id'] in rows and r['arm'] in rows[r['row_id']]['arms'])
        cal=json.loads(Path('outputs/v29/provenance/train_selection_residual_v29b.json').read_text())['calibration']
        sources=['src/lanes/c3/eval/extractors.py','src/lanes/c3/eval/c1_runtime.py']
        files={f:Path(f).read_text() for f in sources}
        files['localisation_metric_helpers.py']=Path('scripts/v29/localisation_metric_helpers.py').read_text()
        recipe=hashlib.sha256(json.dumps([pin,bundle['payload_sha256'],cal,files],sort_keys=True).encode()).hexdigest()
        spec=dict(pin=pin,bundle=bundle,files=files,calibration=cal,recipe=recipe,
                  rows=list(rows.values()),resume_compact=compact_resume(resume_rows,rows,pin['models'],recipe),
                  resume_refs=resume_refs,
                  worker_seconds=args.seconds-min(360,max(60,args.seconds//8)))
        if args.summary_only:
            if not args.resume:
                p.error('--summary-only requires collected distance checkpoints in --resume')
            spec.update(summary_only=True,resume_refs=resume_refs,files={},bundle={},calibration={})
            kernels={r['ref'] for r in resume_refs}
            datasets=set()
        submit(args.owner,args.name,program(Path('src/lanes/c3/vocal_panel_v34.py'),spec,'vocal_panel'),
               sorted(kernels),sorted(datasets),gpu=not args.summary_only,timeout=args.seconds)
