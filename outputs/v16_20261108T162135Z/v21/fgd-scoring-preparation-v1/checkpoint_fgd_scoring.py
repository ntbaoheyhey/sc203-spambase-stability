"""Archive prospective F0 scoring and bind gate verification to actual seals."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

sys.path.insert(0,'scripts/v21')
from phase_r_step import reenter,progress,checkpoint,sha,utc

reenter()
dest=Path('outputs/v16_20261108T162135Z/v21/fgd-scoring-preparation-v1')
dest.mkdir(exist_ok=False)
source=Path('src/sonic_panel/fgd_f0_scoring.py')
test=Path('tests/v21/test_fgd_f0_scoring.py')
assert not source.exists() and not test.exists()
shutil.copyfile('.qa/v21/scripts/fgd_f0_scoring.py',source)
test.write_text(Path('.qa/v21/scripts/test_fgd_f0_scoring.py').read_text().replace(
    'import fgd_f0_scoring as module','import sonic_panel.fgd_f0_scoring as module'))
gate=Path('src/sonic_panel/fgd_f0_gates.py')
original=gate.read_text()
needle="        result, audit, lock = [pinned_json(owner[name]) for name in ('result', 'metric_audit', 'run_lock')]\n"
assert original.count(needle)==1
replacement=("        # Verify actual request keys, result digests and complete.json seals too.\n"
             "        # A summary audit alone cannot certify all underlying metric bytes.\n"
             "        from sonic_panel.fgd_f0_scoring import verified_cache_root\n"
             "        _, verified_seals, verified_owner = verified_cache_root(owner)\n"
             "        result, audit, lock = [verified_owner[name] for name in ('result', 'metric_audit', 'run_lock')]\n")
scratch=Path('.qa/v21/scripts/fgd_f0_gates_v2.py')
scratch.write_text(original.replace(needle,replacement))
subprocess.run(['python3','-m','py_compile',str(source),str(test),str(scratch)],check=True)
shutil.copyfile(scratch,gate)
with (dest/'tests.log').open('x') as stream:
    for pattern in ('test_fgd_f0_scoring.py','test_fgd_f0_gates.py'):
        run=subprocess.run(['.qa/v14-device/bin/python','-m','unittest','discover','-s','tests/v21','-p',pattern,'-v'],
            env=dict(os.environ,PYTHONPATH='src:scripts/v20'),stdout=stream,stderr=subprocess.STDOUT)
        assert run.returncode==0,'Inspect and preserve test evidence before local repair'
for path in (source,test,gate,Path(__file__)):
    shutil.copyfile(path,dest/path.name)
receipt=dict(utc=utc(),status='PREPARED_GATED_CPU_F0_SCORING_NOT_LAUNCHED',new_tests=11,gate_regression_tests=13,
    implementation_sha256=sha(source),test_sha256=sha(test),gate_v2_sha256=sha(gate),
    gate_previous_sha256=__import__('hashlib').sha256(original.encode()).hexdigest(),log_sha256=sha(dest/'tests.log'),
    real_audio_used=False,real_scores_read=False,metric_calls=0,inference_calls=0,gpu_hours=0,
    remaining='Actual oracle and causal gates, complete original baseline Cv collections, render outputs, remote runtime contracts, complete-session feasibility and immutable unique owner launch plan remain required')
(dest/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
with Path('docs/v21/FGD_DESIGN.md').open('a') as stream:
    stream.write('\n## '+utc()+' — prospective sealed-metric integration\n\n'
        'The unlaunched CPU scorer binds original render collections, exact prompts/source ownership, '
        'the final oracle checkpoint and the inherited Cv runtime. It checks every mounted reference/arm '
        'hash before requests, imports only verified original metric seals, and calls the unchanged '
        'cheap-scalar and ViSQOL recipes for the three new arms. It never requests another Cv score. '
        'Conflicting caches, partial score directories and failed intents are preserved and refused. '
        'The downstream F0 file entry now also verifies actual request keys and result/complete seals '
        'against the summary audit before statistics; the archived v1 gate source remains unchanged. '
        'Eleven synthetic integration tests and thirteen existing gate regression tests pass. '
        'No real audio, score, model, metric or GPU was used. Pinned remote-runtime contracts, '
        'profiled session feasibility, staging of original logical receipt paths and immutable launch '
        'bindings remain required; no scientific gate is opened. Evidence: `'+str(dest/'receipt.json')+'`.\n')
progress('RESULT 5e/F0 sealed-metric integration: eleven synthetic scoring tests and thirteen gate regressions PASS; exact original cache reuse and actual seal verification, zero real metrics/inference/GPU. Evidence='+str(dest/'receipt.json'))
checkpoint('v21 prepare sealed F0 scoring and verify actual gate seals',
    'Continue original Phase R and baseline monitoring/collection; prepare pinned-runtime synthetic bootstrap for the new F0 integration, without opening training or scoring gates.',
    [dest,source,test,gate,'docs/v21/FGD_DESIGN.md'])
print(json.dumps(receipt),flush=True)
