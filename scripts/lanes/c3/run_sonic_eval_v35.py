"""Stage immutable FOCUS/vocal evaluation rows under C1-171 on private Kaggle."""
import argparse
import hashlib
import json
import re
from pathlib import Path

from run_sonic_selector_v35 import DATASET, DESIGN, PIPELINE_SHA, REV, ROSTER, ROSTER_SHA, STAGE, record_pr5, release_render, submit_render
from sonic_val_population_v35 import git

PIN = '3696f8f3b91fa6f845835fa2fc24acfa289d9786'
EVALUATION_SHA = '62b453c08515a07e2335814fbb8b957de8bcc230275d43e95a6ddaafe4413c37'
OUT = Path('outputs/lanes/c3/sonic_eval_v35')
SHARDS = tuple(f'e{i:03d}' for i in range(1, 13))


def stage_spec(shards):
    raw = git('show', PIN + ':docs/v35/sonic_val/evaluation.jsonl')
    pipeline = git('show', PIN + ':docs/v35/sonic_val/pipeline.json')
    selector = ROSTER.read_bytes()
    if [hashlib.sha256(x).hexdigest() for x in (raw, pipeline, selector)] != [EVALUATION_SHA, PIPELINE_SHA, ROSTER_SHA]:
        raise ValueError('SonicMaster role or pipeline differs from freeze')
    rows = [json.loads(line) for line in raw.splitlines()]
    excluded = set(json.loads(selector)['source_ids'])
    focus = [r for r in rows if r['focus_union']]
    source_ids = sorted({r['source_id'] for r in focus})
    voice = [r for r in focus if r['vocal_label'] == 'vocal']
    if (len(rows) != len({r['row_id'] for r in rows}) or len(rows) != 2149
            or len({r['source_id'] for r in rows}) != 307 or len(source_ids) != 279 or len(focus) != 1580
            or len(voice) != 1491 or len({r['source_id'] for r in voice}) != 213
            or excluded.intersection(r['source_id'] for r in rows)
            or any(r['design_role'] != 'held_out_for_design' or r['inner_split'] != 'val' for r in rows)):
        raise ValueError('C1-171 evaluation role or coverage differs')
    if not shards or len(shards) != len(set(shards)) or not set(shards) <= set(SHARDS):
        raise ValueError('Expected distinct evaluation shards')
    selected = [s for i,s in enumerate(source_ids) if SHARDS[i // 24] in shards]
    members = set(selected)
    ordered = sorted((r for r in focus if r['source_id'] in members), key=lambda r: (r['source_id'], r['row_id']))
    signature = hashlib.sha256(json.dumps([EVALUATION_SHA, sorted(shards), [r['row_id'] for r in ordered]],
                                          separators=(',', ':')).encode()).hexdigest()
    return dict(design_commit=DESIGN, evaluation_commit=PIN, evaluation_sha256=EVALUATION_SHA, pipeline_sha256=PIPELINE_SHA,
                dataset=DATASET, revision=REV, role='held_out_for_design', source_ids=selected,
                selector_source_ids=sorted(excluded), roster_sha256=signature, rows=ordered,
                shards=sorted(shards), columns={'x':'input_flac','c':'gt_flac'}, native_frames=1323000,
                scoring_support=[0,1320960])


def named_shards(name):
    match = re.fullmatch(r'sc203-c3-v34-val-eval-(?:stage|pr5)-(e[0-9]{3})(?:-(e[0-9]{3}))?-r[1-9][0-9]*',name)
    if not match:
        raise ValueError('Expected a versioned C1-171 evaluation batch')
    first, last = match.groups()
    if first not in SHARDS or (last is not None and (last not in SHARDS or last < first)):
        raise ValueError('Invalid C1-171 shard interval')
    return list(SHARDS[SHARDS.index(first):SHARDS.index(last or first)+1])


def inspect_stage(path, owner, name, spec):
    manifest = json.loads(path.read_bytes())
    expected = {r['row_id']:r['source_id'] for r in spec['rows']}
    rows = manifest['rows']
    if (manifest['design_commit'] != DESIGN or manifest['role'] != spec['role']
            or manifest['roster_sha256'] != spec['roster_sha256'] or manifest['ref'] != owner+'/'+name
            or (manifest['version'],manifest['revision'],manifest['frames'],manifest['sample_rate'],
                manifest['channels'],manifest['scoring_support']) != (1,REV,1323000,44100,2,[0,1320960])
            or len(rows)!=len(expected) or {r['row_id']:r['source_id'] for r in rows}!=expected):
        raise ValueError('Staged evaluation release differs from C1-171')
    ready = [r for r in rows if r['status']=='READY']
    if (len(ready)!=manifest['n_ready'] or len({r['source_id'] for r in ready})!=manifest['n_sources_ready']
            or any(r['status'] not in ('READY','PENDING','ERROR') or (r['status']=='READY')==bool(r['reason']) for r in rows)):
        raise ValueError('Invalid native evaluation status, reason or coverage')
    for r in ready:
        for asset in ('x','c'):
            loc=r[asset]
            if ((loc['ref'],loc['version'],loc['path'])!=(manifest['ref'],1,f'val_eval_stage/items/{r["row_id"]}/{asset.upper()}.flac')
                    or not re.fullmatch(r'[0-9a-f]{64}',loc['sha256'])):
                raise ValueError('Invalid native evaluation locator')
    return manifest


def main():
    from guard_c3 import guard
    from kaggle_v34 import collect, program, submit
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('action', choices=('submit-stage','collect-stage','submit-pr5','collect-pr5','release-pr5'))
    p.add_argument('owner')
    p.add_argument('name')
    p.add_argument('--shard', action='append', choices=SHARDS)
    p.add_argument('--resume', action='append', default=[])
    p.add_argument('--stage-manifest', type=Path)
    p.add_argument('--previous-manifest', action='append', type=Path, default=[])
    p.add_argument('--viewer', action='append', choices=('doanemily','hoangan269'), default=[])
    p.add_argument('--seconds', type=int, default=7200)
    a = p.parse_args()
    if a.action == 'submit-pr5' and (not a.stage_manifest or a.seconds <= 300):
        p.error('submit-pr5 requires the staged input manifest and more than 300 seconds')
    if a.viewer and a.action != 'release-pr5':
        p.error('Viewer grants apply to verified shared PR5 outputs')
    guard(a.owner, a.owner + '/' + a.name)
    shards = named_shards(a.name)
    if a.shard and sorted(a.shard) != shards:
        p.error('Requested shards do not match the named evaluation batch')
    if a.action == 'collect-stage':
        collect(a.owner,a.name,{'manifest.json'},'val_eval_stage',OUT / a.name,include_failed=True)
        manifest=OUT / a.name / 'manifest.json'
        if manifest.is_file():
            checked=inspect_stage(manifest,a.owner,a.name,stage_spec(shards))
            print(checked['status'],checked['n_ready'],'/',checked['n_requested'],'native evaluation pairs')
        return
    if a.action == 'collect-pr5':
        collect(a.owner,a.name,{'manifest.json','codec.json'},'val_eval_pr5',OUT / a.name,
                include_failed=True,optional_on_failure={'codec.json'})
        record_pr5(OUT,a.owner,a.name)
        return
    spec = stage_spec(shards)
    if a.action == 'submit-pr5':
        return submit_render(a,spec,EVALUATION_SHA,evaluation=True)
    if a.action == 'release-pr5':
        return release_render(a,spec,EVALUATION_SHA,evaluation=True,directory=OUT)
    for ref in a.resume:
        owner, slug = ref.split('/')
        guard(owner,ref)
        if not slug.startswith('sc203-c3-v34-val-eval-stage-'):
            raise ValueError('Only an evaluation stage may resume this population')
    spec.update(ref=a.owner+'/'+a.name, resume=a.resume, worker_seconds=8100)
    print('C1-171 evaluation',spec['shards'],len(spec['source_ids']),len(spec['rows']),flush=True)
    submit(a.owner,a.name,program(STAGE,spec,'val_eval_stage'),kernels=a.resume,internet=True,timeout=9000)


if __name__ == '__main__':
    main()
