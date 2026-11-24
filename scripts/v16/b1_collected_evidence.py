"""Verify collected numbers against durable evaluation receipts, without models.

Official data is gated before table, waveform or runtime reads. The generated
fixture path never accepts official identities. Hashes establish provenance
continuity, not scientific validity or independent execution attestation.
"""
import hashlib
import json
import math
from pathlib import Path

from common import artifact, read, stop

BRANCHES = ('input', 'vae', 'sonicmaster', 'blend_0p5', 'blend_alpha_0p1',
            'vrg_residual_0p25', 'vrg_residual_1', 'B1-0', 'B1-C')


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':'),
                                    allow_nan=False).encode()).hexdigest()


class EvidenceReader:
    """One verification per distinct path per traversal; reject conflicting pins."""
    def __init__(self):
        self.pins = {}
        self.documents = {}

    def verify(self, pin):
        stop()
        path = Path(pin['path'])
        if (set(pin) != {'path', 'sha256'} or path.is_absolute() or '..' in path.parts
                or path.is_symlink() or not path.resolve().is_relative_to(Path.cwd().resolve())):
            raise ValueError('Portable regular evidence path required')
        old = self.pins.get(str(path))
        if old is not None and old != pin:
            raise ValueError('Conflicting evidence hashes for one path')
        if old is None:
            if artifact(path) != pin:
                raise ValueError('Collected evidence hash differs: ' + str(path))
            self.pins[str(path)] = dict(pin)
        return path

    def document(self, pin):
        path = self.verify(pin)
        if str(path) not in self.documents:
            raw = path.read_bytes()
            if hashlib.sha256(raw).hexdigest() != pin['sha256']:
                raise ValueError('Evidence changed during JSON read')
            self.documents[str(path)] = json.loads(raw)
        return self.documents[str(path)]


def verify_metric_input(reader, recorded, expected):
    """A content-addressed invocation may reuse identical bytes at another path."""
    if recorded is None or expected is None:
        if recorded != expected:
            raise ValueError('Metric reference presence differs')
        return
    if recorded['sha256'] != expected['sha256']:
        raise ValueError('Metric input content differs')
    # Verify both physical files and retain their distinct provenance pins.
    reader.verify(recorded)
    reader.verify(expected)


def verify_collection(directory, score_directory, render_directory, *, scope, reader=None):
    """Verify a completed campaign and reconstruct its exact flattened tables.

No evaluator, renderer, model loader, source alias or gate argument is accepted.
The official wrapper additionally binds these directories to its controller.
"""
    stop()
    if scope == 'official_test':
        from b1_authorized_protocol import require_execution_gates
        require_execution_gates()
    elif scope != 'synthetic':
        raise ValueError('Explicit fixed-test or generated-fixture scope required')
    reader = reader or EvidenceReader()
    directory, score_directory, render_directory = map(Path,
        (directory, score_directory, render_directory))
    def doc(path):
        return reader.document(artifact(path))
    campaign = doc(directory / 'binding.json')
    scorer = doc(score_directory / 'binding.json')
    renderer = doc(render_directory / 'binding.json')
    tables = doc(directory / 'tables.json')
    if any(x['scope'] != scope for x in (campaign, scorer, renderer, tables)):
        raise ValueError('Mixed collection scopes')
    rows = renderer['manifest']
    ids = [r['sample_id'] for r in rows]
    if not ids or len(set(ids)) != len(ids):
        raise ValueError('Unique original sample identities required')
    if scope == 'synthetic' and any(not r['sample_id'].startswith('synthetic-') or
            not r['source_id'].startswith('synthetic-') or r['scope'] != scope for r in rows):
        raise ValueError('Generated identities only; no official aliases')
    if (campaign['manifest_sha256'] != digest(rows) or
            campaign['renderer_sha256'] != digest(renderer) or
            campaign['scorer_sha256'] != digest(scorer) or
            tables['campaign_binding_sha256'] != digest(campaign) or
            tables['manifest'] != rows or tables['samples'] != len(rows) or
            tables['sources'] != len({r['source_id'] for r in rows}) or
            scorer['support_frames'] != renderer['support_frames']):
        raise ValueError('Collection identity, count or runtime binding differs')
    reader.verify(campaign['implementation'])
    for runtime in (renderer, scorer):
        for path, value in runtime['sources'].items():
            reader.verify(dict(path=path, sha256=value))
    for coverage in (scorer['pq'], scorer['clap']):
        for value in coverage.values():
            for pin in value if isinstance(value, list) else [value]:
                if isinstance(pin, dict) and set(pin) == {'path', 'sha256'}:
                    reader.verify(pin)
    expected = {digest(sid) + '.json' for sid in ids}
    for root in (directory, score_directory, render_directory):
        if {p.name for p in (root / 'samples').glob('*.json')} != expected:
            raise ValueError('Missing or extra durable sample record')
    flattened = dict(scores=[], embeddings=[], receipts=[])
    for row in rows:
        stop()
        sid = row['sample_id']
        record = doc(directory / 'samples' / (digest(sid) + '.json'))
        expected_path = str(score_directory / 'samples' / (digest(sid) + '.json'))
        if (record['sample_id'] != sid or record['source_id'] != row['source_id'] or
                record['binding_sha256'] != digest(campaign) or
                record['sample']['path'] != expected_path):
            raise ValueError('Campaign sample association differs')
        sample = reader.document(record['sample'])
        render = doc(render_directory / 'samples' / (digest(sid) + '.json'))
        if (sample['sample_id'] != sid or sample['source_id'] != row['source_id'] or
                sample['scope'] != scope or sample['runtime_sha256'] != digest(scorer) or
                sample['render_binding_sha256'] != digest(renderer) or
                render['sample_id'] != sid or render['source_id'] != row['source_id'] or
                render['scope'] != scope or render['binding_sha256'] != digest(renderer) or
                render['common_frames'] != renderer['support_frames']):
            raise ValueError('Sample render/scorer provenance differs')
        receipt_by_branch = {r['branch']: r for r in sample['receipts']}
        if (len(sample['receipts']) != 10 or
                set(receipt_by_branch) != set(BRANCHES) | {'clean'} or
                set(render['branches']) != set(BRANCHES) | {'clean'}):
            raise ValueError('Ten distinct branch lineages required')
        clean = render['branches']['clean']['audio']
        for branch, desc in row['audio'].items():
            original = dict(path=desc['path'], sha256=desc['sha256'])
            reader.verify(original)
            saved = render['branches'][branch]
            if desc['original_frames'] == renderer['support_frames']:
                if saved['audio'] != original or saved['baseline_reused'] is not True:
                    raise ValueError('Exact-support baseline is not the original PCM')
            else:
                spec = dict(source_sha256=desc['sha256'], support_frames=renderer['support_frames'],
                    sample_rate=44100, channels=2, subtype='PCM_16',
                    exporter=renderer['sources']['scripts/v16/b1_execution.py'])
                path = render_directory / 'references' / digest(spec) / 'result.json'
                if saved != doc(path) or saved['specification'] != spec or saved['baseline_reused']:
                    raise ValueError('Common-prefix baseline association differs')
        for branch in set(BRANCHES) - set(row['audio']):
            saved = render['branches'][branch]
            spec = dict(branch=branch, inputs={b: row['audio'][b]['sha256']
                for b in ('input', 'vae', 'sonicmaster')}, support_frames=renderer['support_frames'],
                stft=renderer['stft'], sources=renderer['sources'])
            if (saved['specification'] != spec or saved != doc(render_directory / 'renders' / digest(spec) / 'result.json')
                    or saved['clean_used_in_transform'] or saved['alignment_applied']):
                raise ValueError('Fixed-transform specification differs')
            floats = reader.document(saved['float_receipt'])
            reader.verify(floats['archive'])
        expected_scores, expected_vectors = [], []
        for branch in (*BRANCHES, 'clean'):
            receipt = receipt_by_branch[branch]
            audio = render['branches'][branch]['audio']
            reader.verify(audio)
            if receipt['sample_id'] != sid or (branch != 'clean' and receipt['audio'] != audio):
                raise ValueError('Branch audio association differs')
            values = {}
            kinds = ('embedding',) if branch == 'clean' else ('scalar', 'supplementary', 'embedding')
            for kind in kinds:
                pin = receipt[kind]
                result = reader.document(pin)
                expected_kind = 'scalar_pq' if kind == 'scalar' else kind
                attrs = row['attributes'] if kind == 'scalar' else []
                ref = None if kind == 'embedding' else clean
                request = dict(kind=expected_kind, audio_sha256=audio['sha256'],
                    clean_sha256=None if ref is None else ref['sha256'],
                    attributes=attrs, runtime_sha256=digest(scorer))
                expected_result_path = score_directory / expected_kind / digest(request) / 'result.json'
                seal = doc(expected_result_path.with_name('complete.json'))
                if (pin['path'] != str(expected_result_path) or result['request'] != request or
                        seal != dict(result_sha256=pin['sha256'])):
                    raise ValueError('Metric invocation association or completion differs')
                verify_metric_input(reader, result['audio'], audio)
                verify_metric_input(reader, result['clean'], ref)
                value = result['value']
                if kind == 'embedding':
                    if len(value) != 512 or any(type(v) not in (int, float) or not math.isfinite(v) for v in value):
                        raise ValueError('512 finite CLAP values required')
                    expected_vectors.append(dict(sample_id=sid, source_id=row['source_id'],
                                                 branch=branch, embedding=value))
                elif kind == 'scalar':
                    if set(value['attributes']) != set(row['attributes']):
                        raise ValueError('Metric target labels differ')
                    values.update({k: value[k] for k in ('ssim', 'pq', 'kl_x1000')})
                    values.update(value['attributes'])
                else:
                    if set(value) != {'mr_stft', 'lsd'}:
                        raise ValueError('Supplementary metric set differs')
                    values.update(value)
            if any(type(v) not in (int, float) or not math.isfinite(v) for v in values.values()):
                raise ValueError('Finite numerical scores required')
            expected_scores.extend(dict(sample_id=sid, branch=branch, metric=k, value=v)
                                   for k, v in sorted(values.items()))
        if sample['scores'] != expected_scores or sample['embeddings'] != expected_vectors:
            raise ValueError('Collected values do not equal completed evaluation receipts')
        for key in flattened:
            flattened[key].extend(sample[key])
    if any(tables[key] != values for key, values in flattened.items()):
        raise ValueError('Flattened campaign table differs from durable samples')
    return tables, dict(scope=scope, samples=len(rows),
        sources=len({r['source_id'] for r in rows}), verified_artifacts=list(reader.pins.values()),
        scorer_sha256=digest(scorer), renderer_sha256=digest(renderer),
        campaign_sha256=digest(campaign), new_metric_calls=0, new_model_calls=0,
        limitation='Receipt/value consistency only; scientific gates are independent.')
