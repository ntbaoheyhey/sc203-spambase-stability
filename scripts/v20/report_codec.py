"""Describe complete CPU codec scores without any model-selection decision."""
import argparse
import hashlib
import json
from pathlib import Path
import numpy as np

METRICS=('ssim','pq','kl_x1000','lsd','mr_stft')
BRANCHES=('clean','input','vae','sonicmaster','Cv')


def summarize(paths, expected_samples, expected_sources):
    records=[];evidence=[];seen=set();cohorts=set()
    for path in paths:
        path=Path(path);raw=path.read_bytes();data=json.loads(raw)
        assert data['status']=='COMPLETE_DESCRIPTIVE' and data['selection'] is False
        assert data['samples']==len(data['rows'])
        cohorts.add(data['cohort'])
        for row in data['rows']:
            assert row['sample_id'] not in seen
            seen.add(row['sample_id']);records.append(row)
        evidence.append(dict(path=str(path),sha256=hashlib.sha256(raw).hexdigest()))
    assert len(cohorts)==1 and len(records)==expected_samples
    sources={r['source_id'] for r in records}
    assert len(sources)==expected_sources
    assert all(sum(r['source_id']==s for r in records)==7 for s in sources)
    means={b:{m:float(np.mean([r['scores'][b][m] for r in records])) for m in METRICS} for b in BRANCHES}
    alignment={pair:{m:float(np.mean([r['alignment'][pair][m] for r in records]))
        for m in ('original_ssim','aligned_ssim','lag_samples','frames')} for pair in ('vae_input','Cv_clean')}
    for v in alignment.values():v['gain']=v['aligned_ssim']-v['original_ssim']
    pq_gap=means['clean']['pq']-means['Cv']['pq']
    return dict(cohort=next(iter(cohorts)),samples=len(records),sources=len(sources),means=means,
        alignment=alignment,pq_clean_minus_roundtrip=pq_gap,
        registered_reconstruction_loss_flag=means['Cv']['ssim']<=.70 or pq_gap>=.15,
        registered_codec_not_main_bottleneck_flag=means['Cv']['ssim']>=.90,
        universal_decoder_ceiling_proven=False,selection=False,evidence=evidence)


def report(result):
    lines=['# Descriptive clean codec reconstruction — v20c','',
        'All values use the pinned Kaggle CPU evaluator and common 1,320,960-frame support. '
        'Existing X/V/S scores are reused by request hash. The official-test table is descriptive only; '
        'the separate train ablation governs the prospective M1 decision tree.','']
    for cohort,value in result['cohorts'].items():
        lines += [f"## {cohort}: {value['sources']} sources, {value['samples']} variants",'',
            '| Branch | Mel-SSIM | PQ | KL×1000 | LSD | MR-STFT |',
            '| --- | --- | --- | --- | --- | --- |']
        for branch in BRANCHES:
            lines.append('| '+branch+' | '+' | '.join(f"{value['means'][branch][m]:.9f}" for m in METRICS)+' |')
        lines += ['', '| Alignment pair | Original Mel-SSIM | Aligned | Gain | Mean retained frames |',
            '| --- | --- | --- | --- | --- |']
        for pair,a in value['alignment'].items():
            lines.append(f"| {pair} | {a['original_ssim']:.9f} | {a['aligned_ssim']:.9f} | {a['gain']:.9f} | {a['frames']:.1f} |")
        lines += ['',f"Registered reconstruction-loss flag (Cv SSIM ≤0.70 or clean−Cv PQ ≥0.15): "
            f"**{value['registered_reconstruction_loss_flag']}**. "
            f"Registered codec-not-main-bottleneck flag (Cv SSIM ≥0.90): "
            f"**{value['registered_codec_not_main_bottleneck_flag']}**. "
            f"Clean−Cv PQ: {value['pq_clean_minus_roundtrip']:.9f}.",'']
    lines += ['These fixed descriptive flags characterize the measured clean roundtrip. '
        'A poor D(E(C)) alone does not prove a bound on every possible D(z). '
        'No choice, tuning or routing is made from the official-test table. '
        'Original timing remains official; alignment uses one shared L/R integer lag within ±2,048 samples. '
        'R0–R7 interventions, latent distances and codec comparisons are reported in CAUSAL_ABLATION.md.','',
        'Evidence: '+', '.join('`'+e['path']+'` (SHA256 `'+e['sha256']+'`)' for c in result['cohorts'].values() for e in c['evidence'])+'.','']
    return '\n'.join(lines)


def main():
    p=argparse.ArgumentParser();p.add_argument('--run1400',nargs='+',required=True)
    p.add_argument('--dev',nargs='+',required=True);p.add_argument('--result',required=True)
    p.add_argument('--report',default='docs/v20/CODEC_CEILING.md');a=p.parse_args()
    result=dict(status='COMPLETE_DESCRIPTIVE',cohorts=dict(
        run1400=summarize(a.run1400,1400,200),dev=summarize(a.dev,336,48)),metric_calls=0,selection=False)
    assert result['cohorts']['run1400']['cohort']=='run1400' and result['cohorts']['dev']['cohort']=='dev'
    path=Path(a.result);path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('x') as f:json.dump(result,f,indent=2,allow_nan=False)
    with Path(a.report).open('x') as f:f.write(report(result))


if __name__=='__main__':main()
