"""Stage the vocal endpoint's existing reference and delivered arm waveforms."""
import argparse
import hashlib
import json
from pathlib import Path
from devfit32_inputs_v34 import cohort,OUT
from kaggle_v34 import program,submit,collect
from guard_c3 import guard

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('action',choices=('submit','collect'));p.add_argument('owner');p.add_argument('name')
    p.add_argument('--request',type=Path,action='append',default=[])
    p.add_argument('--resume',action='append',default=[]);p.add_argument('--seconds',type=int,default=2100)
    p.add_argument('--paired-controls',action='store_true',help='Collect same-w vocal contrasts for delivered controls')
    args=p.parse_args()
    if args.action=='collect':
        files={'vocal_summary.csv','result.json','distances.jsonl'}
        if args.paired_controls:files.add('vocal_paired.csv')
        collect(args.owner,args.name,files,'vocal_panel',OUT/'devfit32_v34'/args.name)
    else:
        lock,membership=cohort()
        pin=json.loads(Path('src/lanes/c3/eval/separator_pins.json').read_text())
        bundle=json.loads(Path('src/lanes/c3/eval/separator_sources.json').read_text())
        kernels=set(pin['kernel_sources']);datasets=set(pin['dataset_sources'])
        rows={k:dict(row_id=k,source_id=v['source_id'],arms={}) for k,v in membership.items() if v['vocal_label']=='vocal'}
        for sn in ['latent-fit4-r1','latent-fit-p001-r2']:
            folder=OUT/'jobs'/('c3-v33-'+sn)
            kernels.add(json.loads((folder/'manifest.json').read_text())['kernel_ref'])
            for path in folder.glob('collected/c3-v33-latents/items/*/record.json'):
                r=json.loads(path.read_text());k=r['row_id']
                if k not in rows:continue
                files={f['name']:f['sha256'] for f in r['files']}
                for a,filename in [('C','C.flac'),('S','S.wav'),('X','X.flac'),('Cv_FLOAT','Cv_FLOAT.wav')]:
                    rows[k]['arms'][a]=dict(path=f'c3-v33-latents/items/{k}/{filename}',sha256=files[filename])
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
                    add_pin(rows[k]['arms'],a,item['arms'][a])
                    if a in item.get('paired_correct_x',{}):
                        add_pin(rows[k]['arms'],correct['per_strength'][a],item['paired_correct_x'][a])
        resume_rows = []
        for ref in args.resume:
            owner,slug=ref.split('/')
            guard(owner,ref)
            assert slug.startswith('sc203-c3-v34-vocal')
            previous = OUT/'devfit32_v34'/ref.split('/')[1]
            body = json.loads((previous/'result.json').read_text())
            assert body['status'] in ('PARTIAL', 'COMPLETE')
            saved = [json.loads(line) for line in (previous/'distances.jsonl').read_text().splitlines()]
            assert len(saved) == body['complete']
            resume_rows.extend(saved)
        cal=json.loads(Path('outputs/v29/provenance/train_selection_residual_v29b.json').read_text())['calibration']
        sources=['src/lanes/c3/eval/extractors.py','src/lanes/c3/eval/c1_runtime.py']
        files={f:Path(f).read_text() for f in sources}
        files['localisation_metric_helpers.py']=Path('scripts/v29/localisation_metric_helpers.py').read_text()
        recipe=hashlib.sha256(json.dumps([pin,bundle['payload_sha256'],cal,files],sort_keys=True).encode()).hexdigest()
        spec=dict(pin=pin,bundle=bundle,files=files,calibration=cal,recipe=recipe,
                  rows=list(rows.values()),resume_rows=resume_rows,worker_seconds=args.seconds-min(360,max(60,args.seconds//8)))
        submit(args.owner,args.name,program(Path('src/lanes/c3/vocal_panel_v34.py'),spec,'vocal_panel'),
               sorted(kernels),sorted(datasets),gpu=True,timeout=args.seconds)
