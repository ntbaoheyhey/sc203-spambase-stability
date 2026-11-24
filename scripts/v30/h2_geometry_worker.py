"""Kaggle-only duration census; no audio, model, metric or fixture execution."""
import csv
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
import hashlib
import io
import json
from pathlib import Path
import time
import urllib.request
import zipfile


def digest(path, algorithm='sha256'):
    h = hashlib.new(algorithm)
    with Path(path).open('rb') as stream:
        for block in iter(lambda: stream.read(8 << 20), b''): h.update(block)
    return h.hexdigest()


def counts(length, chunk, stride):
    original = (length + stride - 1) // stride
    required = 1 + (max(0, length - chunk) + stride - 1) // stride
    return original, required, original - required


def main(spec):
    assert Path('/kaggle/input').is_dir()
    for name, expected in spec['source_hashes'].items(): assert digest(name) == expected
    started = time.perf_counter(); out = Path('h2-geometry'); out.mkdir(exist_ok=False)
    archive = Path('/kaggle/working/fma_metadata.zip')
    with urllib.request.urlopen(spec['metadata_url'], timeout=120) as response, archive.open('wb') as stream:
        while True:
            block = response.read(8 << 20)
            if not block: break
            stream.write(block)
    assert digest(archive, 'sha1') == spec['metadata_sha1']
    clocks = spec['clocks']; totals = {}; ids = set(); invalid = {}; n_valid = 0
    for shift in [-44100, 0, 44100]:
        for name in clocks:
            for bucket in ['ALL', '(0,30]', '(30,60]', '(60,180]', '(180,300]', '(300,inf)']:
                totals[(shift, name, bucket)] = dict(n=0, affected=0, original_calls=0, required_calls=0, extra_calls=0)
    with zipfile.ZipFile(archive) as z:
        content = z.read('fma_metadata/tracks.csv')
    reader = csv.reader(io.StringIO(content.decode('utf-8-sig')))
    header1, header2 = next(reader), next(reader)
    column = next(i for i, pair in enumerate(zip(header1, header2)) if pair == ('track', 'duration'))
    with (out/'duration-census.csv').open('w', newline='') as stream:
        writer = csv.writer(stream); writer.writerow(['track_id', 'duration_seconds', 'frames', 'clock', 'original_calls', 'required_calls', 'extra_calls'])
        for row in reader:
            if not row or row[0] == 'track_id': continue
            sid = row[0]; assert sid and sid not in ids; ids.add(sid)
            try:
                duration = Decimal(row[column])
                if not duration.is_finite() or duration <= 0: raise InvalidOperation
                frames = int((duration * 44100).to_integral_value(rounding=ROUND_HALF_UP))
                if frames <= 0: raise InvalidOperation
            except (InvalidOperation, ValueError):
                invalid[sid] = row[column]; continue
            n_valid += 1
            bucket = ('(0,30]' if duration <= 30 else '(30,60]' if duration <= 60 else
                '(60,180]' if duration <= 180 else '(180,300]' if duration <= 300 else '(300,inf)')
            for shift in [-44100, 0, 44100]:
                for name, clock in clocks.items():
                    original, required, extra = counts(max(1, frames + shift), clock['chunk'], clock['stride'])
                    assert original >= required >= 1 and extra >= 0
                    if shift == 0: writer.writerow([sid, str(duration), frames, name, original, required, extra])
                    for group in ['ALL', bucket]:
                        table = totals[(shift, name, group)]
                        for key, value in [('n', 1), ('affected', int(extra > 0)), ('original_calls', original), ('required_calls', required), ('extra_calls', extra)]: table[key] += value
    assert len(ids) == 106574, 'Unexpected catalog coverage; preserve evidence and diagnose'
    tables = []
    for (shift, name, bucket), values in totals.items():
        tables.append(dict(shift_frames=shift, clock=name, bucket=bucket, **values,
            affected_fraction=values['affected']/values['n'] if values['n'] else None,
            extra_call_fraction=values['extra_calls']/values['original_calls'] if values['original_calls'] else None))
    result = dict(status='COMPLETE_H2_GEOMETRY', study='H2', phase='geometry',
        utc=datetime.now(timezone.utc).isoformat(), source_hashes=spec['source_hashes'],
        prereg_sha256=spec['prereg_sha256'], source_ids=[], n_sources=0,
        metadata_url=spec['metadata_url'], metadata_sha1=spec['metadata_sha1'],
        archive_sha256=digest(archive), tracks_csv_sha256=hashlib.sha256(content).hexdigest(),
        catalog_n=len(ids), valid_n=n_valid, invalid=invalid, clocks=clocks, tables=tables,
        source_rows_sha256=digest(out/'duration-census.csv'), model_calls=0, metric_calls=0,
        bootstrap_calls=0, audio_accessed=False, official_test_accessed=False,
        overall_h2_verdict='INCOMPLETE_H2_Q_NOT_RUN',
        limitations=['FMA catalog, not representative of all music', 'Metadata duration is not exact sample count',
            'Plus/minus one second is sensitivity, not uncertainty bounds', 'Geometric redundancy is not quality gain or measured speedup'],
        wall_s=time.perf_counter()-started)
    (out/'result.json').write_text(json.dumps(result, indent=2, allow_nan=False)+'\n')
    print('COMPLETE_H2_GEOMETRY', n_valid, flush=True)


if __name__ == '__main__': raise RuntimeError('Use committed Kaggle package')
