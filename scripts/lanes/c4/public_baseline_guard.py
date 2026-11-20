"""Prospective public baseline authority; never admits C2 cohorts or test data."""
import hashlib
import json
from pathlib import Path


PUBLIC_BASELINE_AUTHORITY = dict(
    phase='public-reproduction-baseline', official_split='validation',
    purpose='E3 fixed released BSRNN vocal DT0 partial reproduction',
    dataset_repo='yongyizang/MSRBench',
    dataset_revision='1b7087548d99cda8cec39be8525532bf67cce2af',
    archive='Vocals.zip', archive_bytes=3398309544,
    archive_sha256='3127ab0cb665a95dce7de35b945b40cec36d23c1ff66f764c55f148d4795ff85',
    selection='all250-vocals-DT0-and-targets', source_count=250,
    source_commit='70b715d9f543993d458a6f5fa1600c8b9b2b1c35',
    checkpoint_sha256='7206d45c657f02b10becfa1f0d5626636793a5529ece5dcd23e89b383a4c1e6c',
    config_sha256='de3dc7f8ae3f70f3619e29ba7743d805a171f4edfe2e4e2b6b7f61baa628d2ce',
    seed=0, export='FLAC-PCM16-author-default',
    c2_dependent=False, quality_selection=False, training_steps=0)

SISNR_BOUND_SOURCES = [
    'src/lanes/c4/eval/sisnr.py', 'src/lanes/c4/eval/sisnr_pin.json',
    'src/lanes/c4/eval/msr.py', 'scripts/lanes/c4/sisnr_test_worker.py',
    'src/lanes/c4/eval/c1_runtime.py', 'src/lanes/c4/eval/c1_sources.json',
    *['src/lanes/c4/eval/vendor/torchmetrics/'+name
      for name in ['snr.py','sdr.py','checks.py','LICENSE']]]


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def bound_input(root, manifest, path, expected):
    path = Path(path)
    require(not path.is_absolute() and '..' not in path.parts
            and path.as_posix().startswith(('outputs/lanes/c4/','docs/lanes/c4/')),
            'Public baseline requires an in-lane bound input')
    require(any(p['ref'] == path.as_posix() and p['sha256'] == expected
                for p in manifest.get('inputs', [])), 'Public baseline input pin missing')
    require(sha(root/path) == expected, 'Public baseline bound input changed')
    return root/path


def verified_result(root, manifest, field, phase, status):
    pin = manifest.get(field, {})
    proof_path = Path(pin.get('path', ''))
    require(proof_path.parent == Path('outputs/lanes/c4/provenance'), 'Missing public baseline proof')
    proof = json.loads(bound_input(root, manifest, proof_path, pin.get('sha256')).read_text())
    require(proof.get('all_pass') is True and proof.get('private_verified') is True
            and proof.get('phase') == phase and type(proof.get('version')) is int and proof['version'] >= 1,
            'Public baseline needs verified private remote evidence')
    result = json.loads(bound_input(root, manifest, proof['result_path'], proof['result_sha256']).read_text())
    require(result.get('status') == status and result.get('all_pass') is True
            and result.get('source_hashes') == proof['source_hashes'],
            'Wrong or incomplete public baseline prerequisite')
    return proof, result


def validate_public_baseline(root, manifest):
    from guards import PUBLIC_INTAKE_AUTHORITY
    require(manifest.get('authority') == PUBLIC_BASELINE_AUTHORITY,
            'Public baseline authority must match the fixed validation protocol')
    intake_proof, intake = verified_result(root, manifest, 'intake_proof',
        'public-reproduction-intake', 'COMPLETE_C4_PUBLIC_INTAKE')
    require(intake['source_count'] == intake['target_count'] == 250
            and intake['mixture_count'] == 3250 and intake['selected_members'] == 500,
            'Full250 DT0 archive population required')
    require(intake['authority'] == PUBLIC_INTAKE_AUTHORITY and intake.get('c2_dependent') is False
            and intake.get('scientific_admission') is False, 'Wrong public archive authority')
    require(intake['archive']['sha256'] == PUBLIC_BASELINE_AUTHORITY['archive_sha256']
            and intake['archive']['bytes'] == PUBLIC_BASELINE_AUTHORITY['archive_bytes'], 'Wrong public archive')
    require(intake['selection_before_outcomes'] is True
            and all(intake[k] == 0 for k in ['waveform_decode_calls','model_calls','metric_calls','training_steps']),
            'Public cohort must precede waveform outcomes')
    cohort_path = Path(intake_proof['result_path']).with_name('cohort.json')
    cohort = json.loads(bound_input(root, manifest, cohort_path, intake['cohort_sha256']).read_text())
    ids = cohort['source_ids']
    require(len(ids) == 250 and ids == sorted(set(ids)) and len(cohort['records']) == 250
            and ids == [r['source_id'] for r in cohort['records']], 'Incomplete or reordered public cohort')
    require(cohort['selection_before_outcomes'] is True and cohort['official_split'] == 'validation'
            and cohort['archive_sha256'] == PUBLIC_BASELINE_AUTHORITY['archive_sha256'], 'Invalid public cohort')
    require(all(r['official_split'] == 'validation' and r['condition'] == 'DT0'
                for r in cohort['records']), 'Public baseline cannot select another condition')
    require(manifest.get('intake') == dict(kernel_ref=intake_proof['kernel_ref'], version=intake_proof['version'],
            result_sha256=intake_proof['result_sha256'], cohort_sha256=intake['cohort_sha256']),
            'Packaged public intake binding must match its verified receipt')
    proof, tested = verified_result(root, manifest, 'sisnr_proof', 'guard-test', 'COMPLETE_C4_SISNR_TESTS')
    require(tested['tests'] == 6 and len(tested['controls']) == 6 and all(tested['controls'].values())
            and tested['public_waveform_reads'] == tested['model_calls'] == 0,
            'SI-SNR controls must precede public outcomes')
    for name in SISNR_BOUND_SOURCES:
        require(proof['source_hashes'].get(name) == sha(root/name), 'SI-SNR proof does not cover current source')
    protocol = Path('docs/lanes/c4/PUBLIC_BSR_PROTOCOL.md')
    bound_input(root, manifest, protocol, sha(root/protocol))
    return True


def validate_public_baseline_mounts(metadata, manifest):
    require(metadata.get('is_private') is True and metadata.get('enable_gpu') is True
            and metadata.get('enable_internet') is True, 'Wrong public baseline runtime')
    require(metadata.get('kernel_sources') == [manifest['intake']['kernel_ref']]
            and metadata.get('dataset_sources') == ['lquangnhtt/sc203-v21-pinned-metric-wheels-20261110'],
            'Public baseline may mount only its verified archive and pinned runtime wheels')
