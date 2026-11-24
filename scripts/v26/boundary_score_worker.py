"""Score both preregistered supports without mixing their paired comparisons."""
import json
import hashlib
from pathlib import Path
import shutil
import time
from paired_score_worker import main as paired_main


def score_support(spec, name, frames, root, input_root=Path('/kaggle/input')):
    """Preserve write-once setup receipts and reuse only a sealed full support."""
    assert Path('/kaggle/input').exists()
    out = Path(root)/name
    digest = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
    reuse = spec.get('reuse_supports', {}).get(name)
    if reuse:
        hits = [p for p in input_root.rglob(reuse['result_path']) if digest(p) == reuse['sha256']]
        assert len(hits) == 1, 'Completed support must be mounted and hash-bound'
        prior = hits[0]; result = json.loads(prior.read_text())
        assert result['status'] == 'COMPLETE_FRESH_PAIRED_SCORE_PART'
        assert result['source_ids'] == spec['source_ids'] and result['cohort_sha256'] == spec['cohort_sha256']
        assert result['arms'] == spec['arms'] and result['support_id'] == name and result['support_frames'] == frames
        out.mkdir(parents=True, exist_ok=False)
        for pin in result['files']:
            rel = Path(pin['path']); assert not rel.is_absolute() and '..' not in rel.parts
            src = prior.parent/rel; assert digest(src) == pin['sha256']
            dst = out/rel; dst.parent.mkdir(parents=True, exist_ok=True); shutil.copyfile(src, dst)
            assert digest(dst) == pin['sha256']
        shutil.copyfile(prior, out/'result.json')
        assert digest(out/'result.json') == reuse['sha256']
    else:
        assert not Path('metric-setup.json').exists(), 'Do not overwrite a setup receipt'
        paired_main(dict(spec, support_id=name, support_frames=frames, output_root=str(out)))
        setup = Path('metric-setup.json'); assert setup.exists()
        target = out/'metric-setup.json'; assert not target.exists()
        setup.rename(target)
    p = out/'result.json'; r = json.loads(p.read_text())
    assert r['n_sources'] == 4 and r['support_id'] == name and r['support_frames'] == frames
    return dict(support_id=name, support_frames=frames, result_path=name+'/result.json', sha256=digest(p))


def main(spec):
    assert Path('/kaggle/input').exists() and spec['item'] in ['k2','k3']
    from metric_runtime import sha
    import unittest
    root=Path('boundary-score');root.mkdir()
    suite=unittest.defaultTestLoader.loadTestsFromName('test_boundary_score')
    assert suite.countTestCases()==7
    with (root/'unit-tests.log').open('w') as log:
        checked=unittest.TextTestRunner(stream=log,verbosity=2).run(suite)
    (root/'fixtures.json').write_text(json.dumps(dict(tests=checked.testsRun,all_pass=checked.wasSuccessful()))+'\n')
    assert checked.wasSuccessful() and checked.testsRun==7
    start=time.perf_counter()
    supports=[('common',1320960)]+([('full',1323000)] if spec['item']=='k3' else [])
    preserved = spec.get('preserved_common')
    if preserved:
        assert spec['item'] == 'k3' and spec['part'] == 0
        assert preserved['source_ids'] == spec['source_ids']
        assert preserved['cohort_sha256'] == spec['cohort_sha256']
        assert preserved['support_id'] == 'common' and preserved['support_frames'] == 1320960
        assert preserved['status'] == 'COMPLETE_FRESH_PAIRED_SCORE_PART'
        assert preserved['recompute'] is False and len(preserved['sha256']) == 64
        supports = [('full',1323000)]
    parts=[]
    for name,frames in supports:
        parts.append(score_support(spec,name,frames,root))
    root=Path('boundary-score')
    result=dict(status='COMPLETE_BOUNDARY_PILOT_SCORE_PART',item=spec['item'],part=spec['part'],
                source_ids=spec['source_ids'],n_sources=4,cohort_sha256=spec['cohort_sha256'],supports=parts,
                wall_s=time.perf_counter()-start,gpu_h=0,official_split='train',
                decision_support='full' if spec['item']=='k3' else 'common',
                reused_supports=spec.get('reuse_supports',{}),
                preserved_common=preserved,
                files=[dict(path=str(p.relative_to(root)),sha256=sha(p),bytes=p.stat().st_size)
                       for p in sorted(root.rglob('*')) if p.is_file()])
    (root/'result.json').write_text(json.dumps(result,indent=2)+'\n')
