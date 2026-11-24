"""Kaggle-only K5 held-out decision plus shared descriptive position summaries."""
import json
from pathlib import Path
import subprocess
import sys
from pilot_aggregate import sha,main as aggregate
from schedule_contract import schedule_decision


def main(spec):
    assert Path('/kaggle/input').exists() and spec['item']=='k5'
    subprocess.run([sys.executable,'-m','unittest','test_schedule_decision','-v'],check=True)
    rows={};seen=set()
    for pin in spec['parts']:
        hits=[p for p in Path('/kaggle/input').rglob('paired-score/result.json') if sha(p)==pin['sha256']]
        assert len(hits)==1
        result=json.loads(hits[0].read_text());base=hits[0].parent
        assert result['cohort_sha256']==spec['cohort_sha256'] and result['item']=='k5'
        assert not seen.intersection(result['source_ids']);seen.update(result['source_ids'])
        for f in result['files']:assert sha(base/f['path'])==f['sha256']
        for path in (base/'rows').glob('*.jsonl'):
            for line in path.read_text().splitlines():
                row=json.loads(line);key=(row['source_id'],row['arm'],row['aligned'],row['region'])
                assert key not in rows;rows[key]=row
    assert seen==set(spec['cohort']['pilot_source_ids'])
    decision=schedule_decision(rows,spec['cohort']['pilot_source_ids'])
    # T10 is only a descriptive fallback when missing data prevent any decision.
    local=dict(spec,primary_arm=decision['chosen_on_selection'] or 'T10',decision_override=decision)
    aggregate(local)
