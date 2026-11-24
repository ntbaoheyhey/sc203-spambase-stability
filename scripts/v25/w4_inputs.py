"""Hash-bound W4 metadata and complete source/arm/ear identities."""
import csv,hashlib
from pathlib import Path


def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def resolve(pin,root=None):
    name=Path(pin['filename'])
    assert not name.is_absolute() and '..' not in name.parts
    base=Path(root) if root is not None else Path.cwd() if pin.get('embedded') else Path('/kaggle/input')
    hits=[p for p in base.rglob(str(name)) if p.is_file() and sha(p)==pin['sha256']]
    assert len(hits)==1,'Missing, ambiguous or mismatched W4 metadata'
    return hits[0]


def presence_tables(pin,sample,code,root=None):
    with resolve(pin['presence'],root).open(newline='') as f:presence=list(csv.DictReader(f))
    with resolve(pin['sheet'],root).open(newline='') as f:sheet=list(csv.DictReader(f))
    arms=['X','V','Cv','S'];ears=['primary_DSP','ViSQOL_shared_headroom']
    expected={(item,arm,ear) for item in sample for arm in arms for ear in ears}
    keys=[(r['item_id'],r['version'],r['ear']) for r in presence]
    assert len(keys)==len(set(keys)) and set(keys)==expected
    assert len(sheet)==len(sample) and {r['item_id'] for r in sheet}==set(sample)
    assert all(r['source_id']==sample[r['item_id']]['source_id'] and r['code']==code for r in presence+sheet)
    table={k:r for k,r in zip(keys,presence)}
    for item in sample:
        for arm in arms:
            a,b=[table[item,arm,ear]['present'] for ear in ears]
            assert a in ['0','1','NA'] and a==b
    assert all(r['output_codes_present']==table[r['item_id'],'S',ears[0]]['present'] for r in sheet)
    return presence,sheet
