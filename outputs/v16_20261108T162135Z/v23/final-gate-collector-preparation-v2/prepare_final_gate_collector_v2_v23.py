"""Prepare JSON-only final-gate transport, without running any scientific code."""
import json
from pathlib import Path
import py_compile
import shutil
import sys

sys.path.insert(0, 'scripts/v21')
from phase_r_step import checkpoint, progress, reenter, sha, utc

documents = reenter()
base = Path('outputs/v16_20261108T162135Z')
dest = base / 'v23/final-gate-collector-preparation-v2'
target = Path('.qa/v21/scripts/collect_final_gate_v23.py')
assert not dest.exists() and not target.exists()
source_path = Path('.qa/v21/scripts/collect_f0_reports_v23.py')
source = source_path.read_text()
source_hash = sha(source_path)
progress('PRE-STEP v23/final F0 gate metadata collector: authority=section 2/W.6/5b; duplicate check=existing original scorer collectors and absent final-gate transport; account=none/GPU=0. Preserve original collector and scientific modules; prepare small JSON transport only.')
dest.mkdir(parents=True)
failed_preparer = Path('.qa/v21/scripts/prepare_final_gate_collector_v23.py')
shutil.copyfile(failed_preparer, dest / 'original-preparer.py')
progress('LOCAL TOOL REMEDY: gate collector preparer used an unanchored text marker that also matched an elif branch. Preparation stopped before creating the collector, any remote request or statistical call. Anchor only the top-level branch; preserve original v1 preparation and scientific source bytes.')
shutil.copyfile(source_path, dest / 'original-collector.py')
marker = "choices=['render', 'score', 'certificate', 'audit']"
assert source.count(marker) == 1
source = source.replace(marker, "choices=['gate']")
marker = "\nif args.kind == 'render':\n"
branch = '''if args.kind == 'gate':
    arm = inputs['arm']
    assert arm in ('FGD', 'DFT') and inputs['scientific_gate_changes'] == 0
    assert inputs['gate']['arm'] == arm and len(inputs['score_inputs']) == 19
    assert {o['scorer']['partition_index'] for o in inputs['score_inputs']} == set(range(1, 20))
    wanted = {'offline-bootstrap/result.json', 'final-gate-launch/intent.json',
              'final-gate-launch/result.json', 'final-gate-launch/failure.json',
              'final-gate-launch/gate.json'}
    wanted |= {'final-gate-launch/owner-' + format(index, '02d') + '/' + name
               for index in range(1, 20)
               for name in ('audit.json', 'extra-sealed-values.json')}
    required_complete = wanted - {'final-gate-launch/failure.json'}
el'''
assert source.count(marker) == 1
source = source.replace(marker, '\n' + branch + marker.lstrip())
marker = "        if args.kind == 'render' and status == 'COMPLETE':\n"
branch = '''        if args.kind == 'gate' and status == 'COMPLETE':
            assert required_complete <= set(urls), 'Complete original gate reports missing'
            root = output / 'final-gate-launch'
            value, intent, gate = (read(root / name) for name in ('result.json', 'intent.json', 'gate.json'))
            assert value['status'] == 'COMPLETE_UNCHANGED_FULL_SUPPORT_F0_GATE'
            assert value['arm'] == intent['arm'] == arm
            assert value['sources'] == intent['sources'] == gate['sources'] == 64
            assert value['samples'] == intent['samples'] == gate['samples'] == 448
            assert value['gate_sha256'] == sha(root / 'gate.json')
            assert value['original_score_owners'] == len(intent['audits']) == len(gate['evidence']) == 19
            assert [o['ref'] for o in intent['audits']] == [o['ref'] for o in inputs['score_inputs']]
            assert value['source_hashes'] == intent['source_hashes'] == inputs['gate']['source_hashes']
            assert all(value[k] == 0 for k in ('metric_calls', 'inference_calls', 'training_steps', 'gpu_hours'))
            assert all(gate[k] == 0 for k in ('metric_calls', 'inference_calls', 'gpu_hours'))
            assert value['fresh_test'] is gate['fresh_test_accessed'] is False
            assert gate['manifest_sha256'] == inputs['gate']['manifest']['sha256']
            for name in ('phase_r_analysis', 'training_result', 'evaluation_spec'):
                assert gate[name] == inputs['gate'][name]
            assert gate['status'] == ('COMPLETE_DFT_F0_ORACLE_DEV_GATE' if arm == 'DFT' else 'COMPLETE_F0_ORACLE_DEV_GATE')
            assert value['f0_1'] == gate['f0_1'] and value['f0_2'] == gate['f0_2']
            assert value['f1_allowed'] == gate['dft_f1_allowed' if arm == 'DFT' else 'f1_allowed']
            for owner in intent['audits']:
                index = next(o['scorer']['partition_index'] for o in inputs['score_inputs'] if o['ref'] == owner['ref'])
                assert read(root / ('owner-' + format(index, '02d')) / 'audit.json') == owner['audit']
            record.update(verified_result_status=value['status'], arm=arm, samples=448, sources=64,
                          gate_sha256=value['gate_sha256'], f0_1=value['f0_1'], f0_2=value['f0_2'],
                          f1_allowed=value['f1_allowed'], local_statistical_calls=0)
        elif args.kind == 'gate':
            failure = output / 'final-gate-launch/failure.json'
            if failure.exists():
                value = read(failure)
                record.update(verified_result_status=value['status'], stage=value['stage'], guard=value['guard'],
                              sealed_gate_exists=value['sealed_gate_exists'])
        el'''
assert source.count(marker) == 1
source = source.replace(marker, branch + marker.lstrip())
target.write_text(source)
py_compile.compile(str(target), doraise=True)
shutil.copyfile(target, dest / target.name)
shutil.copyfile(__file__, dest / Path(__file__).name)
record = dict(utc=utc(), status='PREPARED_ORIGINAL_GATE_JSON_COLLECTOR', documents=documents,
              original_collector_sha256=source_hash, collector_sha256=sha(target),
              transport_only=True, new_jobs=0, local_statistical_calls=0, tests_executed=0,
              metric_calls=0, gpu_hours=0, scientific_gate_changes=0,
              scope='Original complete 64-source gate summary and nineteen owner audits only; retain failures and all source receipts. No audio or raw metric tree transfer.')
(dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
progress('RESULT v23/final gate collector prepared without scientific execution; evidence=' + str(dest / 'receipt.json'))
checkpoint('v23 prepare bounded final F0 gate result collection',
           'Continue original render/score owners; bind each full-support gate only after all nineteen score receipts. Use the prepared gate collector for original JSON reports; no rescoring or local analysis.', [dest])
print(json.dumps(dict(status=record['status'], receipt=str(dest / 'receipt.json'))), flush=True)
