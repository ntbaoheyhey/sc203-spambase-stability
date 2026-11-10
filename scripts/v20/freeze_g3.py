"""Freeze only the sealed final train choice; never render, score or submit."""
import hashlib
import json
from pathlib import Path
import subprocess
from datetime import datetime, timezone
from g3_design import grid, sources_for_rung
from pack_job import BASE


def read(path):
    return json.loads(Path(path).read_text())


def evidence(path):
    path = Path(path)
    raw = path.read_bytes()
    assert subprocess.check_output(['git', 'show', 'HEAD:'+str(path)]) == raw
    return dict(path=str(path), sha256=hashlib.sha256(raw).hexdigest())


def main():
    destination = Path('FROZEN_M1_v20.json'); assert not destination.exists()
    dev = BASE/'data/dev.json'
    sources = sorted({r['source_id'] for r in read(dev)['rows'] if r['role'] == 'dev-2'})
    assert len(sources) == 24
    g2_path = BASE/'g2-learned/collected/learned-dev/result.json'
    assert read(g2_path)['status'] == 'PASS_G2'
    review = read(BASE/'pre-g2-review.json'); causal = review['causal_analysis']
    assert evidence(causal['path'])['sha256'] == causal['sha256']
    decision = read(causal['path'])
    assert decision['decision_branch'] == 'CODEC_G2_ALLOWED' and not decision['extension_required']
    configurations = grid(); bindings = set(); runtime_hashes = set(); rungs = []
    for rung in range(3):
        folder = BASE/('g3-rung-'+str(rung)); root = folder/'collected'
        assert read(folder/'latest-status.json')['status'] == 'COMPLETE'
        result_path = root/'g3-results/result.json'; result = read(result_path)
        assert result['status'] == 'COMPLETE' and result['rung'] == rung
        assert result['sources'] == sources_for_rung(sources, rung)
        assert result['official_split'] == 'train' and result['role'] == 'dev-2'
        assert [r['config'] for r in result['summaries']] == configurations
        assert len(result['records']) == len(configurations)*len(result['sources'])*7
        audit_path = root/'g3-results/metric-audit.json'; audit = read(audit_path)
        assert evidence(audit_path)['sha256'] == result['metric_audit_sha256']
        assert audit['status'] == 'PASS' and audit['pending_intents'] == audit['changed_imported_results'] == 0
        lock_path = root/'g3-results/run-lock.json'; lock = read(lock_path)
        assert lock['rung'] == rung and lock['sources'] == result['sources']
        bindings.add(lock['metric_binding'])
        runtime = evidence(root/'runtime-lock.json'); runtime_hashes.add(runtime['sha256'])
        configurations = [r['config'] for r in result['survivors']]
        assert configurations and all(r['feasibility']['passed'] for r in result['survivors'])
        rungs.append(dict(result=evidence(result_path), audit=evidence(audit_path),
                          run_lock=evidence(lock_path), runtime=runtime,
                          bundle=evidence(folder/'spec.json')))
    assert len(configurations) == len(bindings) == len(runtime_hashes) == 1
    chosen = configurations[0]
    implementation = evidence('scripts/v20/m1.py')
    for rung in range(3):
        inputs = read(BASE/('g3-rung-'+str(rung))/'inputs.json')
        assert inputs['implementation_hashes']['m1.py'] == implementation['sha256']
    frozen = dict(status='FROZEN_FOR_SEPARATELY_AUTHORIZED_FRESH_TEST',
        utc=datetime.now(timezone.utc).isoformat(), scientific_label='TRAIN_DEV2_SELECTED',
        method='M1 prompt-chosen DSP projection: fit f(V) to S, apply f to X',
        config=chosen, config_sha256=hashlib.sha256(json.dumps(chosen, sort_keys=True).encode()).hexdigest(),
        implementation=implementation, prereg=evidence('docs/v20/PREREG_M1.md'),
        novelty=evidence('docs/v20/NOVELTY_M1.md'), dev_manifest=evidence(dev),
        fresh_test_manifest=evidence(BASE/'data/fresh-test.json'),
        causal_analysis=causal, g2_result=evidence(g2_path), g3_rungs=rungs,
        selected_summary=result['survivors'][0], metric_binding=next(iter(bindings)),
        runtime_sha256=next(iter(runtime_hashes)), official_test_outcomes_used=False,
        fresh_test_scoring_authorized=False, new_metric_calls=0,
        source_commit=subprocess.check_output(['git','rev-parse','HEAD'], text=True).strip())
    with destination.open('x') as f: json.dump(frozen, f, indent=2, allow_nan=False)
    print(json.dumps(dict(status=frozen['status'], config=chosen, output=str(destination))))


if __name__ == '__main__': main()
