"""Bind K7 pilot16+scale48, package confirmation56 without local statistics."""
import argparse
import base64
import hashlib
import json
from pathlib import Path
import struct
import subprocess
import sys
import zlib
sys.path[:0] = ['scripts/v25', 'scripts/v26', 'scripts/v28']
from prepare_scale_analysis import package, unpack, verified
from k7_scale_plan import scale_plan


def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def checked_sources():
    p, m, r = verified('v26-k7-scale-stat-tests-r1', 'k7-scale-tests/result.json')
    assert r['status'] == 'COMPLETE_K7_SCALE_STAT_FIXTURES' and r['all_pass'] and r['tests'] == 13
    assert not r['project_audio_accessed'] and not r['model_weights_loaded']
    old = unpack(Path('outputs/v25/jobs/t0-score-r2/run.py'))
    files = {n: old['files'][n] for n in ['offline_bootstrap_worker.py', 'kaggle_runtime.py', 'wheels-expected.json']}
    files['pinned_fad.py'] = unpack(Path('outputs/v25/jobs/a-analysis-joint-reference16-r1/run.py'))['files']['pinned_fad.py']
    paths = {n: 'scripts/v26/'+n for n in ['stitch_aggregate.py', 'stitch_contract.py', 'pilot_contract.py',
        'k4_contract.py', 'heldout_scale_contract.py', 'heldout_plan.py']}
    paths.update({n: 'scripts/v28/'+n for n in ['k7_scale_contract.py', 'k7_scale_plan.py',
        'k7_scale_scalar_worker.py', 'k7_scale_fad_worker.py', 'k7_scale_finish_worker.py']})
    files.update({n: Path(path).read_text() for n, path in paths.items()})
    tp, tm, tr = verified('v26-k7-embedding-tests-r1', 'k7-embedding-tests/result.json')
    assert tr['all_pass'] and tr['tests'] == 1
    for n, content in files.items():
        binding = tm if n == 'k7_scale_fad_worker.py' else m
        assert hashlib.sha256(content.encode()).hexdigest() == binding['source_hashes'][n], 'Scale source changed since fixture: '+n
    files['embedding_transport.py'] = Path('scripts/v26/embedding_transport.py').read_text()
    assert hashlib.sha256(files['embedding_transport.py'].encode()).hexdigest() == tm['source_hashes']['embedding_transport.py']
    return p, m, files


def write_packages(packages):
    assert all(not (Path('outputs/v25/jobs')/p['job']).exists() for p in packages)
    for p in packages:
        folder = Path('outputs/v25/jobs')/p['job']; folder.mkdir()
        (folder/'run.py').write_text(p['code'])
        for name, key in [('manifest.json', 'manifest'), ('kernel-metadata.json', 'metadata')]:
            (folder/name).write_text(json.dumps(p[key], indent=2)+'\n')


def main():
    parser = argparse.ArgumentParser(); parser.add_argument('--latent', action='store_true'); args = parser.parse_args()
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    prefix = 'v26-k7-latent' if args.latent else 'v26-k7'
    cp = Path('outputs/v26/cohorts/k7_train64.json'); cohort = json.loads(cp.read_text()); ids = cohort['source_ids']
    assert subprocess.check_output(['git', 'show', 'HEAD:'+str(cp)]) == cp.read_bytes()
    gp, gm, gr = verified(prefix+'-aggregate-pilot-r1', ('latent-aggregate' if args.latent else 'stitch-aggregate')+'/result.json')
    assert gr['cohort_sha256'] == sha(cp)
    plan = scale_plan(cohort, gr, 0); confirm = plan['confirmation_source_ids']
    fp, fm, shared = checked_sources()
    inputs = [cp, gp, fp, Path('docs/v26/prereg/K7.md'), Path('docs/v26/prereg/K7_SCALE_ANALYSIS.md'),
              Path('docs/v26/prereg/K7_SCALE_IMPLEMENTATION.md'), Path('docs/v26/prereg/K7_LATENT_IMPLEMENTATION.md' if args.latent else 'docs/v26/prereg/K7_WAVEFORM_IMPLEMENTATION.md')]
    selected, baseline = plan['chosen'], plan['baseline']
    records = []; whole = {}; runtime = []; loads = []; walls = []; provenance = []
    seen = set(); bindings = set(); score_binding = None; inference_binding = None
    target_names = {'whole', *(f'blend_{i:02d}' for i in range(9))}
    root = 'latent-inference' if args.latent else 'stitch-inference'
    for phase in ['pilot', 'scale-p0', 'scale-p1', 'scale-p2']:
        pilot = phase == 'pilot'
        expected_ids = ids[:16] if pilot else ids[16+16*int(phase[-1]):32+16*int(phase[-1])]
        ip, im, ir = verified(prefix+'-inference-'+phase+'-r1', root+'/result.json')
        expected_status = 'COMPLETE_K7_'+('LATENT' if args.latent else 'WAVEFORM')+('_PILOT_INFERENCE' if pilot else '_SCALE_PART_INFERENCE')
        assert ir['status'] == expected_status and ir['cohort_sha256'] == sha(cp)
        assert ir['source_ids'] == expected_ids and ir['n_sources'] == 16 and im['account'] == 'lquangnhtt'
        assert len(ir['identity_checks']) == 2 and all(x['all_pass'] for x in ir['identity_checks'])
        if not pilot:
            assert ir['plan'] == scale_plan(cohort, gr, int(phase[-1])) and ir['pilot_gate_sha256'] == sha(gp)
        bound = {k: v for k, v in im['source_hashes'].items() if k != 'k7_scale_plan.py'}
        if inference_binding is None: inference_binding = bound
        assert inference_binding == bound, 'Model/adapter/worker bytes must match pilot'
        inputs.append(ip); loads.extend(ir['model_load_s_by_worker']); walls.append(ir['wall_s'])
        for row in ir['rows']:
            runtime.append(dict(source_id=row['source_id'], input_assembly_s=row['input_assembly_s'],
                arms={a: row['arms'][a]['record']['pipeline_s_including_export'] for a in [selected, baseline]}))
        for part, sid in enumerate(expected_ids):
            p, m, r = verified(f'{prefix}-score-{phase}-p{part:02d}-r1', 'stitch-score/result.json')
            assert r['status'] == 'COMPLETE_K7_PAIRED_SCORE_PART' and r['source_ids'] == [sid]
            assert r['n_sources'] == 1 and r['support_frames'] == 3966960
            assert r['cohort_sha256'] == sha(cp) and m['account'] == 'lquangnhtt'
            expected_arms = ['C', 'W_grid', 'L_grid'] if args.latent else (['C', 'X', 'O', 'L10', 'E10', 'L5', 'L15', 'N10'] if pilot else ['C', baseline, selected])
            assert r['arms'] == expected_arms and sid not in seen; seen.add(sid)
            if score_binding is None: score_binding = m['source_hashes']
            assert m['source_hashes'] == score_binding, 'Pinned scorer changed across pilot/scale'
            bindings.add(r['evaluator_binding']); inputs.append(p)
            for f in m['outputs']: assert sha(f['path']) == f['sha256']
            available = {o['path']: o['sha256'] for o in m['outputs']}
            for f in r['files']:
                if not f['path'].startswith(('rows/', 'embeddings/')): continue
                path = p.parent/f['path']
                assert available.get(str(path)) == f['sha256'] and sha(path) == f['sha256']
                inputs.append(path)
                for line in path.read_text().splitlines():
                    row = json.loads(line); assert row['source_id'] == sid
                    if f['path'].startswith('rows/'):
                        if row['arm'] in [selected, baseline] and row['region'] in target_names: records.append(row)
                    elif sid in confirm and row['arm'] in ['C', selected, baseline] and row['region'] == 'whole':
                        key = (sid, row['arm'], row['aligned']); assert key not in whole
                        whole[key] = row['embedding']
            provenance.append(dict(kernel_ref=m['kernel_ref'], result_sha256=sha(p), source_id=sid))
    assert seen == set(ids) and len(bindings) == 1 and len(runtime) == 64
    assert len({r['source_id'] for r in runtime}) == 64 and len(whole) == 56*3*2
    aliases = {'C': 'C', 'candidate': selected, 'baseline': baseline}
    embeddings = {label: {alias: [whole[sid, arm, aligned] for sid in confirm] for alias, arm in aliases.items()}
                  for label, aligned in [('raw', False), ('aligned', True)]}
    for group in embeddings.values():
        for vectors in group.values(): assert len(vectors) == 56 and all(len(v) == 512 for v in vectors)
    encoded = json.dumps(embeddings, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()
    from prepare_embedding_transport import ensure_transport, verified_transport_tests
    inputs.extend([verified_transport_tests(), Path('outputs/v25/jobs/v26-k7-embedding-tests-r1/collected/k7-embedding-tests/result.json')])
    owners = ['sirvesta128', 'mnhcutephoomaique', 'vientaifjs', 'tietietie', 'cementtttt', 'tnpham1710']
    transport = ensure_transport(prefix, owners, embeddings, ['C','candidate','baseline'],56,shared,inputs)
    if transport is None:return
    payload = json.dumps(dict(records=records, provenance=provenance, runtime=dict(rows=runtime,
        model_load_s_by_worker=loads, worker_wall_s_by_job=walls,
        scope='Full pipeline including export; E10 includes L10 plus restitch; latent shared initialization charged once per arm; setup separate')), allow_nan=False)
    files = dict(shared, **{'scalar-payload.json': payload})
    spec = dict(item=plan['item'], cohort=cohort, cohort_sha256=sha(cp), pilot_gate=gr,
        pilot_gate_sha256=sha(gp), source_ids=confirm, evaluator_binding=next(iter(bindings)),
        payload_sha256=hashlib.sha256(payload.encode()).hexdigest())
    packages = [package(prefix+'-scale-scalars-r1', 'sirvesta128', files, spec, inputs, 'k7-scale-scalars')]
    for part in range(10):
        owner=owners[part % len(owners)];bound=transport[owner]
        spec = dict(item=plan['item'], chosen=selected, baseline=baseline, pilot_gate_sha256=sha(gp),
            source_ids=confirm, selection_source_ids=plan['selection_source_ids'], cohort_sha256=sha(cp),
            part=part, start=1000*part, stop=1000*(part+1), draws=10000, seed=20261117,
            evaluator_binding=next(iter(bindings)), embedding_payload=bound['payload'], embeddings_sha256=hashlib.sha256(encoded).hexdigest(),
            pinned_fad_sha256=fm['source_hashes']['pinned_fad.py'], contract_sha256=sha('scripts/v28/k7_scale_contract.py'),
            fad_helper_sha256=sha('scripts/v26/heldout_scale_contract.py'))
        packages.append(package(f'{prefix}-scale-fad-p{part}-r1', owner, shared, spec, [*inputs,*bound['receipts']], 'k7-scale-fad',bound['refs']))
    write_packages(packages)
    print(json.dumps(dict(packages=len(packages), confirmatory_sources=56, all_sources=64, submitted=False, local_numerical_execution=False)))


if __name__ == '__main__': main()
