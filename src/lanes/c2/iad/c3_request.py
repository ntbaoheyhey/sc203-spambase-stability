"""Metadata transport to C3's pinned DEV_FIT API; no metric implementation."""
from hashlib import sha256
import json
from pathlib import Path, PurePosixPath

C3_SCORER_PIN = 'aa1b21ce3106d75e6d771af9cf671dc9d2008ecc'
API = 'c3-v33-devfit-v1.1'


def digest(path):
    return sha256(Path(path).read_bytes()).hexdigest()


def relative_path(value):
    path = PurePosixPath(value)
    if not path.parts or path.is_absolute() or '..' in path.parts:
        raise ValueError('C3 transport paths must stay inside a mounted artifact')
    return path.as_posix()


def load_membership(path, expected_sha256):
    if digest(path) != expected_sha256:
        raise ValueError('Canonical DEV_FIT metadata SHA256 mismatch')
    rows = [json.loads(line) for line in Path(path).read_text().splitlines() if line.strip()]
    if not rows or any(row['split'] != 'DEV_FIT' or row['inner_split'] != 'train' for row in rows):
        raise ValueError('Only canonical DEV_FIT membership may be rendered')
    result = {row['row_id']: row for row in rows}
    if len(result) != len(rows):
        raise ValueError('Duplicate canonical DEV_FIT row')
    return result


def reference_item(root, record, canonical, split_lock_sha256, prefix='c3-v33-waveforms'):
    """Bind original C/X and record bytes without reading X into a no-X decoder."""
    row_id = record['row_id']
    if Path(row_id).name != row_id or row_id in ('', '.', '..'):
        raise ValueError('Unsafe staged row ID')
    if canonical['split'] != 'DEV_FIT' or canonical['inner_split'] != 'train':
        raise ValueError('Not a DEV_FIT reference')
    if any(record.get(key) != value for key, value in canonical.items()):
        raise ValueError('Staged record differs from canonical DEV_FIT metadata')
    if (record['split_lock_sha256'] != split_lock_sha256
            or record['sample_rate'] != 44100 or record['channels'] != 2
            or record['frames'] != 1323000 or record['score_support'] != [0, 1320960]):
        raise ValueError('Staged support or split lock differs from C3 contract')
    local = Path(root)/'items'/row_id/'record.json'
    if json.loads(local.read_text()) != record:
        raise ValueError('Mounted record and released result disagree')
    files = {entry['name']: entry for entry in record['files']}
    if len(record['files']) != 2 or set(files) != {'C.flac', 'X.flac'}:
        raise ValueError('Expected exactly the original C/X FLAC records')
    arms = {}
    for role in ('C', 'X'):
        if files[role+'.flac']['sha256'] != record[role+'_flac_sha256']:
            raise ValueError('Reference FLAC hash disagrees with staging metadata')
        arms[role] = dict(path=relative_path(f'{prefix}/items/{row_id}/{role}.flac'),
                          sha256=record[role+'_flac_sha256'],
                          pcm_float32_sha256=record[role+'_pcm_float32_sha256'])
    return dict(**canonical, reference_record=dict(
        path=relative_path(f'{prefix}/items/{row_id}/record.json'), sha256=digest(local)), arms=arms)


def scoring_request(items, candidate_arms, *, split_lock_sha256, kernel_sources,
                    provenance, profile='fast'):
    if profile not in ('fast', 'full') or not items or not candidate_arms:
        raise ValueError('A nonempty explicit C3 scoring profile and arms are required')
    if len(set(candidate_arms)) != len(candidate_arms) or {'C', 'X'} & set(candidate_arms):
        raise ValueError('Candidate arm names must be unique and separate from references')
    if len({item['row_id'] for item in items}) != len(items):
        raise ValueError('Duplicate scoring item')
    if any(set(item['arms']) != {'C', 'X', *candidate_arms} for item in items):
        raise ValueError('Every requested arm must exist for every item')
    for item in items:
        if item['split'] != 'DEV_FIT' or item['inner_split'] != 'train':
            raise ValueError('C2 scoring requests cannot open protected splits')
        for pin in [item['reference_record'], *item['arms'].values()]:
            relative_path(pin['path'])
            if 'sha256' not in pin:
                raise ValueError('Every transport artifact needs a file SHA256')
            for field in ('sha256', 'pcm_float32_sha256'):
                if field in pin and (len(pin[field]) != 64 or set(pin[field]) - set('0123456789abcdef')):
                    raise ValueError('Invalid transport SHA256')
    return dict(api=API, scorer_commit=C3_SCORER_PIN,
                requested_harness_commit=C3_SCORER_PIN, split='DEV_FIT', profile=profile,
                split_lock_sha256=split_lock_sha256, candidate_arms=candidate_arms,
                kernel_sources=list(dict.fromkeys(kernel_sources)), dataset_sources=[], items=items,
                renderer_provenance=provenance, gate_eligible=False,
                scope='DEV_FIT exploration; metrics and certification remain owned by C3')
