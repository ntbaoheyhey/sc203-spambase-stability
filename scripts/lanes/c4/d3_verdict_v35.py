"""Apply the prespecified decision to C3's complete D3 source-bootstrap summaries."""
import argparse
import csv
from decimal import Decimal, InvalidOperation
import json
from pathlib import Path

from guards import ROOT, check_local

PANEL = Path('outputs/lanes/c4/inputs/v35/d3_vocal_panel.json')


def number(row, field):
    try:
        value = Decimal(row[field])
    except (InvalidOperation, KeyError, TypeError) as error:
        raise ValueError('Missing D3 statistic: '+field) from error
    if not value.is_finite():
        raise ValueError('Nonfinite D3 statistic: '+field)
    return value


def decide(panel, summary, by_source):
    arms=panel['arms']
    n=panel['n_sources']
    if n!=15 or panel['n_pairs']!=105:
        raise ValueError('Expected the locked 15-source D3-v35 panel')
    if len(summary)!=len(arms) or {r['arm'] for r in summary}!=set(arms):
        raise ValueError('Both prespecified arms must be reported once')
    expected={(arm,s) for arm in arms for s in panel['source_ids']}
    observed={(row['arm'],row['source_id']) for row in by_source}
    if len(by_source)!=len(expected) or observed!=expected:
        raise ValueError('Source groups differ from the locked panel')
    for row in by_source:
        if row['reference']!='S' or int(row['n_vocal_pairs'])!=7:
            raise ValueError('Each source must have seven paired variants versus S')
        number(row,'mix_pq_delta')
        number(row,'vocal_mmsnr_delta')
    values={r['arm']:r for r in summary}
    result={}
    for arm in arms:
        row=values[arm]
        if (row['reference']!='S' or int(row['n_sources'])!=n or int(row['target_sources'])!=n
                or int(row['n_pairs'])!=panel['n_pairs'] or int(row['draws'])!=panel['bootstrap']['draws']
                or int(row['seed'])!=panel['bootstrap']['seed']):
            raise ValueError('Incomplete panel or different pairing/bootstrap')
        scores={f:number(row,f) for f in ('mix_pq_delta','pq_lo','pq_hi',
                                           'vocal_mmsnr_delta','vocal_lo','vocal_hi')}
        if scores['pq_lo']>scores['pq_hi'] or scores['vocal_lo']>scores['vocal_hi']:
            raise ValueError('Invalid interval bounds')
        vocal=scores['vocal_lo']>Decimal(str(panel['rule']['vocal_ci95_lower_strictly_above']))
        pq=scores['mix_pq_delta']>=Decimal(str(panel['rule']['mix_mean_delta_pq_at_least']))
        result[arm]=('GO' if vocal and pq else 'KILL',scores)
    overall='GO' if any(value[0]=='GO' for value in result.values()) else 'KILL'
    return overall,result


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('summary',type=Path,help='d3_joint.csv from C3')
    parser.add_argument('by_source',type=Path,help='d3_joint_sources.csv from the same C3 result')
    args=parser.parse_args()
    check_local(ROOT)
    with args.summary.open(newline='') as f, args.by_source.open(newline='') as g:
        verdict,results=decide(json.loads(PANEL.read_text()),list(csv.DictReader(f)),list(csv.DictReader(g)))
    print(verdict)
    for arm,(value,scores) in results.items():
        print(arm,value,'vocal',scores['vocal_mmsnr_delta'],scores['vocal_lo'],scores['vocal_hi'],
              'PQ',scores['mix_pq_delta'],scores['pq_lo'],scores['pq_hi'])
