"""Build the frozen C1-190 PR5 timing script for a registered C2 attempt offline."""
import argparse
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace

from kaggle_v34 import program
from run_sonic_selector_v35 import RENDER, ROSTER, ROSTER_SHA, render_package


ORIGINAL_REF = 'vanthinhh/sc203-c3-v34-val-selector-pr5-24-r3'
TARGET_REF = 'doanemily/sc203-c2-v35-selector-pr5-timing-r1'
PAIR_REF = 'hngnguynqucc/sc203-c2-v35-selector-pr5-timing-r3'
PAIR_WORKER = RENDER.with_name('sonic_selector_device_pair_v35.py')
REQUESTS = {
    TARGET_REF: 'C1-190 / C2-217',
    'doanemily/sc203-c2-v35-selector-pr5-timing-r2': 'C1-190 / C2-234',
    PAIR_REF: 'C1-190 / C1-203 / C2-243',
}
STAGE_REF = 'cementtttt/sc203-c3-v34-val-selector-stage24-r1'
STAGE_SHA = '8320b6649132dd885a912b38e0f08c053f010ed45975a4fd4ef94f93496af662'
ORIGINAL_SOURCE_SHA = 'b7e0d665c1dc4c6e1927a7f5b1a157b74811a82ca55f45a6c11577e0c68d4f8d'
ORIGINAL_SPEC_SHA = 'b5e894121fa51ed830a50c5f6100990606998508a643c5b31fb5ef6b844fedd9'
WORKER_SHA = '428c63faaa0258401fcc3c85d6c278492e8be047850085971d90a73facfbc2f1'


def build(target_ref=TARGET_REF):
    if target_ref not in REQUESTS:
        raise ValueError('Unregistered C2 timing attempt')
    roster = ROSTER.read_bytes()
    stage_dir = ROSTER.parent / STAGE_REF.split('/')[1]
    stage = (stage_dir / 'manifest.json').read_bytes()
    if hashlib.sha256(roster).hexdigest() != ROSTER_SHA or hashlib.sha256(stage).hexdigest() != STAGE_SHA:
        raise ValueError('The original selector registration or native stage changed')
    owner, name = ORIGINAL_REF.split('/')
    args = SimpleNamespace(owner=owner, name=name, registered_timing=True, previous_manifest=[], seconds=7200)
    spec, worker, kernels, datasets = render_package(args, json.loads(roster), ROSTER_SHA, json.loads(stage), STAGE_SHA)
    original_spec = json.dumps(spec, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()
    if hashlib.sha256(original_spec).hexdigest() != ORIGINAL_SPEC_SHA or hashlib.sha256(worker.encode()).hexdigest() != WORKER_SHA:
        raise ValueError('The PR5 workload differs from the issued r3 v1 source')
    # Output locators and account attribution must name the worker which actually runs PR5.
    spec['ref'] = target_ref
    spec['offline_bootstrap'] = dict(spec['offline_bootstrap'], account=target_ref.split('/')[0])
    source = program(RENDER, spec, 'selector_pr5', worker_source=worker).encode()
    package = dict(
        request=REQUESTS[target_ref], ref=target_ref, code_file='run.py',
        source_sha256=hashlib.sha256(source).hexdigest(), original_ref=ORIGINAL_REF,
        original_version=1, original_source_sha256=ORIGINAL_SOURCE_SHA, worker_sha256=WORKER_SHA,
        recipe=spec['recipe'], image=spec['image'], docker_image_pinning_type='original',
        machine_shape='NvidiaTeslaT4', is_private=True, enable_gpu=True, enable_tpu=False,
        enable_internet=False, timeout_s=args.seconds, kernel_sources=kernels,
        dataset_sources=datasets, competition_sources=[], role=spec['role'],
        roster_sha256=ROSTER_SHA, stage_ref=STAGE_REF, stage_sha256=STAGE_SHA,
        runtime_sha256=spec['runtime_sha256'], pipeline_sha256=spec['pipeline_sha256'],
        n_sources=len({r['source_id'] for r in spec['items']}), n_rows=len(spec['items']),
        scoring_support=[0, 1320960], output_manifest='selector_pr5/manifest.json',
        hardware_check='selector_pr5/hardware_check.json',
        timing_from_model_load='pr5_worker_wall_s - setup_s',
    )
    if target_ref == PAIR_REF:
        observer = PAIR_WORKER.read_text()
        frozen_sha = package['source_sha256']
        payload = dict(ref=target_ref, version=1, observer_source=observer, frozen_source=source.decode(),
                       frozen_source_sha256=frozen_sha)
        source = program(PAIR_WORKER, payload, 'selector_pr5', worker_source=observer).encode()
        package.update(source_sha256=hashlib.sha256(source).hexdigest(), frozen_source_sha256=frozen_sha,
                       observer_sha256=hashlib.sha256(observer.encode()).hexdigest(),
                       device_report='selector_pr5/device_pair.json', attempt_field='attempt_id')
    return source, package


def write_package(destination, target_ref=TARGET_REF):
    source, package = build(target_ref)
    files = {'run.py': source, 'package.json': (json.dumps(package, indent=2) + '\n').encode()}
    if destination.exists():
        if all((destination / n).is_file() and (destination / n).read_bytes() == raw for n, raw in files.items()):
            return package
        raise ValueError('Destination contains a different or incomplete package')
    destination.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=destination.parent) as temporary:
        folder = Path(temporary) / 'package'
        folder.mkdir()
        for name, raw in files.items():
            (folder / name).write_bytes(raw)
        folder.rename(destination)
    return package


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--out', type=Path, required=True)
    cli.add_argument('--ref', choices=REQUESTS, default=TARGET_REF)
    args = cli.parse_args()
    released = write_package(args.out, args.ref)
    print(released['ref'], released['source_sha256'], released['n_rows'], 'selector rows')
