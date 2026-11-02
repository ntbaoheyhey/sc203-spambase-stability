import argparse
from collections import defaultdict
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from .common import read_jsonl,write_json
from .metrics import paired_bootstrap

def analyze(scores,out):
    rows=read_jsonl(scores);out=Path(out);out.mkdir(parents=True,exist_ok=True)
    groups=defaultdict(list)
    for r in rows:
        if r['active']:groups[(r['stem'],r['condition'],r['method'])].append(r)
    summaries=[]
    for (stem,condition,method),rr in sorted(groups.items()):
        summaries.append(dict(stem=stem,condition=condition,method=method,n=len(rr),guard_triggers=sum(bool(r.get('guard_triggered')) for r in rr),
            **{k:float(np.mean([r[k] for r in rr])) for k in ['si_sdr_db','snr_db','lsd_db','rtf']}))
    method_order=['mixture','uformer','base','pre','post','full','blend']
    summaries.sort(key=lambda r:(r['stem'],r['condition'],method_order.index(r['method'])))
    lookup={(r['clip_id'],r['method']):r for r in rows}
    deltas=[]
    for method,base in [('pre','base'),('post','base'),('full','base'),('full','pre'),('base','uformer'),('blend','base')]:
        for stem,condition in sorted({(r['stem'],r['condition']) for r in rows}):
            pairs=[(r,lookup[(r['clip_id'],base)]) for r in rows if r['method']==method and r['stem']==stem and r['condition']==condition and (r['clip_id'],base) in lookup and r['active'] and lookup[(r['clip_id'],base)]['active']]
            if pairs:
                differences=[a['si_sdr_db']-b['si_sdr_db'] for a,b in pairs]
                d=paired_bootstrap(differences,[a['group_id'] for a,b in pairs])
                deltas.append(dict(stem=stem,condition=condition,contrast=method+' minus '+base,
                    grouping=pairs[0][0]['group_basis'],exploratory=True,**d))
    write_json(out/'summary.json',summaries);write_json(out/'paired_deltas.json',deltas)
    lines=['# Kết quả đo từ lần chạy','',
        'SI-SDR và SNR càng cao càng tốt; LSD càng thấp càng tốt. RTF = giây xử lý / giây audio. ',
        'Đây là các metric chẩn đoán của dự án, không phải MMSNR, ZIMT hoặc FAD của bảng xếp hạng.',
        '', '| Stem | Điều kiện | Phương pháp | n | SI-SDR dB | SNR dB | LSD dB | RTF |',
        '|---|---|---|---:|---:|---:|---:|---:|']
    for r in summaries:
        lines.append(f"| {r['stem']} | {r['condition']} | {r['method']} | {r['n']} | {r['si_sdr_db']:.3f} | {r['snr_db']:.3f} | {r['lsd_db']:.3f} | {r['rtf']:.3f} |")
    lines+=['','## Chênh lệch ghép cặp','',
       'Bootstrap 10.000 lần, seed 203. Đơn vị nhóm được lưu trong paired_deltas.json. ',
       'Metadata test không cung cấp song ID: target hash chỉ gộp các tệp tham chiếu giống hệt, không đảm bảo độc lập giữa bài hát. ',
       'Các khoảng dưới đây là thăm dò ở cấp clip/nhóm hash; không dùng để khẳng định ý nghĩa thống kê ở cấp bài hát.',
       '', '| Stem | Điều kiện | So sánh | Số nhóm | Δ SI-SDR | Khoảng percentile 95% |','|---|---|---|---:|---:|---|']
    for r in deltas:lines.append(f"| {r['stem']} | {r['condition']} | {r['contrast']} | {r['n_groups']} | {r['mean_delta']:.3f} | [{r['ci_low']:.3f}, {r['ci_high']:.3f}] |")
    lines+=['','## Quy tắc bảo vệ khử vang','', '| Điều kiện | Nhánh | Kích hoạt trên số clip hoạt động |','|---|---|---:|']
    for r in summaries:
        if r['method'] in ['post','full']:
            lines.append(f"| {r['condition']} | {r['method']} | {r['guard_triggers']}/{r['n']} |")
    (out/'RESULTS.md').write_text('\n'.join(lines)+'\n')
    for stem in sorted({r['stem'] for r in summaries}):
        subset=[r for r in summaries if r['stem']==stem]
        methods=[m for m in method_order if any(r['method']==m for r in subset)];conds=sorted({r['condition'] for r in subset})
        palette={'mixture':'#9AA0A6','uformer':'#C58E4C','base':'#3B6EA8','pre':'#6A9EA1','post':'#8B78A5','full':'#187C68','blend':'#B75F70'}
        fig,ax=plt.subplots(figsize=(max(10,len(conds)*2.2),4.8),layout='constrained')
        width=.8/len(methods);x=np.arange(len(conds))
        for i,m in enumerate(methods):
            vals=[next((r['si_sdr_db'] for r in subset if r['condition']==c and r['method']==m),np.nan) for c in conds]
            ax.bar(x+(i-(len(methods)-1)/2)*width,vals,width,label=m,color=palette[m])
        ax.set_xticks(x,conds,fontsize=12);ax.set_ylabel('Mean SI-SDR (dB), higher is better',fontsize=12)
        ax.tick_params(axis='y',labelsize=12)
        ax.set_title(f'{stem} — measured pilot results',fontsize=14)
        ax.axhline(0,color='#888888',linewidth=.6)
        ax.legend(ncol=len(methods),fontsize=10,loc='upper center',bbox_to_anchor=(.5,-.12),frameon=False)
        ax.grid(axis='y',alpha=.2)
        fig.savefig(out/f'{stem}_si_sdr.png',dpi=180);plt.close(fig)
    pairs=[(r,lookup[(r['clip_id'],'base')]) for r in rows if r['method']=='full' and (r['clip_id'],'base') in lookup and r['active']]
    if pairs:
        values=np.array([a['si_sdr_db']-b['si_sdr_db'] for a,b in pairs])
        fig,ax=plt.subplots(figsize=(8,max(4,len(pairs)*.3)),layout='constrained')
        ax.barh(np.arange(len(pairs)),values,color=['#14786A' if v>=0 else '#B96329' for v in values])
        ax.set_yticks(np.arange(len(pairs)),[a['clip_id'] for a,b in pairs],fontsize=10)
        ax.axvline(0,color='#222222',linewidth=.8)
        ax.axvline(values.mean(),color='#345F93',linestyle='--',label=f'Mean {values.mean():+.3f} dB')
        ax.set_xlabel('Full minus separation only: SI-SDR (dB)')
        ax.set_title('Per-clip changes; exploratory pilot');ax.legend();ax.grid(axis='x',alpha=.2)
        fig.savefig(out/'paired_changes.png',dpi=180);plt.close(fig)
    print(out/'RESULTS.md')

def main():
    p=argparse.ArgumentParser();p.add_argument('--scores',required=True);p.add_argument('--out',required=True)
    a=p.parse_args();analyze(a.scores,a.out)
if __name__=='__main__':main()
