"""Run C1-161 on the registered MedleyDB excerpts and collect scalar tables."""
import argparse
import csv
import hashlib
import io
import json
import subprocess
from pathlib import Path

from devfit32_inputs_v34 import OUT
from guard_c3 import guard
from kaggle_v34 import collect, program, submit
from run_ext_inputs_v35 import STAGE

DESIGN = 'bda31c0cd429c9472eaefe50183097d3ef648785'
INDEX = 'outputs/lanes/c3/ext_v34/sc203-c3-v34-ext-medley40-inputs-r1/ext_sources.csv'
ENERGY_REF = 'vanthinhh/sc203-c3-v34-ext-vocal-energy40-r1'
WORKER = Path('src/lanes/c3/ext_codec_v35.py')
PR5 = '203076095061775920f80de43e3bcc34ef8637f71fb28db54277f00a8de35fcb'


def pinned(path):
    return subprocess.check_output(['git', 'show', DESIGN + ':' + path], text=True)


def inputs():
    rows = list(csv.DictReader(io.StringIO(pinned(INDEX))))
    assert len(rows) == len({r['source_id'] for r in rows}) == 40
    assert len({r['credited_artist'] for r in rows}) == 30
    assert all(r['stage_ref'] == STAGE and r['catalog_source'] == 'MedleyDB' and r['split'] == 'EXT'
               and r['research_terms'] == 'NONCOMMERCIAL_RESEARCH_BY_NC_SA_4_0'
               and (r['frames'], r['sample_rate'], r['channels']) == ('1323000', '44100', '2') for r in rows)
    return dict(rows=rows, stage=STAGE, design=DESIGN,
                files={'localisation_metric_helpers.py': pinned('scripts/v29/localisation_metric_helpers.py')})


def measurement_spec(mode):
    spec = inputs()
    files = spec['files']
    modules = ('__init__.py', 'data.py', 'model.py', 'train.py', 'checkpoint.py', 'round2.py',
               'conditioning.py', 'c3_request.py', 'render.py', 'vendor/__init__.py', 'vendor/fullsong_chunking.py')
    for name in modules:
        files['ext_oracle/' + name] = pinned('src/lanes/c2/iad/' + name)
    assert hashlib.sha256(files['ext_oracle/vendor/fullsong_chunking.py'].encode()).hexdigest() == PR5
    for name in ('extractors.py', 'c1_runtime.py'):
        path = 'src/lanes/c3/eval/' + name
        files[path] = pinned(path)
    pin = json.loads(pinned('src/lanes/c3/eval/separator_pins.json'))
    bundle = json.loads(pinned('src/lanes/c3/eval/separator_sources.json'))
    for name in ('ext_codec_measure_v35.py', 'ext_codec_effects_v35.py'):
        files[name] = (WORKER.parent / name).read_text()
    energy_path = OUT / 'ext_v34' / ENERGY_REF.split('/')[1] / 'energy.csv'
    with energy_path.open(newline='') as stream:
        energies = {r['source_id']: float(r['mean_v_squared']) for r in csv.DictReader(stream)}
    assert energies.keys() == {r['source_id'] for r in spec['rows']}
    payload = [DESIGN, STAGE, pin, bundle['payload_sha256'], files, energies]
    recipe = hashlib.sha256(json.dumps(payload, sort_keys=True).encode()).hexdigest()
    spec.update(mode=mode, recipe=recipe, pin=pin, bundle=bundle, energies=energies)
    if mode == 'verify':
        # Verification reads the published FLOAT vocal estimates and the original V on Kaggle CPU.
        spec['files'] = {k: files[k] for k in ('localisation_metric_helpers.py', 'ext_codec_effects_v35.py')}
        spec['files']['ext_codec_verify_v35.py'] = (WORKER.parent / 'ext_codec_verify_v35.py').read_text()
        spec.pop('bundle')
    return spec


def previous_gpu(owner, ref):
    producer, slug = ref.split('/')
    guard(producer, ref)
    if owner != producer or not slug.startswith('sc203-c3-v34-ext-codec-vocal40-'):
        raise ValueError('Expected a private C1-161 measurement on the submitting account')
    return ref


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('submit', 'collect'))
    parser.add_argument('owner')
    parser.add_argument('name')
    mode = parser.add_mutually_exclusive_group(required=True)
    for key in ('energy', 'codec', 'verify'):
        mode.add_argument('--' + key, action='store_const', const=key, dest='mode')
    parser.add_argument('--resume', help='Private GPU output to resume after a partial measurement')
    parser.add_argument('--source', help='Completed private GPU measurement for independent verification')
    parser.add_argument('--seconds', type=int)
    args = parser.parse_args()
    if args.action == 'collect':
        tables = {'energy': {'energy.csv'}, 'codec': {'distances.csv', 'effects.csv'},
                  'verify': {'distances_k4.csv', 'effects_k4.csv', 'SUMMARY.md'}}[args.mode]
        collect(args.owner, args.name, tables | {'result.json'}, 'ext_codec', OUT / 'ext_v34' / args.name,
                include_failed=True, optional_on_failure=tables)
    else:
        kernels = [STAGE]
        datasets = []
        if args.mode == 'energy':
            spec = dict(inputs(), mode='energy')
        else:
            spec = measurement_spec(args.mode)
        if args.mode == 'codec':
            kernels.extend(spec['pin']['kernel_sources'])
            datasets = spec['pin']['dataset_sources']
            if args.resume:
                spec['resume'] = previous_gpu(args.owner, args.resume)
                kernels.append(spec['resume'])
        if args.mode == 'verify':
            if not args.source:
                parser.error('--verify needs --source on submission')
            spec['source'] = previous_gpu(args.owner, args.source)
            kernels.append(spec['source'])
        if args.mode != 'verify' and args.source or args.mode != 'codec' and args.resume:
            parser.error('--source is for verification and --resume is for a codec run')
        timeout = args.seconds or (5400 if args.mode == 'codec' else 1200)
        if timeout < 400 and args.mode == 'codec':
            parser.error('The codec session needs time for setup and a final checkpoint')
        spec['worker_seconds'] = timeout - min(300, timeout // 5)
        submit(args.owner, args.name, program(WORKER, spec, 'ext_codec'),
               kernels=kernels, datasets=datasets, gpu=args.mode == 'codec', timeout=timeout)
