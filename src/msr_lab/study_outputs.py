"""Tabular audit products derived only from a new v3 run's own observations."""
import csv


def table(path, fields, rows):
    with path.open('x', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def observation_tables(out, rows):
    keys = ['song_id', 'clip_id', 'stem', 'split', 'model', 'condition', 'seed']
    fields = keys + ['method', 'active', 'si_sdr_db', 'snr_db', 'lsd_db', 'target_rms']
    table(out / 'scores.csv', fields,
          ({k: row[k] for k in keys} | {'method': method} | score
           for row in rows for method, score in row['scores'].items()))
    table(out / 'missingness.csv', keys + ['reason'],
          ({k: row[k] for k in keys} | {'reason': row['missingness']}
           for row in rows if row['missingness']))
    deltas = []
    for row in rows:
        base, always = row['scores']['base']['si_sdr_db'], row['scores']['always']['si_sdr_db']
        if base is not None and always is not None:
            deltas.append({k: row[k] for k in keys} | {'always_minus_base_db': always - base})
    table(out / 'clip_deltas.csv', keys + ['always_minus_base_db'], deltas)
    table(out / 'severe_harm.csv', keys + ['always_minus_base_db'],
          (row for row in deltas if row['always_minus_base_db'] < -3))


def power_table(out, selected):
    rows = [dict(endpoint=key, **row) for key, values in selected['power_curves'].items() for row in values]
    table(out / 'power.csv', list(rows[0]), rows)


def analysis_tables(out, result):
    rows = [dict(endpoint=key, song_id=song, delta_db=value, null_db=endpoint['null_db'])
            for key, endpoint in result['endpoints'].items() for song, value in endpoint['song_deltas'].items()]
    table(out / 'song_deltas.csv', ['endpoint', 'song_id', 'delta_db', 'null_db'], rows)
    loo = []
    for key, endpoint in result['endpoints'].items():
        songs = endpoint['song_deltas']
        if len(songs) > 1:
            total = sum(songs.values())
            loo.extend(dict(endpoint=key, omitted_song=s, remaining_songs=len(songs) - 1,
                            mean_delta_db=(total - value) / (len(songs) - 1)) for s, value in songs.items())
    table(out / 'leave_one_song_out.csv', ['endpoint', 'omitted_song', 'remaining_songs', 'mean_delta_db'], loo)
    exclusions = [dict(endpoint=key, **row) for key, values in result['exclusions'].items() for row in values]
    table(out / 'excluded_songs.csv', ['endpoint', 'song_id', 'missing_cells', 'inactive_or_invalid_cells'], exclusions)
    if result['family']:
        rows = [dict(bootstrap_seed=seed, **row) for seed, values in result['family'].items() for row in values]
        table(out / 'family16.csv', list(rows[0]), rows)
