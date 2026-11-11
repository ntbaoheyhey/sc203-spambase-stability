"""Lock complete train-dev blend ownership without reading new metric values."""
import json
import math
from pathlib import Path
import shutil
import subprocess
import sys

sys.path[:0] = ['scripts/v21', 'src']
from phase_r_step import reenter, progress, checkpoint, read, sha, utc
from sonic_panel.blend_frontier import CONTRACT

BASE = Path('outputs/v16_20261108T162135Z')
DEST = BASE/'v22/blend-ownership-v1'
INVENTORY = BASE/'v22/blend-original-metadata-cache-v1/members.json'
TIMING = BASE/'v22/blend-execution-preparation-v2/verified-original-endpoints.json'


def pin(path):
    return dict(path=str(path), sha256=sha(path))


def committed(path):
    assert subprocess.check_output(['git', 'show', 'HEAD:'+str(path)]) == Path(path).read_bytes()


def main():
    reenter()
    assert not DEST.exists(), 'Preserve original ownership plan'
    for path in (INVENTORY, TIMING):
        committed(path)
    inventory, timing = read(INVENTORY), read(TIMING)
    manifest_pin = inventory['manifest']
    committed(manifest_pin['path'])
    assert sha(manifest_pin['path']) == manifest_pin['sha256']
    manifest = read(manifest_pin['path'])
    assert manifest['role'] == 'fgd-dev' and manifest['sources'] == 64
    rows = manifest['rows']
    assert len(rows) == 448 and all(r['official_split'] == 'train' for r in rows)
    assert timing['endpoint_values_verified'] and not timing['validation_failures']
    progress('PRE-STEP v22/lock original train-dev blend owners: authority=v22 V change 2 and section 5e; duplicate check=complete original baseline metadata and absent blend ownership/bundles/submissions; account=none, GPU=0. Freeze whole-source coverage and a serial predecessor-cache chain. Use original workload timings only; no new audio, metric, method selection or model call.')
    DEST.mkdir(parents=True, exist_ok=False)
    owner_by_source = {}
    for owner in inventory['original_owners']:
        for source in owner['sources']:
            assert source not in owner_by_source
            owner_by_source[source] = owner
    assert set(owner_by_source) == {r['source_id'] for r in rows}
    # Start with an owner-local source from the verified metadata account.
    # Order is metadata-only; no quality value chooses the pilot source.
    sources = sorted(owner_by_source, key=lambda s: (owner_by_source[s]['account'] != 'lquangnhtt', s))
    pilot_owner = BASE/'v20b/baseline-score-dev-pilot/collected/fgd-baseline-scored/result.json'
    committed(pilot_owner)
    pilot = read(pilot_owner)
    assert pilot['sources'] == 1 and pilot['samples'] == 7 and pilot['wall_s'] > 0
    # The full original pilot includes all cheap/PQ/ViSQOL requests plus
    # CLAP, alignment, DSP fitting and setup. Nine times this workload,
    # doubled, bounds a one-source nine-interior-point job conservatively.
    # This is an explicit planning bound, not a measured blend runtime.
    sample_bound = math.ceil(2 * 9 * pilot['wall_s'] / 7)
    setup_bound, final_bound, session_limit = 3600, 900, 43200
    assert setup_bound + 7*sample_bound + final_bound < session_limit
    jobs = []
    for index, source in enumerate(sources, 1):
        owner = owner_by_source[source]
        selected = sorted(r['id'] for r in rows if r['source_id'] == source)
        assert len(selected) == 7
        jobs.append(dict(name=f'blend-dev-source-{index:02d}-v22', sample_ids=selected,
            source_ids=[source], source_baseline_owner=owner['name'],
            source_kernel_ref=owner['kernel_ref'], preferred_account=owner['account'],
            status='NOT_BOUND_NOT_SUBMITTED', gpu=False, session_limit_seconds=session_limit))
    assert len(jobs) == 64 and len({s for j in jobs for s in j['sample_ids']}) == 448
    plan = dict(utc=utc(), status='LOCKED_WHOLE_SOURCE_SERIAL_BLEND_OWNERS', contract=CONTRACT,
        manifest_sha256=manifest_pin['sha256'], manifest=manifest_pin,
        dispatch='SERIAL_AFTER_ALL_PREDECESSORS_COLLECTED', jobs=jobs,
        original_inventory=pin(INVENTORY), alpha_indices=list(range(1, 10)),
        sources=64, samples=448, interior_waveforms=448*9, endpoint_metric_calls=0,
        selection=False, fresh_test=False, metric_calls=0, gpu_hours=0,
        binding_requires=['original mounted metadata certification',
            'original private waveform and runtime access for the explicit account',
            'all predecessor collections and seals', 'session setup bound',
            'unchanged pinned metric runtime and code', 'no duplicate job or metric intent'])
    (DEST/'ownership.json').write_text(json.dumps(plan, indent=2)+'\n')
    envelope = dict(utc=utc(), status='PROSPECTIVE_CPU_WORKLOAD_BOUND',
        planning_only=True, measured_blend_runtime=False, pilot=pin(pilot_owner),
        pilot_seconds=pilot['wall_s'], metric_timing_inventory=pin(TIMING),
        rule='2 * 9 * entire one-source fixed-baseline worker; plus setup and finalization',
        samples=7, interior_alphas=9, sample_seconds_bound=sample_bound,
        setup_seconds_bound=setup_bound, finalization_seconds_bound=final_bound,
        session_limit_seconds=session_limit,
        total_bound_seconds=setup_bound+7*sample_bound+final_bound, gpu_hours=0,
        limitations=['Original workload envelope is conservative, not a new blend timing measurement.',
            'Verify real mounted-metadata setup and private input access before binding the pilot.',
            'Retain this first whole source in final support; never rerun its sealed scores for profiling.',
            'Use the original pilot runtime to refine later operational bounds, without selecting scores.'])
    (DEST/'prospective-envelope.json').write_text(json.dumps(envelope, indent=2)+'\n')
    shutil.copyfile(__file__, DEST/Path(__file__).name)
    with Path('docs/v22/PARETO_PROTOCOL.md').open('a') as stream:
        stream.write('\n## '+plan['utc']+' — complete source ownership locked\n\n'
            'All 64 train-dev sources / 448 variants have one whole-source owner, with nine new interior '
            'points per variant. The first source is chosen by metadata-only ordering among the metadata '
            'account\'s existing baseline owners. Original X/S endpoints are inherited. The existing serial '
            'predecessor-cache rule remains unchanged, including cross-source quantization duplicates. '
            'No scientific job is bound or submitted by this plan.\n\n'
            'A conservative prospective CPU bound is derived from nine times the entire original '
            'one-source baseline workload, doubled, plus setup/finalization. It is not measured blend '
            'timing. Mounted setup, explicit private input access and the pinned runtime must pass before '
            'launch; the first scored source remains part of full support. Evidence: `'+str(DEST/'ownership.json')+
            '` and `'+str(DEST/'prospective-envelope.json')+'`.\n')
    progress('RESULT v22/blend complete ownership locked; 64 source owners, 448 variants, 4032 new interior waveforms planned; evidence='+str(DEST/'ownership.json')+'; zero audio or metric calls.')
    checkpoint('v22 lock complete train-dev blend ownership',
        'Collect original metadata verifier and Phase R owners; after verified transport, bind the first unique blend owner using original endpoints and a proven CPU envelope.',
        [DEST, 'docs/v22/PARETO_PROTOCOL.md'])
    print(json.dumps(dict(status=plan['status'], jobs=len(jobs), first=jobs[0]['name'],
        source=jobs[0]['source_ids'], total_bound_seconds=envelope['total_bound_seconds'])), flush=True)


if __name__ == '__main__':
    main()
