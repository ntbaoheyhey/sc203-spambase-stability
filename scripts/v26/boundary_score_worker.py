"""Score both preregistered supports without mixing their paired comparisons."""
import json
from pathlib import Path
import time
from paired_score_worker import main as paired_main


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
    parts=[]
    for name,frames in supports:
        out='boundary-score/'+name
        paired_main(dict(spec,support_id=name,support_frames=frames,output_root=out))
        p=Path(out)/'result.json'
        r=json.loads(p.read_text())
        assert r['n_sources']==4 and r['support_id']==name and r['support_frames']==frames
        parts.append(dict(support_id=name,support_frames=frames,result_path=name+'/result.json',sha256=sha(p)))
    root=Path('boundary-score')
    result=dict(status='COMPLETE_BOUNDARY_PILOT_SCORE_PART',item=spec['item'],part=spec['part'],
                source_ids=spec['source_ids'],n_sources=4,cohort_sha256=spec['cohort_sha256'],supports=parts,
                wall_s=time.perf_counter()-start,gpu_h=0,official_split='train',
                decision_support='full' if spec['item']=='k3' else 'common',
                files=[dict(path=str(p.relative_to(root)),sha256=sha(p),bytes=p.stat().st_size)
                       for p in sorted(root.rglob('*')) if p.is_file()])
    (root/'result.json').write_text(json.dumps(result,indent=2)+'\n')
