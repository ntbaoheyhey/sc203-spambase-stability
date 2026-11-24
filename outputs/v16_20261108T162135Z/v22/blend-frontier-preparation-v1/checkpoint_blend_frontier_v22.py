"""Check and seal prospective copy-X analysis; synthetic arrays only."""
import io
import json
from pathlib import Path
import shutil
import sys
import unittest

sys.path[:0] = ['scripts/v21','src','tests/v22']
from phase_r_step import reenter,progress,checkpoint,sha,utc

reenter()
dest = Path('outputs/v16_20261108T162135Z/v22/blend-frontier-preparation-v1')
assert not dest.exists()
progress('PRE-STEP v22/fixed blend-frontier implementation: authority=v22 V change 2 and section 5e; duplicate check=prospective protocol only and absent actual blend/analysis owners, no sealed values read; account=none/quota=0 GPU. Synthetic tests of alpha adjacency, coordinate envelopes, endpoint refusal, complete clusters and paired bootstrap; no new scientific metric.')
dest.mkdir(parents=True)
suite = unittest.TestLoader().loadTestsFromName('test_blend_frontier')
log = io.StringIO()
tested = unittest.TextTestRunner(stream=log,verbosity=2).run(suite)
(dest/'tests.redacted.log').write_text(log.getvalue().replace(str(Path.home()),'<HOME>'))
record = dict(utc=utc(),status='PASS_SYNTHETIC_BLEND_FRONTIER_PREPARATION' if tested.wasSuccessful() else 'FAIL_LOCAL_SYNTHETIC',
    tests=tested.testsRun,failures=len(tested.failures),errors=len(tested.errors),
    sources={p:sha(p) for p in ('src/sonic_panel/blend_frontier.py','tests/v22/test_blend_frontier.py')},
    test_log_sha256=sha(dest/'tests.redacted.log'),metric_calls=0,real_audio_used=False,gpu_hours=0,
    actual_frontier_or_method_comparison_computed=False)
(dest/'receipt.json').write_text(json.dumps(record,indent=2)+'\n')
shutil.copyfile(__file__,dest/'checkpoint_blend_frontier_v22.py')
if not tested.wasSuccessful():
    print(log.getvalue().replace(str(Path.home()),'<HOME>'))
    raise SystemExit(1)
for doc in ('docs/v22/PARETO_PROTOCOL.md','docs/v22/RECONCILE_v22.md'):
    with Path(doc).open('a') as stream:
        stream.write('\n## '+record['utc']+' — synthetic blend and complete-source analysis prepared\n\n'
            'The fixed grid retains alpha adjacency when Mel-SSIM is nonmonotone. Every matching segment is reported; coordinate-wise best PQ/ViSQOL and lowest KL x 1000 may come from different segments and are explicitly not one attainable waveform. Flat matching segments retain both endpoints. Out-of-range arms are not extrapolated.\n\n'
            'The report requires all 64 dev or 32 select sources, seven variants each, with no mixed split or role. It averages variants within source and resamples whole sources with identical draws across every alpha and arm (10,000 draws, seed 20261111). Unbracketed draws remain missing; any conditional intervals are labelled with their counts. This is descriptive reporting and creates no gate or method switch.\n\n'
            'Interior blends are fixed float64 arithmetic on decoded original PCM16 X/S, followed by the existing PCM16 export convention. Endpoint indices refuse rendering and require reuse of original sealed X/S. For F0 arms, reuse the already-sealed cheap/ViSQOL requests and collect their KL values; any missing PQ request must have one separate owner rather than repeat the gate scores. Actual waveform/seal binding, pinned CPU worker, runtime check, timings and scientific reporting remain pending.\n\n'
            'Synthetic checks: '+str(tested.testsRun)+' PASS. Evidence `'+str(dest/'receipt.json')+'`. No real audio or scientific values were analyzed.\n')
progress('RESULT v22/blend-frontier preparation: '+str(tested.testsRun)+' synthetic tests PASS; evidence='+str(dest/'receipt.json')+'; actual waveform/seal execution still unbound.')
checkpoint('v22 prepare fixed blend-frontier reporting',
    'Monitor and collect terminal original extension/DFT CPU owners; bind the fixed interior-alpha worker to original train-dev X/S and metric seals without endpoint rescoring.',
    [dest,'src/sonic_panel/blend_frontier.py','tests/v22/test_blend_frontier.py',
     'docs/v22/PARETO_PROTOCOL.md','docs/v22/RECONCILE_v22.md'])
print(json.dumps(dict(status=record['status'],tests=tested.testsRun,evidence=str(dest/'receipt.json'))),flush=True)
