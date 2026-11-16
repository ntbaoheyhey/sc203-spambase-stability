"""Kaggle-only diagnosis and timing of the unchanged pinned FAD evaluator."""
import csv
import hashlib
import json
from pathlib import Path
import time
from types import SimpleNamespace


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main(spec):
    assert Path('/kaggle/input').exists()
    import numpy as np
    from threadpoolctl import threadpool_limits
    from method_v25i_stats import fad, reference_fad
    from w3_aggregate_stats import validate_tables
    from runlog import append_run, FIELDS
    start=time.monotonic();out=Path('w3-fad-probe');out.mkdir()
    for name,digest in spec['source_hashes'].items():assert sha(name)==digest
    tables={name:[] for name in ['per_item.jsonl','per_5s.jsonl','local_1s.jsonl']}
    for pin in spec['pins']:
        hits=[p for p in Path('/kaggle/input').rglob(pin['filenames']['result.json']) if sha(p)==pin['result.json']]
        assert len(hits)==1
        result=json.loads(hits[0].read_text());root=hits[0].parent
        assert result['status']=='COMPLETE_W3_PART' and result['metric_binding']==spec['binding']
        assert result['sample_sha256']==spec['sample_sha256'] and result['repeats_identical']
        for name in tables:
            path=root/pin['filenames'][name];assert sha(path)==pin[name]
            tables[name].extend(json.loads(line) for line in path.read_text().splitlines())
    originals,checks=validate_tables(tables['per_item.jsonl'],tables['per_5s.jsonl'],tables['local_1s.jsonl'],spec['sample'],spec['repeats'])
    groups={'overall':[r['sample_id'] for r in spec['sample']]}
    for column in ['vocal_class','input_group']:
        for value in sorted({r[column] for r in spec['sample']}):
            groups[column+'='+value]=[r['sample_id'] for r in spec['sample'] if r[column]==value]
    records=[];forecast=0.;cfg=SimpleNamespace(mode='W3_PINNED_FAD_PROBE',persistent=False,two_gpu=False,
        vae_fp16=False,amp=False,skip_redundant=True,steps=0,solver='none',guidance=1.,seed=20261116,
        vae_mode='none',prompt_mode='none',input_gain='none',clamp=False,stitch='none')
    with threadpool_limits(limits=2):
        # A known-answer calculation verifies the packaged reference imports.
        assert reference_fad(np.zeros((3,5)),np.ones((3,5)))==5.0
        for group,ids in groups.items():
            clean=np.asarray([originals[s]['C']['values']['clap'] for s in ids],dtype=np.float64)
            indices=np.random.default_rng(20261117).integers(len(ids),size=(2000,len(ids)))[:8]
            for arm in ['X','V','Cv','S']:
                values=np.asarray([originals[s][arm]['values']['clap'] for s in ids],dtype=np.float64)
                tick=time.monotonic();reference=reference_fad(values,clean);point_s=time.monotonic()-tick
                fast=fad(values,clean)
                tick=time.monotonic();draws=[reference_fad(values[ix],clean[ix]) for ix in indices]
                draw_s=time.monotonic()-tick
                assert np.isfinite([reference,fast,*draws]).all() and min([reference,*draws])>=0
                projection=point_s+draw_s/8*2000;forecast+=projection
                row=dict(group=group,arm=arm,n_sources=len(ids),pinned_fad=reference,thin_svd_fad=fast,
                    absolute_difference=abs(reference-fast),legacy_parity_pass=abs(reference-fast)<1e-6,
                    point_s=point_s,eight_draws_s=draw_s,forecast_2000_draws_s=projection)
                records.append(row)
                append_run(out/'RUN_REGISTRY.csv',spec,cfg,dict(id=group+'--'+arm,official_split='test'),
                    point_s+draw_s,dict(operation='W3_pinned_FAD_implementation_probe',n_sources=len(ids),
                    threshold_fitting=False,method_selection=False,draws=8))
            (out/'checkpoint.json').write_text(json.dumps(dict(records=records,forecast_full_fad_s=forecast))+'\n')
            print('W3_PINNED_PROBE',group,len(ids),flush=True)
    with (out/'RUN_REGISTRY.csv').open() as f:rows=list(csv.DictReader(f))
    for row in rows:row['gpu_h']='0';row['metrics_ref']=spec['kernel_ref']+'/w3-fad-probe/result.json'
    with (out/'RUN_REGISTRY.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=FIELDS);writer.writeheader();writer.writerows(rows)
    result=dict(status='COMPLETE_W3_PINNED_FAD_PROBE',n_sources=len(originals),repeat_values_compared=checks,
        records=records,forecast_full_fad_s=forecast,forecast_with_50pct_reserve_s=forecast*1.5,
        fits_platform_12h=forecast*1.5<43200,known_answer_pass=True,labels_produced=0,
        threshold_fitting=False,method_selection=False,official_split='test_description_only',
        pinned_fad_sha256=spec['source_hashes']['pinned_fad.py'],wall_s=time.monotonic()-start,gpu_h=0,
        registry_sha256=sha(out/'RUN_REGISTRY.csv'))
    (out/'result.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
