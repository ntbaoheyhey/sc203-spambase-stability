"""Bind certified original F0 renderers to a final checkpoint on Kaggle only."""
import json
from pathlib import Path
import time


def main(spec, started):
    from sonic_panel.fgd_contracts import pinned_json, sha256_file
    from stage_original_metadata_v22 import restore
    from train_ec_owner_v22 import unique_pin, check_runtime
    from f0_eval_transport_v22 import stage_final, validate_final
    import torch

    out = Path('final-render-launch')
    out.mkdir(exist_ok=False)

    def write(name, value):
        with (out / name).open('x') as stream:
            json.dump(value, stream, indent=2, allow_nan=False)
            stream.write('\n')

    stage = 'certified-source-and-session'
    try:
        assert not Path('STOP').exists() and not torch.cuda.is_available()
        assert sha256_file(__file__) == spec['orchestration_sha256']
        certificate = pinned_json(spec['original_native_certificate'])
        assert certificate['status'] == 'PASS_ORIGINAL_DEV_NATIVE_IO_PROFILE'
        assert certificate['tests'] == 112 and certificate['sources'] == 64 and certificate['samples'] == 448
        assert certificate['source_hashes'] == spec['source_hashes']
        for name, digest in spec['source_hashes'].items():
            assert sha256_file(name) == digest, name
        runtime = json.loads(Path('offline-bootstrap/result.json').read_text())
        check_runtime(runtime, spec['account'])
        assert runtime['runtime'] == certificate['runtime']
        torch.set_num_threads(2)
        torch.backends.cudnn.benchmark = False
        proof = pinned_json(spec['metadata_certification'])
        assert proof['status'] == 'PASS_PINNED_BINARY_EVIDENCE'
        pins = {p['name']: p for p in proof['files']}
        stage = 'original-metadata'
        staging = {}
        for label, archive, members in [('baseline', 'baseline-original-metadata.bin', 'baseline-members.json'),
                                       ('f0', 'f0-gate-evidence.bin', 'f0-members.json')]:
            ap, lp = pins[archive], pins[members]
            staging[label] = restore(unique_pin('/kaggle/input', ap['name'], ap), ap,
                                     unique_pin('/kaggle/input', lp['name'], lp), lp, Path.cwd())
            assert staging[label]['files'] == proof['first'][label]['files']
        stage = 'final-checkpoint'
        staged = stage_final(spec['training_owner_ref'], spec['arm'], spec, '/kaggle/input', Path.cwd())
        final = validate_final(spec['arm'], spec)
        models = {key: dict(path=str(unique_pin('/kaggle/input', pin['name'], pin)), sha256=pin['sha256'])
                  for key, pin in spec['model_files'].items()}
        active = dict(spec, **models)
        runtime_binding = pinned_json(active['runtime_bootstrap'])
        assert runtime_binding['original_certificate'] == spec['original_native_certificate']
        assert runtime_binding['source_hashes'] == certificate['source_hashes']
        assert runtime_binding['new_test_execution'] is False
        envelope = pinned_json(active['execution_feasibility'])
        plan = pinned_json(spec['whole_source_plan'])
        job = next(j for j in plan['jobs'] if j['index'] == spec['partition_index'])
        assert set(job['sample_ids']) == {r['id'] for r in spec['rows']}
        original_bound = job['envelopes'][spec['arm']]
        for key in ('samples', 'setup_seconds_bound', 'sample_seconds_bound', 'finalization_seconds_bound',
                    'projected_session_seconds', 'session_limit_seconds', 'device', 't4_count'):
            assert envelope[key] == original_bound[key]
        io = next(g for g in certificate['groups'] if g['index'] == job['index'])
        assert io['samples'] == len(spec['rows'])
        assert certificate['bootstrap_and_setup_seconds'] + io['verification_seconds'] < envelope['setup_seconds_bound']
        assert time.monotonic() - started < envelope['setup_seconds_bound']
        write('intent.json', dict(arm=spec['arm'], partition_index=spec['partition_index'], final=final,
              staging=staging, checkpoint_stage=staged, spec=active, model_calls=0, metric_calls=0))
        stage = 'certified-original-renderer'
        if spec['arm'] == 'DFT':
            from sonic_panel.dft_f0_execution import render_main
        else:
            from sonic_panel.fgd_f0_render import main as render_main
        result = render_main(active, session_started=started)
        write('result.json', dict(status='COMPLETE_ORIGINAL_FINAL_F0_RENDER', arm=spec['arm'],
              partition_index=spec['partition_index'], samples=result['samples'], sources=result['sources'],
              checkpoint=final, runtime=runtime['runtime'], session_wall_seconds=time.monotonic()-started,
              training_steps=0, metric_calls=0, gpu_hours=0, fresh_test=False))
        print(json.dumps(dict(status='COMPLETE_ORIGINAL_FINAL_F0_RENDER', arm=spec['arm'],
                              partition_index=spec['partition_index'], samples=result['samples'])), flush=True)
    except BaseException as exc:
        write('failure.json', dict(status='PRESERVED_F0_RENDER_FAILURE', stage=stage,
              error_type=type(exc).__name__, guard=str(exc)[:1000], metric_calls=0,
              training_steps=0, gpu_hours=0, session_wall_seconds=time.monotonic()-started))
        raise
