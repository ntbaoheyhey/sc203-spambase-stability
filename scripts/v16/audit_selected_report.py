"""Check the selected report export and missing-freeze refusal on fixtures."""
from common import *
from b1_selected_contract import required_keys,BRANCHES
from b1_selected_rules import evaluate_rules
from b1_selected_report import export_report
import numpy as np
import traceback


def main():
    ctx=launch('selected-report-controls',__file__,parameters=dict(synthetic=True,official_audio=False))
    dest=OUT/'selected-report-controls';dest.mkdir()
    source=OUT/'b1-selected-statistics-controls/synthetic_selected_analysis.json'
    put(dest/'intent.json',dict(utc=now(),fixture=artifact(source),implementations=[artifact('scripts/v16/'+p+'.py') for p in ('b1_selected_report','b1_selected_rules')]))
    result=None
    try:
        manifest=[dict(sample_id=f'{i}_{v}',source_id=str(i),scope='synthetic',group='Single' if v==0 else 'Double',attributes=['bright'] if v==0 else ['bright','comp']) for i in range(6) for v in range(2)]
        scores=[]
        for sid,b,m in sorted(required_keys(manifest)):
            source_id=int(sid.split('_')[0])
            value=(.5+(.02+.001*source_id if b=='B1-selected' else 0) if m=='ssim' else 7.5 if m=='pq' else 1. if m in ('kl_x1000','mr_stft','lsd') else 1. if b=='input' else .11 if b=='B1-selected' else .1)
            scores.append(dict(sample_id=sid,branch=b,metric=m,value=value))
        report=read(source);decisions=evaluate_rules(report,scope='synthetic')
        exports=export_report(dest/'report',report,decisions,dict(scope='synthetic',manifest=manifest,scores=scores))
        assert not Path('FROZEN_SELECTION_v16.json').exists()
        import sys
        refusal=subprocess.run([sys.executable,'scripts/v16/b1_selected_analysis.py'],capture_output=True,text=True)
        (dest/'missing-freeze-refusal.log').write_text(redact(refusal.stdout+refusal.stderr))
        assert refusal.returncode!=0 and not (OUT/'b1-selected-analysis').exists()
        result=dict(utc=now(),status='PASS_PENDING_VISUAL_QA',exports=exports,
            selected_score_calls=0,no_official_analysis_created=True,synthetic=True)
    except BaseException as exc:
        result=dict(utc=now(),status='FAIL',error=redact(str(exc)),traceback=redact(traceback.format_exc()))
        raise
    finally:
        put(dest/'result.json',result);record(ctx,'v16_selected_report_controls',
            [dest/'intent.json',dest/'result.json'],status=result['status'])
    print(json.dumps({k:v for k,v in result.items() if k!='exports'}))


if __name__=='__main__':main()
