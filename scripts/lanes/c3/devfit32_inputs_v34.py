"""Read only scalar results and identity metadata from C3 DEV_FIT score jobs."""
import hashlib
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / 'outputs/lanes/c3'
FAST = ('mel_ssim', 'mmsnr', 'lsd', 'kl')
METRICS = (*FAST, 'pq', 'visqol', 'vocal_mmsnr_htdemucs')
BASE = ['C', 'X', 'Cv_FLOAT', 'C_ORACLE_ROUNDTRIP', 'S', *[f'BLEND_{i:02}' for i in range(1, 10)], 'M1', 'POST']
ORACLE = [f'IAD_ORACLE_w{i:04}' for i in (250, 500, 750, 1000)] + ['DFT0_ORACLE']
E3_VISQOL_REF = 'vanthinhh/sc203-c3-v34-e3-visqol-clap32-r1'
E3_VISQOL_PLAN = 'c1c74ebbf7de511f514beec65174b00d50e9bef359350fa2bc9c7ba6dd1969bf'


def e3_visqol_rows(lines, manifest, members, split_lock):
    """Read the scalar pass flushed before the original E3 worker reached CLAP."""
    strengths = {f'IAD_SONIC_w{w:04d}' for w in (0,250,500,750,1000)}
    target = len(members) * len(strengths)
    if (manifest['status'] != 'PARTIAL' or manifest['plan_id'] != E3_VISQOL_PLAN
            or manifest['split_lock'] != split_lock or manifest['requested'] != 2*target):
        raise ValueError('Unexpected E3 ViSQOL checkpoint')
    values = {}
    for line in lines:
        row = json.loads(line)
        key, arm = row['row_id'], row['arm']
        if (set(row) != {'row_id','source_id','arm','plan_id','component','values'}
                or key not in members or row['source_id'] != members[key]['source_id'] or arm not in strengths
                or row['plan_id'] != E3_VISQOL_PLAN or row['component'] != 'visqol'
                or set(row['values']) != {'visqol'} or (key,arm) in values):
            raise ValueError('Unexpected or repeated E3 ViSQOL row')
        value = row['values']['visqol']
        if value is not None and not math.isfinite(value):
            raise ValueError('Nonfinite E3 ViSQOL score')
        values[key,arm] = value
    if not manifest['complete'] <= len(values) <= target:
        raise ValueError('Flushed E3 ViSQOL rows disagree with the progress checkpoint')
    return [[key,arm,v] for (key,arm),v in values.items() if v is not None]


def prior_reference_clap():
    """Map earlier E2 vectors to input file digests. Vectors stay on Kaggle."""
    groups, clean_pins = {}, {}
    for job, folder in [('reference28-full-r3', 'c3-v33-devfit-scores'), ('clean-clap-r1', 'c3-v33-clean-clap')]:
        job_dir = OUT/'jobs'/('c3-v33-'+job)
        ref = json.loads((job_dir/'manifest.json').read_text())['kernel_ref']
        relative = folder + '/result.json'
        body = json.loads((job_dir/'collected'/relative).read_text())
        assert body['status'] == 'COMPLETE'
        bindings = []
        for row in body['rows']:
            key, sid = row['row_id'], row['source_id']
            assert row['score_support'] == [0, 1320960]
            if 'arm' in row:
                arm = row['arm']
                assert arm in ('X', 'S', 'Cv_FLOAT') and len(row['clap_embedding']) == 512
                bindings.append([key, arm, key, row['audio_pins'][arm]['sha256']])
                clean = (sid, row['audio_pins']['C']['sha256'])
                assert clean_pins.setdefault(key, clean) == clean
            else:
                digest = row['clean_pin']['sha256']
                assert len(row['embedding']) == 512
                bindings.extend([k,'C',key,digest] for k,pin in clean_pins.items() if pin == (sid,digest))
        groups[ref] = dict(path=relative, bindings=bindings)
    return groups


def cohort():
    folder = OUT / 'splits_v33'
    lock = hashlib.sha256((folder / 'lock.json').read_bytes()).hexdigest()
    if lock != '6ad25f1cb7d886edb7010421208c6a81cb4cdd92bb7aa6b7bfc6f63e1308f571':
        raise ValueError('Unexpected DEV_FIT split')
    rows = [json.loads(line) for line in (folder / 'DEV_FIT_rows.jsonl').read_text().splitlines()[:224]]
    by_id = {r['row_id']: {k: r[k] for k in ('source_id', 'types', 'groups', 'vocal_label', 'hidden_clipping')} for r in rows}
    sources = {r['source_id'] for r in rows}
    assert len(by_id) == 224 and len(sources) == 32
    assert all(sum(r['source_id'] == s for r in rows) == 7 for s in sources)
    assert all(r['split'] == 'DEV_FIT' and r['inner_split'] == 'train' for r in rows)
    return lock, by_id


def score_files():
    root = OUT / 'jobs'
    fast = ['blend-m1-fast-r1', *[f'blend-m1-p{i:03}-fast-r1' for i in range(2, 9)],
            'reference28-fast-r1', 'score-fast-r1', *[f'post-p{i:03}-fast-r1' for i in range(1, 5)],
            'iad-e2-fast-r1', 'dft0-e2-fast-r1']
    full = ['reference28-full-r3', 'blend-m1-full-s0-r1', 'blend-m1-full-s1-r1']
    for job in fast + full:
        yield root / ('c3-v33-' + job) / 'collected/c3-v33-devfit-scores/result.json'
    joined = root / 'c3-v33-e2-full-vocal-r1/collected/c3-v33-full-vocal'
    yield joined / 'main/c3-v33-devfit-scores/result.json'
    yield root / 'c3-v33-reference28-vocal-r2/collected/c3-v33-vocal/result.json'
    yield joined / 'vocal/c3-v33-vocal/result.json'


def scalars(row):
    if 'mel_ssim' in row:
        yield 'mel_ssim', row['mel_ssim']
        yield 'mmsnr', row['mmsnr']['value']
        yield 'lsd', row['lsd']['value']
        yield 'kl', row['kl']
        yield 'pq', (row.get('audiobox') or {}).get('PQ')
        yield 'visqol', (row.get('visqol') or {}).get('value')
        for kind, score in row['attributes']['metrics'].items():
            for name, val in score['values'].items():
                if name.endswith('abs_error_after'):
                    yield f'attr.{kind}.{name}', val
    yield 'vocal_mmsnr_htdemucs', (row.get('vocal', {}).get('mmsnr') or {}).get('value')


def load_scores(extra_files=()):
    lock, metadata = cohort()
    scores, clean_by_hash, clean_hash = {}, {}, {}
    original_post, saved_post = {}, {}
    for path in (*score_files(), *extra_files):
        data = json.loads(path.read_text())
        assert data['split_lock_sha256'] == lock and data['status'] == 'COMPLETE', path
        for row in data['rows']:
            key, arm = row['row_id'], row['arm']
            if key not in metadata or row['source_id'] != metadata[key]['source_id']:
                raise ValueError(f'Unexpected DEV_FIT member {key}')
            assert row['score_support'] == [0, 1320960] and row['split'] == 'DEV_FIT'
            assert row.get('alignment', 'raw') == 'raw' and not row.get('gain_fit')
            clean = row['audio_pins']['C']['pcm_float32_sha256']
            assert clean_hash.setdefault(key, clean) == clean
            if arm == 'POST':
                identity = (row['audio_pins'][arm]['sha256'], row['audio_pins']['C']['sha256'])
                assert original_post.setdefault(key, identity) == identity
            record = scores.setdefault((key, arm), {})
            for metric, value in scalars(row):
                if value is None or (metric == 'vocal_mmsnr_htdemucs' and metadata[key]['vocal_label'] != 'vocal'):
                    continue
                if not math.isfinite(value):
                    raise ValueError(f'Nonfinite {key} {arm} {metric}')
                # Fast is loaded first. Full supplies the extra metrics only.
                record.setdefault(metric, value)
                if arm == 'C' and metric in METRICS:
                    clean_by_hash.setdefault(clean, {}).setdefault(metric, value)
    for key, clean in clean_hash.items():
        scores.setdefault((key, 'C'), {}).update(clean_by_hash.get(clean, {}))
    # The reference job completed its entire PQ and fast passes before ViSQOL setup failed.
    checkpoints = (
        ('sc203-c3-v34-reference32-r1', ('pq','fast'), 1204),
        ('sc203-c3-v34-reference-visqol-resume-r1', ('visqol',), 812),
    )
    for name, components, expected_count in checkpoints:
        checkpoint = OUT/'devfit32_v34'/name/'scores.jsonl'
        if not checkpoint.is_file():
            continue
        seen = set()
        plan_id = None
        if components == ('visqol',):
            result = json.loads(checkpoint.with_name('result.json').read_text())
            assert result['status'] == 'COMPLETE' and result['complete'] == result['requested'] == expected_count
            assert result['split_lock'] == lock and result['run_components'] == ['visqol']
            plan_id = result['plan_id']
        with checkpoint.open() as fp:
            for line in fp:
                row = json.loads(line)
                key, arm, component = row['row_id'], row['arm'], row['component']
                assert key in metadata and row['source_id'] == metadata[key]['source_id']
                assert arm in ('C','X','S','Cv_FLOAT') and component in components
                if component == 'visqol':
                    assert set(row['values']) == {'visqol'} and row['values']['visqol'] is not None
                if (key,arm,component) in seen:
                    raise ValueError('Repeated reference checkpoint row')
                seen.add((key,arm,component))
                if plan_id is None: plan_id = row['plan_id']
                assert row['plan_id'] == plan_id
                output = scores.setdefault((key,arm),{})
                for name, value in row['values'].items():
                    if value is not None:
                        assert math.isfinite(value)
                        output.setdefault(name,value)
        assert len(seen) == expected_count
    for path in sorted((OUT/'devfit32_v34').glob('sc203-c3-v34-post4-*/result.json')):
        batch = json.loads(path.read_text())
        if 'post_scores' not in batch:
            continue
        assert batch['split_lock'] == lock and batch['panel'] == 'POST_DEV_FIT_E2_4'
        assert sum(len(r['values']) for r in batch['post_scores'].values()) == batch['complete']
        for key, row in batch['post_scores'].items():
            pins = (row['candidate_sha256'], row['clean_sha256'])
            assert row['source_id'] == metadata[key]['source_id'] and pins == original_post[key]
            saved_post[key] = pins
            for m, val in row['values'].items():
                assert m in ('pq','visqol') and math.isfinite(val)
                if scores[key,'POST'].setdefault(m, val) != val:
                    raise ValueError('Conflicting saved POST score for '+key+' '+m)
    assert set(clean_hash) == set(metadata)
    return dict(lock=lock, rows=metadata, baseline=BASE, expected=BASE+ORACLE,
                data=[[key, arm, vals] for (key, arm), vals in sorted(scores.items())],
                metrics=METRICS, post_pins=saved_post)
