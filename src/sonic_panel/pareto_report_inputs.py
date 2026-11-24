"""Metadata bindings for the fixed Pareto report; execute on Kaggle.

No scoring, audio access, model, source selection or statistical interface.
The caller pins each original report before passing it to these adapters.
"""
import hashlib
import json
from pathlib import Path
import re

from sonic_panel.blend_request_plan import require, requests_for

CONTRACT = 'SC203_V23_PARETO_REPORT_INPUTS_V2_PCM16'
ARMS = ('FGD', 'DFT', 'M1', 'B1-0')


def exact_json(root, relative, expected_sha256):
    """Read one pinned file without traversing unrelated notebook trees."""
    root, relative = Path(root), Path(relative)
    require(not relative.is_absolute() and '..' not in relative.parts,
            'Unsafe report path')
    require(re.fullmatch(r'[0-9a-f]{64}', expected_sha256) is not None,
            'Invalid report hash')
    current = root
    require(not current.is_symlink(), 'Symlink input root')
    for part in relative.parts:
        current /= part
        require(not current.is_symlink(), 'Symlink report member')
    require(current.is_file(), 'Missing original report')
    raw = current.read_bytes()
    require(hashlib.sha256(raw).hexdigest() == expected_sha256, 'Changed original report')
    return json.loads(raw)


def metadata(manifest):
    require(manifest.get('role') == 'fgd-dev' and manifest.get('sources') == 64,
            'Complete original dev manifest required')
    rows = {r['id']: r for r in manifest['rows']}
    require(len(rows) == len(manifest['rows']) == 448, 'Incomplete unique dev support')
    counts = {}
    for row in rows.values():
        require(row['role'] == 'fgd-dev' and row['official_split'] == 'train',
                'Train-dev material only')
        counts[row['source_id']] = counts.get(row['source_id'], 0) + 1
    require(len(counts) == 64 and set(counts.values()) == {7}, 'Whole-source support required')
    return rows


def cell(meta, system, audio, clean, runtime, visqol, index=None, reported=None):
    require(system == 'blend' or system in ARMS, 'Unknown report arm')
    require((system == 'blend' and type(index) is int and index in range(11))
            or (system in ARMS and index is None), 'Changed grid or arm identity')
    result = dict(sample_id=meta['id'], source_id=meta['source_id'], system=system,
                  official_split=meta['official_split'], role=meta['role'],
                  attributes=meta['specifics'], audio_sha256=audio, clean_sha256=clean,
                  runtime=runtime, visqol=visqol, alpha_index=index,
                  requests=requests_for(audio, clean, meta['specifics'], runtime, visqol))
    if reported is not None:
        result['reported'] = reported
    return result


def check_row(row, rows):
    require(row['sample_id'] in rows, 'Unknown sample')
    meta = rows[row['sample_id']]
    require(row['source_id'] == meta['source_id'] and row['role'] == meta['role']
            and row['official_split'] == meta['official_split'], 'Changed row identity')
    require('attributes' not in row or row['attributes'] == meta['specifics'],
            'Changed degradation attributes')
    return meta


def baseline_cells(report, manifest, runtime, visqol):
    require(report['status'] == 'COMPLETE_FIXED_TRAIN_DEV_BASELINES'
            and report['selection'] is report['fresh_test_accessed'] is False,
            'Original fixed train baseline required')
    rows, cells, seen = metadata(manifest), [], set()
    for row in report['rows']:
        meta = check_row(row, rows)
        require(meta['id'] not in seen, 'Duplicate baseline sample')
        seen.add(meta['id'])
        for branch, system, index in [('sonicmaster', 'blend', 0), ('input', 'blend', 10),
                                      ('M1', 'M1', None), ('B1-0', 'B1-0', None)]:
            values = row['scores'][branch]
            reported = {k: values[k] for k in ('ssim', 'pq', 'kl_x1000')}
            reported['visqol'] = values['visqol']['value']
            cells.append(cell(meta, system, row['audio_hashes'][branch], row['clean_sha256'],
                              runtime, visqol, index, reported))
    return cells


def serial_cells(report, manifest, runtime, visqol):
    require(report['status'] == 'COMPLETE_FIXED_TRAIN_DEV_BLEND_FRONTIER'
            and report['selection'] is report['fresh_test_accessed'] is False,
            'Original serial blend owner required')
    rows, cells, seen = metadata(manifest), [], set()
    for row in report['rows']:
        meta = check_row(row, rows)
        require(meta['id'] not in seen and set(row['waves']) == {str(i) for i in range(1, 10)},
                'Duplicate sample or changed interior grid')
        seen.add(meta['id'])
        for i in range(1, 10):
            wave = row['waves'][str(i)]
            require(wave['alpha_index'] == i and wave['export'] == 'PCM_16'
                    and wave['arithmetic'] == 'float64 decoded original PCM16'
                    and wave['clipped_samples'] == 0, 'Changed original blend export')
            cells.append(cell(meta, 'blend', wave['sha256'], row['clean_sha256'], runtime,
                              visqol, i, row['scores'][str(i)]))
    return cells


def f0_cells(report, manifest, runtime, visqol, arm, render):
    """Bind scores to the pinned PCM16 export, never the pre-export array.

    Both reports must have been hash-verified by the caller. Their pairing,
    provenance and complete partition support must agree before making keys.
    """
    require(arm in ('FGD', 'DFT'), 'Unknown F0 arm')
    status = 'COMPLETE_F0_ORACLE_DEV' if arm == 'FGD' else 'COMPLETE_DFT_F0_ORACLE_DEV'
    require(report['status'] == status and report['metric_binding'] == runtime
            and report['selection'] is report['fresh_test_accessed'] is False,
            'Original fixed F0 report required')
    render_status = ('COMPLETE_F0_ORACLE_RENDER_PENDING_SCORE' if arm == 'FGD'
                     else 'COMPLETE_DFT_F0_ORACLE_RENDER_PENDING_SCORE')
    require(render['status'] == render_status and render['metric_binding'] == runtime
            and render['selection'] is render['fresh_test_accessed'] is False
            and render['official_split'] == 'train' and render['role'] == 'fgd-dev',
            'Original fixed F0 render required')
    for field in ('manifest_sha256', 'checkpoint_sha256', 'evaluation_spec_sha256',
                  'sigma_receipt_sha256', 'phase_r_analysis_sha256'):
        require(report[field] == render[field], 'Changed F0 render provenance: ' + field)
    rendered = {r['sample_id']: r for r in render['rows']}
    require(len(rendered) == len(render['rows'])
            and set(rendered) == {r['sample_id'] for r in report['rows']},
            'Changed F0 render support')
    rows, cells, seen = metadata(manifest), [], set()
    label = 'oracle' if arm == 'FGD' else 'dft'
    for row in report['rows']:
        meta = check_row(row, rows)
        require(meta['id'] not in seen, 'Duplicate F0 sample')
        seen.add(meta['id'])
        require(row['training_target'] == 'C' and row['checkpoint_selected_on_dev'] is False,
                'Changed target or dev-selected checkpoint')
        original = rendered[meta['id']]
        require(check_row(original, rows) == meta
                and original['clean_sha256'] == row['clean_sha256']
                and original['pairing'] == row['render_pairing'],
                'Changed F0 export reference or pairing')
        wave = original['waves'][label]
        array_hash = (row['render_pairing']['rendered_hashes'][label] if arm == 'FGD'
                      else row['render_pairing']['rendered_sha256'])
        require(wave['pre_export_array_sha256'] == array_hash
                and wave['subtype'] == 'PCM_16' and wave['sample_rate'] == 44100
                and re.fullmatch(r'[0-9a-f]{64}', wave['sha256']) is not None,
                'Changed F0 PCM16 export binding')
        cells.append(cell(meta, arm, wave['sha256'], row['clean_sha256'], runtime, visqol,
                          reported=row['scores'][label]))
    return cells


def parallel_cells(plan, manifest):
    require(plan['status'] == 'PREPARED_DISJOINT_REQUEST_PLAN'
            and plan['alpha_indices'] == list(range(1, 10)), 'Original request plan required')
    rows, grouped = metadata(manifest), {}
    for entry in plan['requests']:
        for use in entry['uses']:
            sample, index, kind = use['sample_id'], use['alpha_index'], use['kind']
            require(sample in rows and type(index) is int and 1 <= index <= 9,
                    'Unknown sample or changed alpha')
            require(kind in ('cheap', 'pq', 'visqol'), 'Unknown metric family')
            identity = (sample, index)
            values = grouped.setdefault(identity, {})
            require(kind not in values, 'Duplicate sample/alpha metric')
            values[kind] = dict(key=entry['key'], request=entry['request'])
    cells = []
    for (sample, index), values in sorted(grouped.items()):
        require(set(values) == {'cheap', 'pq', 'visqol'}, 'Incomplete cell metric families')
        request = values['cheap']['request']
        item = cell(rows[sample], 'blend', request['audio'], request['clean'],
                    plan['runtime'], plan['visqol'], index)
        require(item['requests'] == values, 'Conflicting waveform/reference/runtime')
        cells.append(item)
    require(len(cells) == plan['samples'] * 9, 'Incomplete fixed parallel grid')
    return cells
