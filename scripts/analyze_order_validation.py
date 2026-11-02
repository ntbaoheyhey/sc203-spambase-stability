"""Summarize every predeclared order contrast; no test or parameter selection."""
import argparse,csv,json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt


def write_csv(path,rows):
    f=path.open('w',newline='');w=csv.DictWriter(f,list(rows[0]));w.writeheader();w.writerows(rows);f.close()


def main():
    p=argparse.ArgumentParser();p.add_argument('--run',type=Path,default=Path('results/v2/order-validation-20261102'))
    p.add_argument('--out',type=Path);a=p.parse_args();out=a.out or a.run/'analysis';run=json.loads((a.run/'run.json').read_text())
    if not run['completed']:raise ValueError('Do not publish incomplete validation means')
    rows=list(csv.DictReader((a.run/'scores.csv').open()));lookup={(r['clip_id'],r['method']):r for r in rows}
    clips=list(dict.fromkeys(r['clip_id'] for r in rows))
    if len(rows)!=84 or len(clips)!=12 or len(lookup)!=84:raise ValueError('Incomplete 12 by 7 factorial cells')
    out.mkdir(parents=True,exist_ok=True);deltas=[];summaries=[]
    for method,base in [('denoise_after','pre'),('dereverb_before','post'),('reverse_full','full'),('denoise_after','base'),('dereverb_before','base'),('reverse_full','base')]:
        for clip in clips:
            left=lookup[clip,method];right=lookup[clip,base]
            deltas.append({'clip_id':clip,'condition':left['condition'],'proxy_group':left['group_id'],'contrast':method+'-'+base,
                'delta_si_sdr_db':float(left['si_sdr_db'])-float(right['si_sdr_db']),
                'delta_snr_db':float(left['snr_db'])-float(right['snr_db']),
                'delta_lsd_db':float(left['lsd_db'])-float(right['lsd_db'])})
        for condition in ['ALL','DT0','DT4','DT6']:
            rr=[r for r in deltas if r['contrast']==method+'-'+base and (condition=='ALL' or r['condition']==condition)];v=[r['delta_si_sdr_db'] for r in rr]
            summaries.append({'condition':condition,'contrast':method+'-'+base,'n_clips':len(v),'proxy_groups':len({r['proxy_group'] for r in rr}),
                'mean_delta_db':float(np.mean(v)),'median_delta_db':float(np.median(v)),'minimum_delta_db':min(v),'maximum_delta_db':max(v),
                'improved_clips':sum(x>0 for x in v),'failed_below_minus3':sum(x < -3 for x in v),'inference':'exploratory_only_song_ids_unverified'})
    write_csv(out/'paired_deltas.csv',deltas);write_csv(out/'summary.csv',summaries)
    fig,axes=plt.subplots(3,1,figsize=(8,7.4),layout='constrained')
    for ax,contrast in zip(axes,['denoise_after-pre','dereverb_before-post','reverse_full-full']):
        rr=[r for r in deltas if r['contrast']==contrast];v=[r['delta_si_sdr_db'] for r in rr]
        ax.barh([r['clip_id'] for r in rr],v,color=['#a34b37' if x<0 else '#28706a' for x in v]);ax.axvline(0,color='black',linewidth=.8)
        ax.set_title(contrast.replace('-',' minus '),fontsize=10);ax.set_xlabel('Paired SI-SDR change (dB)');ax.set_ylabel('Validation clip ID (not song ID)')
    fig.savefig(out/'order_changes.png',dpi=160,metadata={'Software':'SC203 MSR'});plt.close(fig)
    print(json.dumps([r for r in summaries if r['condition']=='ALL'],indent=2))


if __name__=='__main__':main()
