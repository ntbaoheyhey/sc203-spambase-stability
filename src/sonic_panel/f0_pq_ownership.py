"""Supplemental production-quality requests for the fixed F0 waveforms.

The caller verifies original render/gate evidence on Kaggle before planning.
Cheap and ViSQOL requests are never executed by this module.
"""
from collections import Counter
import json
from pathlib import Path

from sonic_panel.blend_request_plan import digest, hash_value, require
from sonic_panel.fgd_contracts import sha256_file
from sonic_panel.fgd_f0_assets import contained


CONTRACT = 'SC203_V23_F0_SUPPLEMENTAL_PQ_V1'


def pq_request(audio, runtime):
    request = dict(audio=hash_value(audio), clean=None, attributes=[], kind='pq',
                   runtime=hash_value(runtime))
    return dict(key='metrics/' + digest(request), request=request)


def build_supplement(manifest, batches, blend_plan, existing_seals):
    """Keep blend assignments fixed; share any identical existing/planned key."""
    require(manifest['role'] == 'fgd-dev' and manifest['sources'] == 64,
            'Original complete dev manifest required')
    expected = {r['id']: r for r in manifest['rows']}
    require(len(expected) == len(manifest['rows']) == 448, 'Complete unique samples required')
    counts = Counter(r['source_id'] for r in expected.values())
    require(len(counts) == 64 and set(counts.values()) == {7}, 'Whole original sources required')
    require(all(r['role'] == 'fgd-dev' and r['official_split'] == 'train'
                for r in expected.values()), 'Train-dev only')
    runtime = hash_value(blend_plan['runtime'])
    planned = {e['key']: e for e in blend_plan['requests']}
    require(len(planned) == len(blend_plan['requests']), 'Duplicate blend key')
    owners, seen, uses = set(), {'FGD': set(), 'DFT': set()}, {}
    for batch in sorted(batches, key=lambda b: b['owner']):
        arm, owner = batch['arm'], batch['owner']
        require(arm in seen and owner not in owners, 'Unknown arm or repeated owner')
        owners.add(owner)
        require(batch['metric_binding'] == runtime, 'Pinned runtime differs')
        label = 'oracle' if arm == 'FGD' else 'dft'
        for row in sorted(batch['rows'], key=lambda r: r['sample_id']):
            sample = row['sample_id']
            require(sample in expected and sample not in seen[arm], 'Repeated or unknown F0 sample')
            meta = expected[sample]
            require(row['source_id'] == meta['source_id'] and row['attributes'] == meta['specifics']
                    and row['role'] == 'fgd-dev' and row['official_split'] == 'train',
                    'Original F0 sample identity changed')
            seen[arm].add(sample)
            wave = row['waves'][label]
            require(wave['subtype'] == 'PCM_16' and wave['sample_rate'] == 44100,
                    'Original F0 export changed')
            path = Path(wave['path'])
            require(not path.is_absolute() and '..' not in path.parts, 'Unsafe original waveform path')
            item = pq_request(wave['sha256'], runtime)
            use = dict(owner=owner, arm=arm, sample_id=sample, label=label,
                       path=wave['path'], audio_sha256=wave['sha256'])
            entry = uses.setdefault(item['key'], dict(**item, uses=[]))
            require(entry['request'] == item['request'], 'Request hash conflict')
            entry['uses'].append(use)
    require(all(samples == set(expected) for samples in seen.values()), 'Both complete F0 arms required')
    entries = []
    for key, value in sorted(uses.items()):
        entry = dict(value, uses=sorted(value['uses'], key=lambda u: (u['owner'], u['sample_id'])))
        if key in existing_seals:
            entry.update(disposition='REUSE_ORIGINAL_SEAL', result_sha256=hash_value(existing_seals[key]))
            if key in planned:
                require(planned[key]['disposition'] == 'REUSE_ORIGINAL_SEAL'
                        and planned[key]['result_sha256'] == existing_seals[key], 'Blend/original conflict')
        elif key in planned:
            require(planned[key]['request'] == entry['request']
                    and planned[key]['disposition'] == 'SINGLE_NEW_OWNER', 'Blend assignment conflict')
            entry.update(disposition='REUSE_PLANNED_BLEND', owner=planned[key]['owner'])
        else:
            entry.update(disposition='SINGLE_NEW_F0_PQ_OWNER', owner=entry['uses'][0]['owner'],
                         locator=entry['uses'][0])
        entries.append(entry)
    return dict(contract=CONTRACT, status='PREPARED_F0_SUPPLEMENTAL_PQ', runtime=runtime,
                samples_per_arm=448, sources_per_arm=64, arms=['FGD', 'DFT'],
                owners=sorted(owners), requests=entries, metric_calls=0,
                cheap_metric_calls=0, visqol_metric_calls=0, gate_changes=0)


def execute_pq(entry, owner, render_root, engine, cache_root=Path('.')):
    require(entry['disposition'] == 'SINGLE_NEW_F0_PQ_OWNER' and entry['owner'] == owner,
            'Request is not assigned to this F0 PQ owner')
    require(not Path('STOP').exists(), 'Root STOP')
    use = entry['locator']
    require(use in entry['uses'] and use['owner'] == owner, 'Invalid original waveform locator')
    require(entry['request'] == pq_request(use['audio_sha256'], engine.binding)['request']
            and entry['key'] == pq_request(use['audio_sha256'], engine.binding)['key'],
            'Request identity differs from frozen waveform/runtime')
    folder = contained(cache_root, entry['key'])
    require(not folder.exists(), 'Preserve existing seal or incomplete intent')
    path = contained(render_root, use['path'])
    require(sha256_file(path) == use['audio_sha256'], 'Original F0 waveform changed')
    engine.score(path, None, [], 'pq')
    intent = json.loads((folder / 'intent.json').read_text())
    result = json.loads((folder / 'result.json').read_text())
    seal = json.loads((folder / 'complete.json').read_text())
    require(intent == result['request'] == entry['request'], 'Produced request changed')
    digest = sha256_file(folder / 'result.json')
    require(seal['result_sha256'] == digest, 'Produced metric seal differs')
    return dict(key=entry['key'], result_sha256=digest, value=result['value'])
