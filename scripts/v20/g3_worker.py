"""Gated dev-2 successive halving; fit only V/S and reuse sealed requests."""
import collections
import hashlib
import json
import math
from pathlib import Path
import shutil
import time
import numpy as np
import soundfile as sf
from audit_metric_cache import snapshot, closeout
from dev_worker import imported_cache
from g3_design import grid, sources_for_rung, finite_grid_fanova
from m1 import fit_apply
from metric_runtime import Metrics, FRAMES, sha, write


def config_id(config):
    assert config in grid()
    return hashlib.sha256(json.dumps(config, sort_keys=True).encode()).hexdigest()[:16]


def source_mean(records, metric):
    grouped = collections.defaultdict(list)
    for row in records:
        grouped[row['source_id']].append(row['scores']['M1'][metric])
    assert grouped and all(len(values) == 7 for values in grouped.values())
    return float(np.mean([np.mean(values) for values in grouped.values()]))


def feasibility(records):
    fits = [r['fit'] for r in records if r['fit']['fitted']]
    assert fits
    fraction = float(np.mean([r['converged'] for r in fits]))
    maximum = max(r['seconds'] for r in fits)
    return dict(passed=fraction >= .9 and maximum <= 60,
                convergence_fraction=fraction, max_seconds_per_clip=maximum)


def candidates(summaries, retain):
    """Cheap primary rank; all exact boundary ties remain alive for PQ."""
    eligible = [r for r in summaries if r['feasibility']['passed']]
    eligible.sort(key=lambda r: (-r['source_mean_ssim'], r['config_index']))
    if not eligible:
        return []
    boundary = eligible[min(retain, len(eligible))-1]['source_mean_ssim']
    return [r for r in eligible if r['source_mean_ssim'] >= boundary]


def rank_survivors(alive, retain):
    assert all(np.isfinite(r['source_mean_pq']) for r in alive)
    return sorted(alive, key=lambda r: (-r['source_mean_ssim'], -r['source_mean_pq'],
                  r['config']['steps'], r['config_index']))[:retain]


def main(spec):
    started = time.monotonic()
    assert spec['causal_decision'] == 'CODEC_G2_ALLOWED' and spec['g2_status'] == 'PASS_G2'
    assert all(r['official_split'] == 'train' and r['role'] == 'dev-2' for r in spec['rows'])
    all_sources = sorted({r['source_id'] for r in spec['rows']})
    rung = spec['rung']
    selected = sources_for_rung(all_sources, rung)
    rows = [r for r in spec['rows'] if r['source_id'] in selected]
    assert len(rows) == len(selected)*7 and len({r['id'] for r in rows}) == len(rows)
    configurations = spec['configurations']
    assert configurations and all(c in grid() for c in configurations)
    assert len({config_id(c) for c in configurations}) == len(configurations)
    if rung == 0:
        assert configurations == grid()
    out = Path('g3-results'); out.mkdir(exist_ok=False)
    imported = imported_cache(); inherited = snapshot()
    engine = Metrics(spec)
    prepared = {}; generated = {}; prior = {}
    for p in Path('/kaggle/input').rglob('prepared-audio/result.json'):
        data = json.loads(p.read_text()); assert data['status'] == 'COMPLETE'
        for r in data['rows']:
            if r['role'] == 'dev-2': prepared[r['id']] = (p.parent/r['id'], r)
    for p in Path('/kaggle/input').rglob('generated/*/receipt.json'):
        r = json.loads(p.read_text())
        if r['role'] == 'dev-2': generated[r['id']] = (p.parent, r)
    for p in Path('/kaggle/input').rglob('g3-results/*/*/result.json'):
        r = json.loads(p.read_text()); key = (r['config_id'], r['sample_id'])
        assert key not in prior
        assert r['official_split'] == 'train' and r['role'] == 'dev-2'
        prior[key] = (p.parent, r)
    write(out/'run-lock.json', dict(metric_binding=engine.binding, rung=rung,
          causal_analysis=spec['causal_analysis'], g2_result=spec['g2_result'],
          dev_manifest_sha256=spec['dev_manifest_sha256'], sources=selected,
          configurations=configurations, official_split='train'))
    summaries = []; by_config = {}
    for config in configurations:
        ident = config_id(config); records = []
        for row in rows:
            sid = row['id']; folder = out/ident/sid; folder.mkdir(parents=True)
            previous = prior.get((ident, sid))
            if previous:
                parent, record = previous
                assert record['source_id'] == row['source_id'] and record['config'] == config
                assert record['attributes'] == row['specifics']
                for branch, digest in record['audio_hashes'].items():
                    src = parent/(branch+'.wav'); assert sha(src) == digest
                    shutil.copyfile(src, folder/src.name)
                assert record['metric_binding'] == engine.binding
                record = json.loads(json.dumps(record))
            else:
                pp, pr = prepared[sid]; gp, gr = generated[sid]
                assert pr['source_id'] == gr['source_id'] == row['source_id']
                waves = {}
                for name, path, digest in (
                    ('X', pp/'X.wav', pr['hashes']['X']['wav_sha256']),
                    ('C', pp/'C.wav', pr['hashes']['C']['wav_sha256']),
                    ('V', gp/'V.wav', gr['hashes']['V']),
                    ('S', gp/'S.wav', gr['hashes']['S'])):
                    assert sha(path) == digest
                    wave, sr = sf.read(path, always_2d=True)
                    assert sr == 44100 and len(wave) >= FRAMES
                    waves[name] = wave[:FRAMES]
                # No clean waveform crosses the fitting boundary.
                output, fit = fit_apply(waves['X'], waves['V'], waves['S'], row['specifics'], **config)
                for name, wave in [('M1', output), ('S', waves['S']), ('clean', waves['C'])]:
                    sf.write(folder/(name+'.wav'), np.clip(wave, -1, 1), 44100, subtype='PCM_16')
                scores = {name: dict(engine.score(folder/(name+'.wav'), folder/'clean.wav',
                          row['specifics'], 'cheap')) for name in ('M1', 'S')}
                record = dict(sample_id=sid, source_id=row['source_id'], attributes=row['specifics'],
                    config_id=ident, config=config, official_split='train', role='dev-2',
                    metric_binding=engine.binding, fit=fit, scores=scores,
                    audio_hashes={name:sha(folder/(name+'.wav')) for name in ('M1','S','clean')})
            # Preserve inherited receipt rather than overwriting it with learned values.
            if previous: write(folder/'inherited-result.json', previous[1])
            write(folder/'cheap-result.json', record)
            records.append(record)
        by_config[ident] = records
        summary = dict(config_id=ident, config=config, config_index=grid().index(config),
            sources=selected, official_split='train', rung=rung,
            source_mean_ssim=source_mean(records, 'ssim'), feasibility=feasibility(records))
        summaries.append(summary)
        print(json.dumps(dict(phase='G3-cheap', rung=rung, completed=len(summaries),
                              expected=len(configurations))), flush=True)
    retain = math.ceil(len(configurations)/3)
    alive = candidates(summaries, retain)
    for summary in alive:
        ident = summary['config_id']; records = by_config[ident]
        for record in records:
            folder = out/ident/record['sample_id']
            for branch in ('M1', 'S'):
                record['scores'][branch]['pq'] = engine.score(folder/(branch+'.wav'), None, [], 'pq')
        summary['source_mean_pq'] = source_mean(records, 'pq')
    survivors = rank_survivors(alive, retain)
    # CLAP is restricted to retained configurations; inherited results are reused.
    for summary in survivors:
        ident = summary['config_id']
        for record in by_config[ident]:
            folder = out/ident/record['sample_id']
            record['embeddings'] = {branch:engine.score(folder/(branch+'.wav'), None, [], 'clap')
                                    for branch in ('M1', 'S', 'clean')}
    for ident, records in by_config.items():
        for record in records:
            write(out/ident/record['sample_id']/'result.json', record)
    audit = closeout(inherited); write(out/'metric-audit.json', audit)
    result = dict(status='COMPLETE' if survivors else 'STOP_NO_FEASIBLE_CONFIGURATION',
        rung=rung, sources=selected, summaries=summaries, survivors=survivors,
        retained=len(survivors), requested_retained=retain,
        records=[r for records in by_config.values() for r in records],
        metric_audit_sha256=sha(out/'metric-audit.json'), imported_metric_results=imported,
        official_split='train', role='dev-2', test_data_used=False,
        wall_s=time.monotonic()-started)
    if rung == 0: result['fanova'] = finite_grid_fanova(summaries)
    write(out/'result.json', result)


if __name__ == '__main__':
    raise SystemExit('Only the immutable gated Kaggle bundle may invoke this worker')
