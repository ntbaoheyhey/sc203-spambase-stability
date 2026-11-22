"""C1-174 primary endpoints and outcome-free collection for the private X cache."""
import csv
import json
import math

METRICS = {'pq':'pq', 'mel_ssim':'fidelity', 'mmsnr':'fidelity'}


def fidelity(namespace, candidate, reference, multi_mel_snr):
    import numpy as np
    # The frozen scalar routine passes these two log-mel arrays to compute_ssim.
    a=namespace['logmel'](candidate.astype(np.float64))
    b=namespace['logmel'](reference.astype(np.float64))
    ssim=namespace['MEL']['compute_ssim'](a,b)
    return dict(mel_ssim=float(ssim), mmsnr=multi_mel_snr(reference.T,candidate.T,44100)['value'])


def identity(item, population):
    return dict(role=population['role'], source_id=item['source_id'], arm='X', scoring_support=[0,1320960],
                x=item['x'],c=item['c'],scorer_sha256=population['scorer_sha256'])


def coverage(spec, records, errors, out, final):
    counts={k:0 for k in METRICS}
    complete=set()
    sources=set()
    table=[]
    for key,item in spec['rows'].items():
        row=dict(role=spec['population']['role'],row_id=key,source_id=item['source_id'],arm='X',
                 support_start=0,support_stop_exclusive=1320960,scorer_sha256=spec['population']['scorer_sha256'])
        for role in ('x','c'):
            for field in ('ref','version','path','sha256'):
                row[role+'_'+field]=item[role][field]
        reasons=[]
        for metric,component in METRICS.items():
            slot=(key,'X',component)
            measurement=records.get(slot)
            if measurement is None:
                reason=errors.get(slot)
                status='ERROR' if reason else 'PENDING'
                reasons.append(metric+' '+(reason.split(' ',1)[0] if reason else 'PENDING'))
            else:
                value=measurement['values'].get(metric)
                if value is not None and math.isfinite(value):
                    status='READY'; counts[metric]+=1
                else:
                    status='UNDEFINED'; reasons.append(metric+' UNDEFINED')
            row[metric+'_status']=status
        row['reason']=' | '.join(reasons)
        if not reasons:
            complete.add(key);sources.add(item['source_id'])
        table.append(row)
    if final:
        temp=out/'coverage.tmp'
        with temp.open('w',newline='') as stream:
            writer=csv.DictWriter(stream,fieldnames=list(table[0]));writer.writeheader();writer.writerows(table)
        temp.replace(out/'coverage.csv')
    public=dict(release='C1-174', design=spec['design'], population=spec['population'], recipe=spec['recipe'],
                scoring_support=[0,1320960], metrics=list(METRICS), n_requested=len(table),
                n_sources=len(spec['catalog']), n_paired_rows=len(complete), n_sources_with_paired_rows=len(sources),
                n_valid_by_metric=counts, status='COMPLETE' if len(complete)==len(table) else 'PARTIAL',
                score_path='val_native_scores/records.jsonl', version=1, numeric_values_released=False)
    temp=out/'status.tmp';temp.write_text(json.dumps(public,indent=2,allow_nan=False)+'\n');temp.replace(out/'status.json')
