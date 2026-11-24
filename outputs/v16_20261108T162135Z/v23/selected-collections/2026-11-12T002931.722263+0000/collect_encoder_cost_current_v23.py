"""Reuse the pinned metadata transport for the original encoder-X cost report."""
import hashlib
from pathlib import Path

original = Path('.qa/v21/scripts/collect_f0_reports_v23.py')
source = original.read_text()
assert hashlib.sha256(source.encode()).hexdigest() == '5f960b40f94125dd3ebd84d332a50e75ac9fe775700f11580276839a08bd241e'
old = "choices=['render', 'score', 'certificate', 'audit']"
assert source.count(old) == 1
source = source.replace(old, "choices=['encoder-cost']")
old = "\nif args.kind == 'render':\n"
assert source.count(old) == 1
source = source.replace(old, """
if args.kind == 'encoder-cost':
    assert folder.name == 'encoder-x-cost-v23' and spec['account'] == 'cementtttt'
    wanted = {'offline-bootstrap/result.json', 'encoder-x-cost/intent.json',
              'encoder-x-cost/result.json', 'encoder-x-cost/failure.json'}
    wanted |= {'encoder-x-cost/' + arm + '-' + shape + '.json'
               for arm in ('fgd', 'fgd_encoder_x')
               for shape in ('training_window', 'full_inference')}
    required_complete = wanted - {'encoder-x-cost/failure.json'}
elif args.kind == 'render':
""")
old = "        if args.kind == 'render' and status == 'COMPLETE':\n"
assert source.count(old) == 1
source = source.replace(old, """        if args.kind == 'encoder-cost' and status == 'COMPLETE':
            assert required_complete <= set(urls)
            value = read(output / 'encoder-x-cost/result.json')
            assert value['status'] == 'PASS_PINNED_ENCODER_X_CPU_COST'
            assert value['source_hashes'] == inputs['source_hashes']
            assert value['model_files'] == inputs['model_files']
            assert len(value['rows']) == 4
            assert value['real_audio'] is value['weights_saved'] is False
            assert all(value[k] == 0 for k in ('training_steps', 'optimizer_steps', 'scientific_metric_calls', 'gpu_hours'))
            for row in value['rows']:
                name = row['arm'].lower() + '-' + row['shape'] + '.json'
                assert row == read(output / 'encoder-x-cost' / name)
                assert row['forward_finite'] is True
            record.update(verified_result_status=value['status'], session_wall_seconds=value['session_wall_seconds'], scientific_gate_opened=False)
        elif args.kind == 'encoder-cost':
            failure = output / 'encoder-x-cost/failure.json'
            if failure.exists():
                value = read(failure)
                record.update(verified_result_status=value['status'], stage=value['stage'], guard=value['guard'])
        elif args.kind == 'render' and status == 'COMPLETE':
""")
source = source.replace("paths = [dest]\n", "paths = [dest, original]\n")
exec(compile(source, str(original), 'exec'), globals())
