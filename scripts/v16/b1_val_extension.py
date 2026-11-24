"""Validation-only extension; leaves the live fixed-test plan untouched."""
import copy
import hashlib
import json
from pathlib import Path

from common import OUT,artifact
from b1_official_plan import committed_json,SUPPORT,EXPECTED_FRAMES,ROLE

PLAN=OUT/'val-coverage-extension-plan-v4/plan.json'
MANIFEST=OUT/'val-extension-verification/manifest.json'
POLICY=Path('docs/v16/WS5_VALIDATION_COVERAGE_EXTENSION.md')


def combine(base,plan,extra):
    """Join only the exact eight preregistered variants of existing val sources."""
    value=copy.deepcopy(base)
    if value['kind']!='validation' or value['scope']!='official_val' or len(value['rows'])!=64:
        raise ValueError('Original official-val plan required')
    old={r['source_id']:r for r in value['rows']}
    expected={r['id']:r for r in plan['added']}
    if len(old)!=64 or len(expected)!=8 or len(extra)!=8 or len({r['sample_id'] for r in extra})!=8:
        raise ValueError('Exactly eight unique additional variants required')
    if set(expected)!={r['sample_id'] for r in extra}:
        raise ValueError('Extension differs from preselected metadata')
    before_ids={r['sample_id'] for r in value['rows']}
    labels={a for r in value['rows'] for a in r['attributes']}
    for row in extra:
        sid=row['sample_id'];source=row['source_id'];e=expected[sid]
        if (source not in old or sid in before_ids or source!=e['source_id'] or
            row['official_split']!='val' or row['scope']!='official_val' or
            row['prompt']!=e['prompt'] or row['attributes']!=e['specifics'] or
            not set(row['attributes'])<=labels or row['outer_fold']!=old[source]['outer_fold'] or
            row['group']!={1:'Single',2:'Double',3:'Triple'}[len(row['attributes'])] or
            row['device']!='MPS float32' or any(k in row for k in ('alias','aliases','synthetic_source'))):
            raise ValueError('Original validation identity, fold and generation device required')
        if set(row['audio'])!=set(ROLE):raise ValueError('Four original branches required')
        for branch,d in row['audio'].items():
            p=Path(d['path'])
            if (p.is_absolute() or '..' in p.parts or p.is_symlink() or
                p.name!=sid+'_'+branch+'.wav' or
                not p.resolve().is_relative_to(Path.cwd().resolve()) or
                d['original_frames']!=EXPECTED_FRAMES[branch] or d['common_prefix_frames']!=SUPPORT or
                d['sample_rate']!=44100 or d['channels']!=2 or d['subtype']!='PCM_16' or
                len(d['sha256'])!=64 or any(c not in '0123456789abcdef' for c in d['sha256'])):
                raise ValueError('Pinned extension format/path/hash required')
        if row['audio']['clean']['sha256']!=old[source]['audio']['clean']['sha256']:
            raise ValueError('Extension clean source differs from existing val source')
        value['rows'].append(copy.deepcopy(row))
        value['selection_rows'].append(dict(sample_id=sid,source_id=source,official_split='val',attributes=row['attributes']))
        value['paths'][sid]={ROLE[b]:d['path'] for b,d in row['audio'].items()}
        value['input_pins'][sid]={ROLE[b]:d['sha256'] for b,d in row['audio'].items()}
    if value['selection_rows']!=plan['selection_rows']:
        raise ValueError('Exact prospective row order required')
    if {r['source_id'] for r in value['rows']}!=set(old):
        raise ValueError('No new source can enter selection')
    return value


def extend(base):
    plan,pp=committed_json(PLAN);manifest,mp=committed_json(MANIFEST)
    if manifest['status']!='PASS' or manifest['plan']!=pp or manifest['additional_samples']!=8:
        raise RuntimeError('Complete verified extension required')
    for evidence in manifest['evidence']:
        if artifact(evidence['path'])!=evidence:
            raise RuntimeError('Validation generation evidence changed')
        committed_json(evidence['path'])
    value=combine(base,plan,manifest['rows'])
    value['original_identity_sha256']=value.pop('identity_sha256')
    value['manifests'] += [pp,mp,artifact(POLICY),*manifest['evidence']]
    value['validation_extension']=dict(samples=72,sources=64,original_t4_samples=64,additional_mps_samples=8,
        unchanged_source_folds=True,selected_by_metadata_only=True,device_equivalence_claim=False)
    value['identity_sha256']=hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()
    return value
