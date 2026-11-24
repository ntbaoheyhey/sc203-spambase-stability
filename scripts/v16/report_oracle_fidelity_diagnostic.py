"""Verify and plot the completed validation diagnostic without rescoring audio."""
from common import *
import csv
import math
import shutil
import traceback


def main():
    ctx=launch('oracle-fidelity-report-v3',__file__,device='cpu-document-audit',
        parameters=dict(new_audio_reads=0,new_model_calls=0,new_gpu_hours=0,
            scope='post-result official-val diagnostic',sample_membership_changed=False))
    dest=OUT/'oracle-fidelity-report-v3';dest.mkdir()
    prior=OUT/'oracle-fidelity-diagnostic'
    result=None
    pins=[artifact(prior/name) for name in ('intent.json','summary.json','result.json','synthetic-controls.json')]
    put(dest/'intent.json',dict(utc=now(),inputs=pins,parameters=ctx['parameters']))
    try:
        finished=read(prior/'result.json');summary=read(prior/'summary.json')
        assert finished['status']=='COMPLETE_DIAGNOSTIC' and finished['samples']==21
        assert finished['summary']==artifact(prior/'summary.json')
        assert all(artifact(p['path'])==p for p in read(prior/'intent.json')['sources'])
        samples=summary['samples'];assert len(samples)==21
        assert len({s['source_id'] for s in samples})==21
        assert not summary['audio_corrected'] and summary['no_gain_fit']
        checks=[]
        def check(name,ok):
            checks.append(dict(name=name,passed=bool(ok)))
            if not ok:raise AssertionError(name)
        for row in samples:
            check('durable_sample_'+row['sample_id'],row==read(prior/'samples'/(row['sample_id']+'.json')))
            original=read(row['original_score']['path'])
            check('original_score_hash_'+row['sample_id'],artifact(row['original_score']['path'])==row['original_score'])
            check('unchanged_mr_stft_'+row['sample_id'],abs(row['recovered_mr_stft']-original['scores']['mr_stft'])<1e-10)
        for group,values in summary['groups'].items():
            rows=(samples if group=='All' else
                [r for r in samples if r['missing_normalization']==(group=='normalization_True')]
                if group.startswith('normalization_') else [r for r in samples if r['label']==group])
            check('group_count_'+group,len(rows)==values['sources'])
            check('group_means_'+group,all(abs(math.fsum(r[k] for r in rows)/len(rows)-v)<1e-12
                for k,v in values['means'].items()))
        controls=read(prior/'synthetic-controls.json')
        check('synthetic_gain_controls',len(controls)==4 and all(r['pass_invariance'] for r in controls))
        fields=['sample_id','source_id','label','missing_normalization','original_ssim',
            'snr_db','rms_level_difference_db','rmse','recovered_mr_stft','log_error_share_in_low_bins']
        with (dest/'plotted_samples.csv').open('x',newline='') as f:
            writer=csv.DictWriter(f,fieldnames=fields,extrasaction='ignore');writer.writeheader();writer.writerows(samples)
        import matplotlib
        matplotlib.use('Agg')
        from matplotlib import pyplot as plt
        fig,axes=plt.subplots(1,2,figsize=(12,6.5))
        fig.subplots_adjust(left=.08,right=.98,bottom=.32,top=.76,wspace=.3)
        fig.suptitle('Near-one mel-SSIM does not establish waveform or level recovery',fontsize=15,y=.96)
        fig.text(.08,.865,'Post-result diagnostic: generated gain controls and all 21 predeclared official-validation EQ sources.',fontsize=10)
        ax=axes[0]
        ax.plot([r['level_difference_db'] for r in controls],[r['ssim'] for r in controls],
            marker='o',color='#135F73',linewidth=1.5)
        ax.set(xlabel='Applied level difference (dB)',ylabel='mel-SSIM',ylim=(.99,1.001),
            xticks=[-12,-6,0,6],title='A. Gain changes on one generated signal')
        ax.text(.04,.13,'Gains 0.25 / 0.5 / 1 / 2\nAll SSIM values within 1e-7 of one',transform=ax.transAxes,fontsize=10)
        ax=axes[1]
        for flag,color,marker,label in [(False,'#135F73','o','No missing-normalization flag (n=9)'),
                (True,'#A34F13','^','Missing normalization flagged (n=12)')]:
            rows=[r for r in samples if r['missing_normalization']==flag]
            ax.scatter([r['snr_db'] for r in rows],[r['original_ssim'] for r in rows],
                color=color,marker=marker,s=48,alpha=.85,label=label)
        ax.set(xlabel='Direct waveform SNR (dB; no gain or lag fitting)',ylabel='mel-SSIM',
            xlim=(-2,85),ylim=(.99,1.001),title='B. True-parameter EQ oracle, one point/source')
        ax.legend(loc='lower right',fontsize=8,frameon=False)
        for ax in axes:
            ax.grid(alpha=.2);ax.ticklabel_format(axis='y',style='plain',useOffset=False)
        fig.text(.08,.08,'Both mel-SSIM axes are zoomed (0.990 to 1.001). Original floating-point values are retained.\n'
            'Upstream mel scaling removes absolute level; mono evaluation also does not verify stereo detail.\n'
            'Known-parameter exploratory diagnostic only: no B1 result, blind-method claim, audio correction or new selection.',fontsize=9)
        fig.savefig(dest/'oracle_fidelity.png',dpi=160)
        fig.savefig(dest/'oracle_fidelity.svg')
        plt.close(fig)
        target=DOCS/'figures';target.mkdir(exist_ok=True)
        for suffix in ('png','svg'):
            path=target/('oracle_fidelity_v3.'+suffix)
            assert not path.exists();shutil.copy2(dest/('oracle_fidelity.'+suffix),path)
        check('inputs_unchanged',all(artifact(p['path'])==p for p in pins))
        result=dict(status='COMPLETE_PENDING_VISUAL_QA',checks=checks,passed=len(checks),
            samples=21,synthetic_controls=4,new_metric_calls=0,new_gpu_hours=0,
            artifacts=[artifact(dest/name) for name in ('plotted_samples.csv','oracle_fidelity.png','oracle_fidelity.svg')])
    except BaseException as exc:
        result=dict(status='FAIL',error=redact(str(exc)),traceback=redact(traceback.format_exc()),new_gpu_hours=0)
        raise
    finally:
        put(dest/'result.json',dict(utc=now(),**result))
        record(ctx,'v16_oracle_fidelity_report_v3',[dest/'intent.json',dest/'result.json'],
            status=result['status'],split='official_val',seed=20261109)
    print(json.dumps({k:v for k,v in result.items() if k!='checks'}))


if __name__=='__main__':main()
