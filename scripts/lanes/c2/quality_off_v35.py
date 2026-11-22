"""Compare each frozen system with its own bypass waveform on the same songs."""
import csv
import io

import numpy as np


def on_off_panel(songs, draws):
    paired = [r for r in songs if r['delta_pq'] is not None and r['delta_visqol'] is not None]
    n = len(paired)
    row = dict(n_sources=n, n_pairs=sum(r['n_variants'] for r in paired),
               pq_sources=sum(r['delta_pq'] is not None for r in songs),
               visqol_sources=sum(r['delta_visqol'] is not None for r in songs),
               status='FULL' if n == len(songs) else ('PARTIAL' if n else 'MISSING'), draws=0)
    if not n:
        return row
    pq = np.array([r['delta_pq'] for r in paired])
    visqol = np.array([r['delta_visqol'] for r in paired])
    up = visqol > 0
    indicators = {'visqol_up': up, 'up_lower_pq': up & (pq < 0), 'up_preserved_pq': up & (pq >= 0)}
    row['up_equal_pq'] = int((up & (pq == 0)).sum())
    row.update({name: int(mask.sum()) for name, mask in indicators.items()})
    values = {'delta_pq': pq, 'delta_visqol': visqol,
              **{name + '_pct': mask * 100. for name, mask in indicators.items()}}
    samples = draws(n) if n > 1 else None
    row['draws'] = len(samples) if samples is not None else 0
    for name, vector in values.items():
        row[name] = float(vector.mean())
        if samples is not None:
            row[name + '_lo'], row[name + '_hi'] = np.quantile(vector[samples].mean(axis=1), [.025, .975])
    return row


def off_quality_tables(spec, files, draws, read_source_scores, paired_panel_fad):
    summaries, sources = [], []
    grids = spec['off_arms']
    full_counts, full = read_source_scores(files['target.csv'], set(grids['prompt-vocal']))
    control_arms = {a for system, arms in grids.items() if system != 'prompt-vocal' for a in arms}
    control_counts, controls = read_source_scores(files['round_two_source_arm_metric.csv'], control_arms,
                                                  require_all_panels=False)
    for scope, counts in full_counts.items():
        if any(counts.get(sid) != count for sid, count in control_counts[scope].items()):
            raise ValueError('Off comparison source membership differs on ' + scope)
    for system, (on, off) in grids.items():
        is_full = system == 'prompt-vocal'
        scores = full if is_full else controls
        fad_file = 'target_fad.csv' if is_full else 'fad32.csv'
        fad = {r['scope']: r for r in csv.DictReader(io.StringIO(files.get(fad_file, '')))
               if r['arm'] == on and r['reference'] == off}
        for scope, counts in full_counts.items():
            common = dict(scope=scope, system=system, arm=on, reference=off, w=spec['selected_w'])
            songs = []
            for sid, count in sorted(counts.items()):
                song = dict(common, source_id=sid, n_variants=count)
                for metric in ('pq', 'visqol'):
                    activated = scores[scope].get((sid, on, metric), np.nan)
                    bypass = scores[scope].get((sid, off, metric), np.nan)
                    change = activated - bypass
                    song['delta_' + metric] = float(change) if np.isfinite(change) else None
                songs.append(song)
            sources.extend(songs)
            row = dict(common, target_sources=len(counts), target_pairs=sum(counts.values()), seed=spec['seed'],
                       **on_off_panel(songs, draws))
            # FAD belongs to the joint distribution of the panel. Only a released paired reference supplies its CI.
            measurement = paired_panel_fad(fad.get(scope), scope, spec)
            row.update({'fad_' + k: v for k, v in measurement.items()})
            summaries.append(row)
    return summaries, sources
