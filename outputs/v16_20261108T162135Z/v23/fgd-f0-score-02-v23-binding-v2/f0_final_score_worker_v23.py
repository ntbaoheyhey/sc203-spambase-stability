"""Stage original evidence and invoke unchanged certified F0 scorers on Kaggle."""
import json
from pathlib import Path
import time


def main(spec, started):
    from sonic_panel.fgd_contracts import pinned_json, sha256_file
    from stage_original_metadata_v22 import restore
    from train_ec_owner_v22 import unique_pin, check_runtime
    from f0_eval_transport_v22 import stage_final, validate_final
    import torch

    out = Path('final-score-launch')
    out.mkdir(exist_ok=False)

    def write(name, value):
        with (out / name).open('x') as stream:
            json.dump(value, stream, indent=2, allow_nan=False)
            stream.write('\n')

    stage = 'source-runtime-and-session'
    try:
        assert not Path('STOP').exists() and not torch.cuda.is_available()
        assert sha256_file(__file__) == spec['orchestration_sha256']
        certificate = pinned_json(spec['original_native_certificate'])
        assert certificate['status'] == 'PASS_ORIGINAL_DEV_NATIVE_IO_PROFILE'
        assert certificate['tests'] == 112
        assert certificate['source_hashes'] == spec['source_hashes']
        for name, digest in dict(spec['source_hashes'], **spec['metric_source_hashes']).items():
            assert sha256_file(name) == digest, name
        runtime = json.loads(Path('offline-bootstrap/result.json').read_text())
        check_runtime(runtime, spec['account'])
        assert runtime['runtime'] == certificate['runtime']
        envelope = pinned_json(spec['execution_feasibility'])
        timing = pinned_json(envelope['original_timing'])
        assert timing['sources'] == 1 and timing['samples'] == 7
        assert timing['status'] == 'COMPLETE_FIXED_TRAIN_DEV_BASELINES'
        assert envelope['sample_seconds_bound'] >= 2 * timing['wall_s'] / 7
        assert envelope['samples'] == len(spec['rows'])
        assert envelope['projected_session_seconds'] + envelope['finalization_seconds_bound'] <= 43200
        torch.set_num_threads(2)
        proof = pinned_json(spec['metadata_certification'])
        assert proof['status'] == 'PASS_PINNED_BINARY_EVIDENCE'
        pins = {p['name']: p for p in proof['files']}
        stage = 'original-baseline-metadata-and-seals'
        staging = {}
        for label, archive, members in [('baseline', 'baseline-original-metadata.bin', 'baseline-members.json'),
                                       ('f0', 'f0-gate-evidence.bin', 'f0-members.json')]:
            ap, lp = pins[archive], pins[members]
            staging[label] = restore(unique_pin('/kaggle/input', ap['name'], ap), ap,
                                     unique_pin('/kaggle/input', lp['name'], lp), lp, Path.cwd())
            assert staging[label]['files'] == proof['first'][label]['files']
        stage = 'final-checkpoint-and-original-render'
        staged = stage_final(spec['training_owner_ref'], spec['arm'], spec, '/kaggle/input', Path.cwd())
        final = validate_final(spec['arm'], spec)
        assert time.monotonic() - started < envelope['setup_seconds_bound']
        binding = pinned_json(spec['runtime_bootstrap'])
        assert binding['original_certificate'] == spec['original_native_certificate']
        assert binding['new_test_execution'] is False
        write('intent.json', dict(arm=spec['arm'], partition_index=spec['partition_index'],
              checkpoint=final, staging=staging, checkpoint_stage=staged,
              source_hashes=spec['source_hashes'], metric_source_hashes=spec['metric_source_hashes'],
              render_owners=spec['render_owners'], model_calls=0, metric_calls=0))
        stage = 'certified-original-scorer'
        if spec['arm'] == 'DFT':
            from sonic_panel.dft_f0_execution import score_main
            result = score_main(spec, session_started=started)
        else:
            from sonic_panel.fgd_f0_scoring import main as score_main
            result = score_main(spec)
        write('result.json', dict(status='COMPLETE_ORIGINAL_FINAL_F0_SCORE', arm=spec['arm'],
              partition_index=spec['partition_index'], samples=result['samples'], sources=result['sources'],
              runtime=runtime['runtime'], session_wall_seconds=time.monotonic()-started,
              training_steps=0, new_inference_calls=0, gpu_hours=0, fresh_test=False,
              result_sha256=sha256_file(spec['arm'].lower() + '-f0-scored/result.json')))
        print(json.dumps(dict(status='COMPLETE_ORIGINAL_FINAL_F0_SCORE', arm=spec['arm'],
                              partition_index=spec['partition_index'], samples=result['samples'])), flush=True)
    except BaseException as exc:
        write('failure.json', dict(status='PRESERVED_F0_SCORE_FAILURE', stage=stage,
              error_type=type(exc).__name__, guard=str(exc)[:1000],
              metric_calls='inspect original intents and seals', training_steps=0, gpu_hours=0,
              session_wall_seconds=time.monotonic()-started))
        raise
