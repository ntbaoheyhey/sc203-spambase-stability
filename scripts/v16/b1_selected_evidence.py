"""Verify frozen-test scores against immutable render and metric receipts.

Only metadata/hashes are read here. No scoring, model loading or selection.
Identical canonical fixed scores may be reused by their complete request hash.
"""
import math
from pathlib import Path

from common import artifact
from b1_collected_evidence import EvidenceReader, digest


def request(kind, audio, clean, attributes, scorer):
    if kind not in ('scalar_pq', 'supplementary', 'embedding'):
        raise ValueError('Unknown score family')
    if kind != 'embedding' and clean is None:
        raise ValueError('Metric reference required')
    return dict(kind=kind, audio_sha256=audio['sha256'],
        clean_sha256=clean['sha256'] if kind != 'embedding' else None,
        attributes=list(attributes) if kind == 'scalar_pq' else [],
        runtime_sha256=digest(scorer))


def metric_value(pin, expected, directories, *, reader=None):
    reader = reader or EvidenceReader()
    paths = {str(Path(p)/expected['kind']/digest(expected)/'result.json') for p in directories}
    if pin['path'] not in paths:
        raise ValueError('Metric receipt is outside its canonical request cache')
    value = reader.document(pin)
    seal = reader.document(artifact(Path(pin['path']).with_name('complete.json')))
    if value['request'] != expected or seal != dict(result_sha256=pin['sha256']):
        raise ValueError('Metric request or completion differs')
    if value['audio']['sha256'] != expected['audio_sha256']:
        raise ValueError('Metric audio differs')
    reader.verify(value['audio'])
    if expected['clean_sha256'] is None:
        if value['clean'] is not None:
            raise ValueError('An embedding cannot acquire a reference')
    else:
        if value['clean']['sha256'] != expected['clean_sha256']:
            raise ValueError('Metric reference differs')
        reader.verify(value['clean'])
    return value['value']


def reuse_fixed(kind, audio, clean, attributes, scorer, fixed_directory):
    expected = request(kind, audio, clean, attributes, scorer)
    path = Path(fixed_directory)/kind/digest(expected)/'result.json'
    if not path.exists():
        if (path.parent/'intent.json').exists():
            raise RuntimeError('Ambiguous fixed score cannot be repeated as selected scoring')
        return None
    reader = EvidenceReader()
    reader.verify(audio)
    if clean is not None:
        reader.verify(clean)
    pin = artifact(path)
    return metric_value(pin, expected, [fixed_directory], reader=reader), pin, False


def verify_sample(saved, row, freeze, scorer, render_path, score_directories, clean, *, reader=None):
    reader = reader or EvidenceReader()
    if (saved['sample_id'] != row['sample_id'] or saved['source_id'] != row['source_id'] or
            saved['sample_sha256'] != digest(row) or saved['freeze'] != freeze or
            len(saved['evidence']) != 4):
        raise ValueError('Selected sample or freeze identity differs')
    scalar_pin, extra_pin, vector_pin, render_pin = saved['evidence']
    if render_pin['path'] != str(render_path):
        raise ValueError('Selected render path differs')
    rendered = reader.document(render_pin)
    spec = dict(freeze=freeze, inputs={k:row['audio'][k]['sha256']
        for k in ('input','vae','sonicmaster')}, sample_id=row['sample_id'], attributes=row['attributes'])
    if rendered['specification'] != spec or rendered['clean'] != clean:
        raise ValueError('Selected render or reference differs from original test identity')
    for key in ('audio','clean'):
        reader.verify(rendered[key])
    floats = reader.document(rendered['floats'])
    reader.verify(floats['archive'])
    audio = rendered['audio']
    scalar = metric_value(scalar_pin, request('scalar_pq', audio, clean, row['attributes'], scorer),
        score_directories, reader=reader)
    extra = metric_value(extra_pin, request('supplementary', audio, clean, [], scorer),
        score_directories, reader=reader)
    vector = metric_value(vector_pin, request('embedding', audio, None, [], scorer),
        score_directories, reader=reader)
    if set(scalar['attributes']) != set(row['attributes']) or set(extra) != {'mr_stft','lsd'}:
        raise ValueError('Selected metric inventory differs')
    scores = {k:scalar[k] for k in ('ssim','pq','kl_x1000')}
    scores.update(scalar['attributes']); scores.update(extra)
    values = [*scores.values(), *vector]
    if (len(vector) != 512 or
            any(type(v) not in (float,int) or not math.isfinite(v) for v in values) or
            saved['scores'] != scores or saved['embedding'] != vector):
        raise ValueError('Selected values differ from completed metric receipts')
    return rendered
