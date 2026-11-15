"""Aggregate frozen v25i pilots on Kaggle; no new method selection or tuning."""
import csv,hashlib,json,time
from pathlib import Path
from types import SimpleNamespace

def plot_effects(verdicts, out):
    """Display already-computed contrasts; never change the registered gates."""
    try:
        import matplotlib
        matplotlib.use('Agg')
        import matplotlib.pyplot as plt
    except ImportError:
        return dict(status='UNAVAILABLE', reason='matplotlib_not_installed')
    methods=['M02','M03','M05']
    metrics=[('pq','PQ (99.1667% CI)',-.1),('visqol','ViSQOL (99.1667% CI)',-.05),
             ('ssim','Mel-SSIM (95% CI)',-.01),('kl_x1000','KL x1000 (95% CI)',.1),
             ('fad','FAD (95% CI)',.02)]
    fig,axes=plt.subplots(1,5,figsize=(15,3.2),sharey=True)
    for ax,(metric,title,margin) in zip(axes,metrics):
        for index,method in enumerate(methods):
            value=verdicts[method]['contrasts']['sonicmaster'][metric]
            lo,hi=value['ci_family' if metric in ['pq','visqol'] else 'ci95']
            color='#16856b' if verdicts[method]['verdict']=='WIN' else '#7656a7'
            ax.hlines(index,lo,hi,color=color,linewidth=2)
            if metric in ['pq','visqol']:
                ax.hlines(index,*value['ci95'],color=color,linewidth=6,alpha=.25)
            ax.scatter([value['mean']],[index],color=color,s=35,zorder=3)
        ax.axvline(0,color='#333333',linewidth=.8)
        ax.axvline(margin,color='#b34a35',linestyle=':',linewidth=1)
        ax.set_title(title,fontsize=10);ax.set_xlabel('Method minus S')
        ax.grid(axis='x',alpha=.15);ax.set_ylim(-.6,2.6)
        ax.tick_params(axis='x',labelsize=8)
    axes[0].set_yticks(range(3),[m+' '+verdicts[m]['verdict'] for m in methods])
    fig.suptitle('24 TRAIN dev sources; paired source bootstrap; dotted = NI margin\n'
                 'PQ/ViSQOL thin interval: 99.1667%; thick interval: 95% used for NI',fontsize=10)
    fig.tight_layout();fig.savefig(out/'method_effects_vs_S.png',dpi=160);plt.close(fig)
    return dict(status='COMPLETE',file='method_effects_vs_S.png',
                scope='versus S only; verdict also requires all frozen comparators')

def main(spec):
    assert Path('/kaggle/input').exists(),'Kaggle-only analysis'
    from threadpoolctl import threadpool_limits
    from method_v25i_stats import full_gate
    from runlog import append_run,FIELDS
    start=time.monotonic();out=Path('method-aggregate');out.mkdir()
    def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
    for n,h in spec['source_hashes'].items():assert sha(n)==h
    # Mount the exact completed tables rather than placing megabytes of
    # embeddings in the API source field. Statistics and bytes stay identical.
    for name,pin in spec.get('mounted_files',{}).items():
        hits=[p for p in Path('/kaggle/input').rglob(pin['pattern']) if sha(p)==pin['sha256']]
        assert len(hits)==1
        Path(name).write_bytes(hits[0].read_bytes())
        assert sha(name)==pin['sha256']
    expected={r['source_id']:r['id'] for r in spec['dev']};assert len(expected)==24
    combined={};coverage={};bindings=set();splits=set()
    for inp in spec['inputs']:
        path=Path(inp['file']);assert sha(path)==inp['sha256']
        result=json.loads(Path(inp['result_file']).read_text());assert sha(inp['result_file'])==inp['result_sha256']
        assert result['status']=='COMPLETE_METHOD_PILOT' and not result['fresh_test_accessed']
        assert result['per_item_sha256']==inp['sha256'] and result['official_split']=='train'
        bindings.add(result['metric_binding']);splits.add(result['split_sha256'])
        records=[json.loads(s) for s in path.read_text().splitlines()];assert len(records)==result['n_sources']
        assert len({r['source_id'] for r in records})==len(records)
        for r in records:
            source=r['source_id'];assert expected[source]==r['sample_id']
            if source not in combined:combined[source]=r
            else:
                base=combined[source]
                for key in ['clean','clean_sha256','sample_id','baseline_result_pins']:assert base[key]==r[key]
                for name,value in r['scores'].items():
                    if name in base['scores']:assert base['scores'][name]==value and base['audio_hashes'][name]==r['audio_hashes'][name]
                    else:base['scores'][name]=value;base['audio_hashes'][name]=r['audio_hashes'][name]
            coverage.setdefault(result['method'],set()).add(source)
    assert bindings=={spec['binding']} and splits=={spec['split_sha256']}
    assert set(combined)==set(expected)
    assert set(coverage)=={'M02','M03','M05','blend'} and all(ids==set(expected) for ids in coverage.values())
    # Keep the committed dev order so the fixed bootstrap indices map to the
    # same sources as in each method's already-computed necessary gate.
    rows=[combined[r['source_id']] for r in spec['dev']]
    arms={'M02','M03','M05','input','sonicmaster','M1','blend0.1','blend0.25','blend0.5','blend0.75'}
    assert all(set(r['scores'])==arms for r in rows)
    cfg=SimpleNamespace(mode='METHOD_ANALYSIS',persistent=False,two_gpu=False,vae_fp16=False,amp=False,skip_redundant=True,steps=0,solver='none',guidance=1.,seed=20261115,vae_mode='none',prompt_mode='none',input_gain='none',clamp=False,stitch='none')
    verdicts={}
    with threadpool_limits(limits=2):
        for method in ['M02','M03','M05']:
            tick=time.monotonic();verdicts[method]=full_gate(rows,method)
            prior=json.loads(Path(spec['necessary_gates'][method]).read_text())
            current=verdicts[method]['contrasts']['sonicmaster']
            for metric,previous in prior['contrasts'].items():
                for key in ['mean','mean_method','mean_comparator']:
                    assert abs(current[metric][key]-previous[key])<1e-12
                for key in ['ci95','ci_family']:
                    assert all(abs(a-b)<1e-12 for a,b in zip(current[metric][key],previous[key]))
            if prior['verdict']=='KILL':
                assert verdicts[method]['verdict']=='KILL', 'Full gate cannot reverse a necessary failure'
            append_run(out/'RUN_REGISTRY.csv',spec,cfg,dict(id=method+'-full-gate',official_split='train'),time.monotonic()-tick,
                dict(operation='full_method_gate',method=method,n_sources=24,scalar_draws=10000,fad_draws=2000,
                     scalar_seed=20261115,fad_seed=20261116,split_sha256=spec['split_sha256'],metric_binding=spec['binding']))
            (out/(method+'.json')).write_text(json.dumps(verdicts[method],indent=2,allow_nan=False)+'\n')
            print(method,verdicts[method]['verdict'],flush=True)
    plotting=plot_effects(verdicts,out)
    with (out/'RUN_REGISTRY.csv').open() as f:records=list(csv.DictReader(f))
    for r in records:r['gpu_h']='0';r['metrics_ref']=spec['kernel_ref']+'/method-aggregate/'+json.loads(r['other_params_json'])['method']+'.json'
    with (out/'RUN_REGISTRY.csv').open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=FIELDS);w.writeheader();w.writerows(records)
    result=dict(status='COMPLETE_METHOD_AGGREGATE',verdicts={k:v['verdict'] for k,v in verdicts.items()},wall_s=time.monotonic()-start,
        gpu_h=0,split_sha256=spec['split_sha256'],metric_binding=spec['binding'],n_sources=24,official_split='train',fresh_test_accessed=False,
        evidence={p.name:sha(p) for p in out.iterdir() if p.is_file()},plotting=plotting)
    (out/'result.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
