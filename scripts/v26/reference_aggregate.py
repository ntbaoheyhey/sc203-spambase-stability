"""K6 deployable gate plus shared raw/aligned position and runtime summaries."""
import json
from pathlib import Path
from pilot_aggregate import sha,main as aggregate
from reference_contract import reference_decision


def main(spec):
    assert Path('/kaggle/input').exists() and spec['item']=='k6' and spec['phase']=='deployable-pilot'
    rows={};seen=set()
    for pin in spec['parts']:
        hits=[p for p in Path('/kaggle/input').rglob('paired-score/result.json') if sha(p)==pin['sha256']]
        assert len(hits)==1
        result=json.loads(hits[0].read_text());base=hits[0].parent
        assert result['cohort_sha256']==spec['cohort_sha256'] and result['item']=='k6'
        assert not seen.intersection(result['source_ids']);seen.update(result['source_ids'])
        for f in result['files']:assert sha(base/f['path'])==f['sha256']
        for path in (base/'rows').glob('*.jsonl'):
            for line in path.read_text().splitlines():
                row=json.loads(line);key=(row['source_id'],row['arm'],row['aligned'],row['region'])
                assert key not in rows;rows[key]=row
    assert seen==set(spec['cohort']['pilot_source_ids'])
    decision=reference_decision(rows,spec['cohort']['pilot_source_ids'])
    aggregate(dict(spec,primary_arm=decision['chosen_on_selection'] or 'input_g1',decision_override=decision))
