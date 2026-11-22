"""Stage the registered SonicMaster VAL role from its frozen Parquet locators on Kaggle."""
import hashlib
import io
import json
import shutil
import time
from collections import defaultdict
from pathlib import Path


def write_manifest(path, data):
    tmp = path.with_suffix('.tmp')
    tmp.write_text(json.dumps(data, indent=2, allow_nan=False) + '\n')
    tmp.replace(path)


def main(spec, out):
    import numpy as np
    import pyarrow.parquet as pq
    import soundfile as sf
    from huggingface_hub import HfFileSystem

    root = Path.cwd().parent / 'input'
    if not root.is_dir() or root.parent.name != 'kaggle' or Path.cwd().name != 'working':
        raise RuntimeError('Selector staging requires Kaggle')
    items = {r['row_id']: r for r in spec['rows']}
    if len(items) != len(spec['rows']) or any(r['inner_split'] != 'val' for r in items.values()):
        raise ValueError('Expected distinct registered VAL rows')
    if spec['role'] == 'separator_selection' and out.name == 'selector_stage':
        expected = {f'{sid}_deg{i}' for sid in spec['source_ids'] for i in range(1, 8)}
        if (len(spec['source_ids']) != 24 or items.keys() != expected
                or any(r['vocal_label'] != 'vocal' for r in items.values())):
            raise ValueError('Expected the complete reserved selector roster')
    elif spec['role'] == 'held_out_for_design' and out.name == 'val_eval_stage':
        if (spec['evaluation_sha256'] != '62b453c08515a07e2335814fbb8b957de8bcc230275d43e95a6ddaafe4413c37'
                or {r['source_id'] for r in items.values()} != set(spec['source_ids'])
                or set(spec['source_ids']).intersection(spec['selector_source_ids'])
                or any(r['design_role'] != spec['role'] or r['focus_union'] is not True for r in items.values())):
            raise ValueError('Evaluation slice differs from the separate C1-171 FOCUS/vocal population')
    else:
        raise ValueError('Unexpected SonicMaster VAL role or destination')
    start = time.monotonic()
    out.mkdir(exist_ok=True)
    rows = {k: dict(row_id=k, source_id=r['source_id'], status='PENDING', reason='NOT_STAGED',
                    x=None, c=None) for k, r in items.items()}
    reused = set()

    def save():
        complete = [r for r in rows.values() if r['status'] == 'READY']
        write_manifest(out / 'manifest.json', dict(
            design_commit=spec['design_commit'], roster_sha256=spec['roster_sha256'], role=spec['role'],
            revision=spec['revision'], ref=spec['ref'], version=1,
            status='FINAL' if len(complete) == len(rows) else 'PARTIAL',
            n_ready=len(complete), n_sources_ready=len({r['source_id'] for r in complete}),
            n_requested=len(rows), n_reused=len(reused), wall_s=time.monotonic() - start,
            frames=spec['native_frames'], sample_rate=44100, channels=2,
            scoring_support=spec['scoring_support'], rows=list(rows.values())))

    save()
    for ref in spec['resume']:
        slug = ref.split('/')[1]
        prior, = [p for p in root.rglob(out.name + '/manifest.json') if slug in p.parts]
        manifest = json.loads(prior.read_text())
        if (manifest['roster_sha256'] != spec['roster_sha256'] or manifest['ref'] != ref
                or manifest['role'] != spec['role'] or manifest['revision'] != spec['revision']):
            raise ValueError('Selector checkpoint identity differs')
        for entry in manifest['rows']:
            if entry['status'] != 'READY':
                continue
            key = entry['row_id']
            if items[key]['source_id'] != entry['source_id']:
                raise ValueError('Selector checkpoint source differs')
            restored = dict(entry)
            for role in ('x', 'c'):
                locator = entry[role]
                rel = out / 'items' / key / (role.upper() + '.flac')
                if locator['ref'] != ref or locator['version'] != 1 or locator['path'] != rel.as_posix():
                    raise ValueError('Selector checkpoint locator differs')
                blob = (prior.parent.parent / rel).read_bytes()
                if hashlib.sha256(blob).hexdigest() != locator['sha256']:
                    raise ValueError('Selector checkpoint file differs')
                restored[role] = dict(locator, ref=spec['ref'])
                if key in reused and restored[role] != rows[key][role]:
                    raise ValueError('Conflicting completed selector row')
                if key not in reused:
                    rel.parent.mkdir(parents=True, exist_ok=True)
                    rel.write_bytes(blob)
            rows[key] = restored
            reused.add(key)
    save()
    by_file = defaultdict(list)
    for key, r in items.items():
        if key not in reused:
            by_file[r['parquet_path']].append(r)

    fs = HfFileSystem(token=False)
    last_error = None
    for name, requested in by_file.items():
        if time.monotonic() - start > spec['worker_seconds']:
            break
        if shutil.disk_usage(out).free < 2_000_000_000:
            break
        path = f'datasets/{spec["dataset"]}@{spec["revision"]}/{name}'
        try:
            with fs.open(path, 'rb') as stream:
                pf = pq.ParquetFile(stream)
                wanted = {r['row_ordinal_zero_based']: r for r in requested}
                if len(wanted) != len(requested) or min(wanted) < 0 or max(wanted) >= pf.metadata.num_rows:
                    raise ValueError('Parquet row locator differs')
                offset = 0
                for group in range(pf.num_row_groups):
                    end = offset + pf.metadata.row_group(group).num_rows
                    hits = [(i - offset, r) for i, r in wanted.items() if offset <= i < end]
                    offset = end
                    if not hits:
                        continue
                    ids = pf.read_row_group(group, columns=['id', 'meta'], use_threads=False)
                    for i, r in hits:
                        meta = ids['meta'][i].as_py()
                        if isinstance(meta, str):
                            meta = json.loads(meta)
                        if (ids['id'][i].as_py() != r['row_id'] or meta['split'] != 'val'
                                or str(meta['source_id']) != r['source_id'] or meta['vocalinstrumental'] != r['vocal_label']
                                or meta['degradations_specifics'] != r['types']
                                or any(meta.get(k) != r[k] for k in ('prompt', 'clip_start', 'clip_end',
                                                                     'hidden_clipping', 'degradation_tracking'))):
                            raise ValueError('Original row differs from the frozen selector input')
                    audio = pf.read_row_group(group, columns=list(spec['columns'].values()), use_threads=False)
                    for i, r in hits:
                        entry = rows[r['row_id']]
                        locators = {}
                        for role, col in spec['columns'].items():
                            blob = audio[col][i].as_py()
                            if isinstance(blob, dict):
                                blob = blob['bytes']
                            if not isinstance(blob, bytes) or not blob.startswith(b'fLaC'):
                                raise ValueError('Expected original FLAC bytes')
                            wave, rate = sf.read(io.BytesIO(blob), dtype='float32', always_2d=True)
                            if rate != 44100 or wave.shape != (spec['native_frames'], 2) or not np.isfinite(wave).all():
                                raise ValueError('Invalid native support')
                            target = out / 'items' / r['row_id'] / (role.upper() + '.flac')
                            target.parent.mkdir(parents=True, exist_ok=True)
                            target.write_bytes(blob)
                            locators[role] = dict(ref=spec['ref'], version=1, path=target.as_posix(),
                                                  sha256=hashlib.sha256(blob).hexdigest())
                        entry.update(locators, status='READY', reason='')
                    del audio
            save()
            print(out.name, name, sum(r['status'] == 'READY' for r in rows.values()), flush=True)
        except Exception as exc:
            status = getattr(getattr(exc, 'response', None), 'status_code', None)
            reason = f'{type(exc).__name__} HTTP {status}' if status else type(exc).__name__
            if isinstance(exc, ValueError):
                reason += ' ' + str(exc).split('http')[0][:100]
            for r in requested:
                if rows[r['row_id']]['status'] != 'READY':
                    rows[r['row_id']].update(status='ERROR', reason=reason)
            save()
            if status in (401, 403, 429) or last_error == reason:
                break
            last_error = reason
    save()
