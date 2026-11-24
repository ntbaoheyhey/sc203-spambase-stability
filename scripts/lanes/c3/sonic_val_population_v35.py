"""Count published SonicMaster VAL source identities and documented prior use. No waveform or score reads."""
import csv
import hashlib
import json
from collections import defaultdict
from pathlib import Path
import re
import subprocess

from splits_v33 import META, identities, row_from_metadata

PIN = 'b869ec0ad0330e5d3a6e713b0846dfc15d08cb41'
REV = '04cc0dd51ff748b41373308d9ee152796c840233'
EFFECTS = ('dark', 'xband', 'comp', 'volume')
OUT = Path('outputs/lanes/c3/sonic_val_v35')


def git(*args):
    return subprocess.check_output(['git', *args])


def write_table(path, rows):
    with path.open('w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def recorded_uses():
    result = {}
    protected = json.loads(git('show', PIN + ':outputs/lanes/c3/splits_v33/protected_sources.json'))
    result['v33_protected'] = set(map(str, protected['source_ids']))
    for name in ('manifest', 'manifest_research'):
        records = git('show', PIN + ':configs/kaggle/' + name + '.jsonl').splitlines()
        result[name] = {str(json.loads(line)['source_id']) for line in records}
    val64 = json.loads(git('show',PIN+':outputs/v16_20261108T162135Z/official-execution-preflight-v2/val_manifest.json'))
    result['previous_val64'] = identities(val64)
    assert len(result['previous_val64']) == 64
    history = set()
    manifests = ('configs/kaggle/manifest.jsonl','configs/kaggle/manifest_research.jsonl')
    revisions = git('rev-list','--objects',PIN,'--',*manifests).decode().splitlines()
    for entry in revisions:
        blob, _, name = entry.partition(' ')
        if name in manifests:
            for line in git('cat-file','blob',blob).splitlines():
                if line.strip():
                    history.add(str(json.loads(line)['source_id']))
    result['historical_manifest_versions'] = history
    paths = git('ls-tree', '-r', '--name-only', PIN, '--', 'outputs', 'results').decode().splitlines()
    named = defaultdict(list)
    for path in paths:
        if '/collected/' not in path and not path.startswith('results/'):
            continue
        for source in re.findall(r'(?:^|/)([0-9]+)_deg[1-7](?=[/._-]|$)', path):
            if not named[source]:
                named[source].append(path)
    result['named_prior_output'] = set(named)
    # Distinguish shared training-corpus membership from project-specific reserved or used source IDs.
    for split in ('POOL_TRAIN', 'DEV_FIT', 'DEV_GATE', 'CONFIRM', 'POWER_RESERVE'):
        obj = json.loads(git('show', PIN + ':outputs/lanes/c3/splits_v33/' + split + '.json'))
        ids = obj['source_ids'] if 'source_ids' in obj else [r['source_id'] for r in obj['anchors']]
        result[split] = set(map(str, ids))
    return result, named


def val_rows():
    receipt = json.loads((META/'receipt.json').read_bytes())
    assert receipt['revision'] == REV and receipt['audio_accessed'] is False
    rows = defaultdict(list)
    for shard in receipt['files']:
        body = (META/shard['path']).read_bytes()
        if hashlib.sha256(body).hexdigest() != shard['sha256']:
            raise ValueError('Metadata shard differs from the pinned revision')
        for i, line in enumerate(body.splitlines()):
            obj = json.loads(line)
            meta = obj['meta'] if isinstance(obj['meta'],dict) else json.loads(obj['meta'])
            if meta['split'] == 'val':
                row = row_from_metadata(obj, shard, i, line)
                rows[row['source_id']].append(row)
    return rows


def main():
    rows = val_rows()
    known, named = recorded_uses()
    by_source = []
    for sid, variants in sorted(rows.items()):
        assert len(variants)==len({r['row_id'] for r in variants})==7
        vocal, = {r['vocal_label']=='vocal' for r in variants}
        reasons = [k for k, ids in known.items() if sid in ids]
        flags = {effect: sum(r['types']==[effect] and not r['hidden_clipping'][0] for r in variants) for effect in EFFECTS}
        focus_rows = sum(flags.values())
        by_source.append(dict(source_id=sid, n_variants=len(variants), vocal=vocal, **flags,
            focus_union_rows=7 if vocal else focus_rows, historical_groups='|'.join(reasons),
            historical_path=next(iter(named.get(sid, [])), ''),outside_known_lists=not reasons))
    if len(by_source)!=500:
        raise ValueError('Expected 500 VAL source identities')
    vocal_candidates = [r['source_id'] for r in by_source if r['outside_known_lists'] and r['vocal']]
    chosen = set(sorted(vocal_candidates,key=lambda sid:(hashlib.sha256(('SC203-VAL-SELECT-v1|'+sid).encode()).hexdigest(),sid))[:24])
    assert len(chosen) == 24
    for r in by_source:
        r['design_role'] = ('historical' if not r['outside_known_lists'] else
                            'separator_selection' if r['source_id'] in chosen else 'held_out_for_design')
    summary = []
    three = {'v33_protected','manifest','manifest_research'}
    for group, sub in [('all_val',by_source),('outside_three_lists',[r for r in by_source if not three.intersection(r['historical_groups'].split('|'))]),
                      ('outside_audited_history',[r for r in by_source if r['outside_known_lists']]),
                      ('separator_selection',[r for r in by_source if r['design_role']=='separator_selection']),
                      ('held_out_for_design',[r for r in by_source if r['design_role']=='held_out_for_design'])]:
        for panel in ('all','vocal','focus_union',*EFFECTS,'vocal_any_focus_single',*('vocal_'+e for e in EFFECTS)):
            def units(r):
                if panel=='all': return r['n_variants']
                if panel=='vocal': return r['n_variants'] if r['vocal'] else 0
                if panel=='focus_union': return r['focus_union_rows']
                if panel=='vocal_any_focus_single': return sum(r[e] for e in EFFECTS) if r['vocal'] else 0
                if panel.startswith('vocal_'):return r[panel[6:]] if r['vocal'] else 0
                return r[panel]
            sizes = [n for r in sub if (n:=units(r))>0]
            summary.append(dict(history=group,panel=panel,n_sources=len(sizes),n_variants=sum(sizes)))
    OUT.mkdir(parents=True,exist_ok=True)
    write_table(OUT/'source_history.csv',by_source)
    write_table(OUT/'panel_counts.csv',summary)
    for row in summary:
        print(row['history'],row['panel'],row['n_sources'],row['n_variants'])


if __name__=='__main__':
    main()
