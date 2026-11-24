"""Verify collected K3 metadata and import its registry; no audio/model compute."""
import csv
from datetime import datetime, timezone
import fcntl
import hashlib
import json
from pathlib import Path
import subprocess
import sys
sys.path[:0] = ['scripts/v25', 'scripts/v24', 'scripts/v26', '.']
from prepare_t0 import unpack
from heldout_plan import scale_plan
from src.v25.toolkit.registry import import_manifest


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    cp = Path('outputs/v26/cohorts/k3_train64.json'); cohort = json.loads(cp.read_text())
    gp = Path('outputs/v25/jobs/v26-k3-aggregate-pilot-r1/collected/boundary-aggregate/result.json')
    gate = json.loads(gp.read_text())
    pilot = json.loads(Path('outputs/v25/jobs/v26-k3-inference-pilot-r1/manifest.json').read_text())
    done = []
    for part in range(3):
        p = Path(f'outputs/v25/jobs/v26-k3-inference-scale-p{part}-r1'); mp = p/'manifest.json'
        if not mp.exists(): continue
        m = json.loads(mp.read_text())
        if m['status'] != 'COMPLETE' or not m.get('end_utc'): continue
        output = Path(f'outputs/v29/provenance/k3_scale_p{part}_inference_verified.json')
        if output.exists(): continue
        rp = p/'collected/heldout-inference/result.json'; r = json.loads(rp.read_text())
        plan = scale_plan(cohort, gate, part); body = unpack(p/'run.py')
        assert m['script_sha256'] == sha(p/'run.py')
        assert hashlib.sha256(subprocess.check_output(['git','show',m['submission_commit']+':'+str(p/'run.py')])).hexdigest() == m['script_sha256']
        assert {n:hashlib.sha256(v.encode()).hexdigest() for n,v in body['files'].items()} == m['source_hashes']
        for name in ['core.py','model.py','utils.py','configs/tangoflux_config.yaml','boundary_adapters.py']:
            assert m['source_hashes'][name] == pilot['source_hashes'][name]
        for pin in m['outputs']: assert sha(pin['path']) == pin['sha256']
        for pin in m['inputs']: assert sha(pin['ref']) == pin['sha256']
        assert r['status'] == 'COMPLETE_HELDOUT_SCALE_PART_INFERENCE' and r['n_sources'] == 16
        assert r['source_ids'] == plan['source_ids'] == m['source_ids'] and r['plan'] == plan
        assert r['cohort_sha256'] == sha(cp) and r['pilot_gate_sha256'] == sha(gp)
        assert r['stage_sha256'] == sha(f'outputs/v25/jobs/v26-k3-stage-scale-p{part}-r1/collected/fresh-stage/result.json')
        assert r['official_split'] == 'train' and r['training_steps'] == 0
        assert len(r['identity_checks']) == 2 and all(q['all_pass'] for q in r['identity_checks'])
        rows = {q['source_id']:q for q in r['rows']}
        assert len(rows) == len(r['rows']) == 16 and set(rows) == set(plan['source_ids'])
        for row in rows.values():
            assert set(row['arms']) == set(plan['arms'])
            for arm, value in row['arms'].items():
                assert len(value['sha256']) == 64 and value['record']['config']['seed'] == 0
        reg = rp.parent/'RUN_REGISTRY.csv'; assert sha(reg) == r['registry_sha256']
        with reg.open() as stream: incoming = {q['run_id']:q for q in csv.DictReader(stream)}
        import_manifest(mp, Path('outputs/v25/RUN_REGISTRY.csv'))
        found = {}
        with Path('outputs/v25/RUN_REGISTRY.csv').open() as lock:
            fcntl.flock(lock,fcntl.LOCK_SH)
            index = json.loads(Path('outputs/v25/RUN_REGISTRY.index.json').read_text())
            for pin in index['files']:
                with Path(pin['path']).open() as stream: matches = [q for q in csv.DictReader(stream) if q['job']==p.name]
                if matches:
                    assert sha(pin['path']) == pin['sha256']
                    for q in matches:
                        assert q['run_id'] not in found; found[q['run_id']] = q
        assert found == incoming
        report = dict(utc=datetime.now(timezone.utc).isoformat(),ref=m['kernel_ref'],result_path=str(rp),
            result_sha256=sha(rp),source_ids=r['source_ids'],cohort_sha256=sha(cp),pilot_gate_sha256=sha(gp),
            output_hashes=len(m['outputs']),identity_checks=r['identity_checks'],arms=plan['arms'],
            registry_rows=len(found),registry_import_verified=True,wall_s=r['wall_s'],scientific_compute_local=False,
            quality_verdict='NOT_SCORED',source_hashes=m['source_hashes'])
        output.write_text(json.dumps(report,indent=2)+'\n'); done.append(p.name)
    print(json.dumps(dict(newly_verified=done,scientific_compute_local=False)))


if __name__ == '__main__': main()
