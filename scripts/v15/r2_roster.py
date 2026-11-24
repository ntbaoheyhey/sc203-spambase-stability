"""Pure roster checks: baseline permission cannot authorize test-based selection."""
import hashlib
import json
from pathlib import Path

SPLIT_SHA='7ea91bab684e62cedd53aaba3063a2f6aeb0ab69b3bdc9395e72e3a783f7b022'


def select_rows(rows, scope, baseline_authorized=False):
    assert len(rows)==len({str(r['source_id']) for r in rows})==474
    assert len({r['id'] for r in rows})==474
    counts={s:sum(r['v11_split']==s for r in rows) for s in ['train','val','test','quarantine_consumed']}
    assert counts=={'train':247,'val':82,'test':83,'quarantine_consumed':62}
    if scope=='fixed_baseline474':
        assert baseline_authorized is True, 'Explicit baseline authorization required'
        selected=rows
    elif scope=='p1_trainval329':
        selected=[r for r in rows if r['v11_split'] in ('train','val')]
        assert len(selected)==329 and not any(r['v11_split'] in ('test','quarantine_consumed') for r in selected)
    else:
        raise ValueError('Unknown or unauthorized scoring scope')
    return sorted(selected,key=lambda r:str(r['source_id']))


def load_roster(scope, baseline_authorized=False):
    path=Path('outputs/v11_20261107T134644Z/split-final.json')
    assert hashlib.sha256(path.read_bytes()).hexdigest()==SPLIT_SHA
    return select_rows(json.loads(path.read_text())['rows'],scope,baseline_authorized)
