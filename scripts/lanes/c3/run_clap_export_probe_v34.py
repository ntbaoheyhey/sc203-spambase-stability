"""Run C1-102 and C2-110 on private Kaggle and collect only scalar diagnostics."""
import argparse
import json
import subprocess
from pathlib import Path

from build_scoring_batch_v34 import ASSETS, WHEELS
from devfit32_inputs_v34 import OUT, cohort
from kaggle_v34 import collect, program, submit


def prepare(owner):
    lock, members = cohort()
    pin = '9354778c61c431836c958e0e5ac002f11c5c308f'
    path = 'outputs/lanes/c2/requests/v34_e3_iad_devfit32_full.json'
    request = json.loads(subprocess.check_output(['git','show',pin+':'+path]))
    assert request['split'] == 'DEV_FIT' and request['split_lock_sha256'] == lock
    waves = {r['row_id']: {'off': r['arms']['IAD_SONIC_w0000']} for r in request['items']}
    refs = dict(batch='cementtttt/sc203-c3-v34-e3-reference-clap32-r1',
                e2_reference='vanthinhh/sc203-c3-v33-reference28-full-r3',
                e2_clean='vanthinhh/sc203-c3-v33-clean-clap-r1')
    kernels = {ASSETS, *refs.values(), *request['kernel_sources']}
    for job in ('c3-v33-latent-fit4-r1', 'c3-v33-latent-fit-p001-r2'):
        folder = OUT / 'jobs' / job
        kernels.add(json.loads((folder/'manifest.json').read_text())['kernel_ref'])
        for p in folder.glob('collected/c3-v33-latents/items/*/record.json'):
            r = json.loads(p.read_text())
            key = r['row_id']
            if key not in waves:
                continue
            assert r['split'] == 'DEV_FIT' and r['split_lock_sha256'] == lock
            files = {file['name']: file['sha256'] for file in r['files']}
            for arm, filename in [('S_FLOAT','S_FLOAT.wav'), ('S_PCM16','S.wav')]:
                assert arm not in waves[key]
                waves[key][arm] = dict(path=f'c3-v33-latents/items/{key}/{filename}', sha256=files[filename])
    assert set(waves) == set(members) and all(len(group)==3 for group in waves.values())
    names = ['devfit32_batch_v34.py', 'fad_k4_v34.py', 'eval/scorer_v33.py', 'eval/manifest_v33.py',
             'eval/c1_runtime.py', 'eval/c1_sources.json', 'eval/c1_metric_pins.json']
    files = {str(p): p.read_text() for p in (Path('src/lanes/c3')/n for n in names)}
    return dict(account=owner, lock=lock, rows=members, waveforms=waves, files=files, **refs), sorted(kernels)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('submit','collect'))
    parser.add_argument('owner')
    parser.add_argument('name')
    args = parser.parse_args()
    if args.action == 'collect':
        collect(args.owner, args.name, {'clap_probe.csv'}, 'probe', OUT/'devfit32_v34'/args.name)
    else:
        spec, kernels = prepare(args.owner)
        source = program(Path('src/lanes/c3/clap_export_probe_v34.py'), spec, 'probe')
        submit(args.owner, args.name, source, kernels, [WHEELS], timeout=1800)
