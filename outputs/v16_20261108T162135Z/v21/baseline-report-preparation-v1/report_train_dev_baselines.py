"""Render only committed complete-support baseline statistics, never score audio."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def interval(value):
    if value.get('mean') is None:
        return 'NA ('+value['status']+')'
    text = format(value['mean'],'.6f')
    if value.get('ci_low') is not None:
        text += ' ['+format(value['ci_low'],'.6f')+', '+format(value['ci_high'],'.6f')+']'
    return text


def contrast(value):
    if 'delta_method_minus_comparator' not in value:
        return 'NA ('+value['status']+')'
    return interval(value['delta_method_minus_comparator'])


def table(header, rows):
    return '\n'.join(['| '+' | '.join(header)+' |','| '+' | '.join(['---']*len(header))+' |']+
        ['| '+' | '.join(map(str,row))+' |' for row in rows])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('result',type=Path)
    parser.add_argument('output',type=Path)
    args = parser.parse_args()
    assert not args.result.is_absolute() and not args.output.exists()
    raw = args.result.read_bytes()
    assert subprocess.check_output(['git','show','HEAD:'+str(args.result)]) == raw
    value = json.loads(raw)
    assert value['status'] == 'COMPLETE_DESCRIPTIVE_TRAIN_DEV_BASELINES'
    assert value['sources'] == 64 and value['samples'] == 448 and value['official_split'] == 'train'
    assert value['scientific_gate_opened'] is False and value['selection'] is False
    assert value['metric_calls'] == 0
    manifest = Path('outputs/v16_20261108T162135Z/v21/fgd-data-v2/fgd-dev.json')
    assert sha(manifest) == value['manifest_sha256']
    for pin in value['evidence']:
        folder = Path(pin['folder'])
        for relative,key in [('collected/fgd-baseline-scored/result.json','result_sha256'),
            ('metadata-collection.json','metadata_collection_sha256'),
            ('collected/fgd-baseline-scored/run-lock.json','run_lock_sha256'),
            ('collected/fgd-baseline-scored/metric-audit.json','metric_audit_sha256')]:
            assert sha(folder/relative) == pin[key]
    branches = ('input','vae','sonicmaster','M1','B1-0')
    metrics = ('ssim','pq','kl_x1000','visqol','mr_stft','lsd','aligned_ssim')
    args.output.mkdir(parents=True)
    paragraphs = ['# Fixed M1/B1-0: descriptive train-dev results',
        'All 64 official-train sources / 448 variants are complete. These results do not select a method, open an FGD gate, or constitute an official-test result.',
        'Result: `'+str(args.result)+'`, SHA256 `'+sha(args.result)+'`. Runtime binding: `'+value['metric_binding']+'`.',
        str(value['resamples'])+' paired source resamples, seed '+str(value['seed'])+'. '+value['aggregation']+'. '+value['uncertainty']+'.',
        '## Overall metrics',
        table(['Branch',*metrics],[[b,*[interval(value['table'][m][b]) for m in metrics]] for b in branches]),
        '## Paired deltas versus SonicMaster',
        table(['Method',*metrics],[[b,*[contrast(value['contrasts'][m][b]) for m in metrics]] for b in ('M1','B1-0')]),
        'Positive Mel-SSIM, PQ and ViSQOL differences favor the method; negative KL, MR-STFT and LSD differences favor the method. No confirmatory significance label or winner is assigned.',
        '![Baseline deltas](baseline-deltas.svg)',
        '## Codec references',
        table(['Reference',*metrics],[[b,*[interval(value['clean_codec'][b][m]) for m in metrics]] for b in ('clean','Cv')]),
        '## FAD from sealed CLAP vectors',
        value['fad_scope']+'. The code hash and all source receipts are retained in the result.',
        table(['Branch','FAD point'],[[b,format(f,'.6f')] for b,f in value['fad_clap_point'].items()]),
        '## All degradation types',
        'Effects below average matching variants within source, then weight sources equally. Overlapping type labels are retained. Attribute-error differences use the unchanged metric recipe.',
        table(['Type','Sources','Variants','M1 attribute Δ','B1-0 attribute Δ','M1 Mel-SSIM Δ','B1-0 Mel-SSIM Δ'],
            [[a,v['sources'],v['samples'],contrast(v['error_vs_sonicmaster']['M1']),contrast(v['error_vs_sonicmaster']['B1-0']),
                contrast(v['scalar_vs_sonicmaster']['ssim']['M1']),contrast(v['scalar_vs_sonicmaster']['ssim']['B1-0'])]
                for a,v in value['all_19_types'].items()]),
        '## Compression RMS and secondary dynamics',
        table(['Branch','Compression RMS','Dynamics dB spread','Absolute dynamics error vs C'],
            [[b,interval(value['all_19_types']['comp']['rms'][b]),interval(value['table']['secondary_dynamics_db_std'][b]),
                interval(value['table']['dynamics_abs_error'][b])] for b in branches]),
        'Missing secondary values are reported as unresolved. Raw RMS is descriptive and has no universal favorable direction. The dynamics measure is secondary and cannot replace the registered attribute error.',
        '## Scope',
        'M1 remains fixed at 40 steps and loudness/envelope weights 0.1/0.1. Its fit receives X/V/S only; C is used for evaluation. B1-0 is unchanged. These results are separate from the registered Phase R branch and the conditional F0/F1 experiments.']
    (args.output/'REPORT.md').write_text('\n\n'.join(paragraphs)+'\n')
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig,axes = plt.subplots(1,2,figsize=(8,3.2),layout='constrained')
    for ax,metric,label in zip(axes,('ssim','visqol'),('Mel-SSIM delta vs S','ViSQOL delta vs S')):
        ax.axvline(0,color='#777777',linewidth=1)
        for i,branch in enumerate(('M1','B1-0')):
            delta = value['contrasts'][metric][branch]['delta_method_minus_comparator']
            assert delta['sources'] == 64 and delta['ci_low'] is not None
            ax.plot([delta['ci_low'],delta['ci_high']],[i,i],color='#245b85',linewidth=2)
            ax.plot(delta['mean'],i,'o',color='#245b85')
        ax.set_yticks([0,1],['M1','B1-0'])
        ax.set_xlabel(label); ax.set_ylim(-.5,1.5)
        ax.spines[['top','right']].set_visible(False)
        ax.grid(axis='x',alpha=.2)
    fig.suptitle('64 train sources; descriptive paired source-bootstrap 95% intervals',fontsize=10)
    fig.savefig(args.output/'baseline-deltas.svg',metadata={'Date':None})
    fig.savefig(args.output/'baseline-deltas.png',dpi=180)
    plt.close(fig)
    receipt = dict(status='RENDERED_FROM_COMMITTED_COMPLETE_BASELINE_RESULT',
        result=dict(path=str(args.result),sha256=sha(args.result)),
        files={p.name:sha(p) for p in args.output.iterdir()},metric_calls=0,analysis_repeated=False,selection=False)
    (args.output/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
    print(json.dumps(dict(output=str(args.output),status=receipt['status'])))


if __name__ == '__main__':
    main()
