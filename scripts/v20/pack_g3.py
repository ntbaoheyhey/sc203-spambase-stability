"""Prepare exactly one prospective rung only after the sealed prior gates."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
from pack_job import BASE, pack
from prepare_development import dev_bundle, read
from g3_design import grid, sources_for_rung


def committed(path):
    path = Path(path)
    assert subprocess.check_output(['git', 'show', 'HEAD:'+str(path)]) == path.read_bytes()
    return dict(path=str(path), sha256=hashlib.sha256(path.read_bytes()).hexdigest())


def main(rung):
    assert rung in (0, 1, 2)
    review = read(BASE/'pre-g2-review.json')
    decision_pin = review['causal_analysis']
    assert committed(decision_pin['path'])['sha256'] == decision_pin['sha256']
    decision = read(decision_pin['path'])
    assert decision['decision_branch'] == 'CODEC_G2_ALLOWED' and decision['g2_allowed']
    assert not decision['extension_required']
    g2_path = BASE/'g2-learned/collected/learned-dev/result.json'
    g2_pin = committed(g2_path); g2 = read(g2_path)
    assert g2['status'] == 'PASS_G2'
    for p in ('docs/v20/PREREG_M1.md', 'docs/v20/NOVELTY_M1.md',
              'scripts/v20/g3_design.py', 'scripts/v20/g3_worker.py'):
        committed(p)
    manifest = BASE/'data/dev.json'; manifest_pin = committed(manifest)
    rows = [r for r in read(manifest)['rows'] if r['role'] == 'dev-2']
    assert len(rows) == 168 and all(r['official_split'] == 'train' for r in rows)
    sources = sorted({r['source_id'] for r in rows}); assert len(sources) == 24
    names = ['inputs-2-headerfix', 'generation-remaining-2', 'codec-score-dev-2']
    configurations = grid()
    if rung == 0:
        names += ['ablation-score-2-'+str(i) for i in range(1, 5)]
    else:
        previous = BASE/('g3-rung-'+str(rung-1))
        path = previous/'collected/g3-results/result.json'; committed(path)
        result = read(path)
        assert result['status'] == 'COMPLETE' and result['rung'] == rung-1
        assert result['sources'] == sources_for_rung(sources, rung-1)
        assert result['official_split'] == 'train' and result['role'] == 'dev-2'
        configurations = [r['config'] for r in result['survivors']]
        assert configurations
        names += [previous.name]
    kernels = []
    for name in names:
        folder = BASE/name
        assert read(folder/'latest-status.json')['status'] == 'COMPLETE'
        saved = read(folder/'submission.json'); assert saved['version'] == 1
        kernels.append(saved['ref'].removeprefix('/code/'))
    assert all(ref.startswith('lquangnhtt/') for ref in kernels)
    files, spec = dev_bundle()
    files.update({n:'scripts/v20/'+n for n in
                 ('g3_worker.py', 'g3_design.py', 'audit_metric_cache.py')})
    spec.update(rows=rows, rung=rung, configurations=configurations,
        causal_decision=decision['decision_branch'], causal_analysis=decision_pin,
        g2_status=g2['status'], g2_result=g2_pin,
        dev_manifest_sha256=manifest_pin['sha256'])
    print(pack('g3-rung-'+str(rung), 'lquangnhtt', files,
        'from kaggle_runtime import configure\nconfigure()\nfrom g3_worker import main\nmain(bundle["spec"])',
        spec, timeout=43200, kernels=kernels))


if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('rung', type=int, choices=(0, 1, 2))
    main(p.parse_args().rung)
