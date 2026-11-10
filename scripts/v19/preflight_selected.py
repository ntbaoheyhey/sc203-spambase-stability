"""Verify the immutable v18 freeze and canonical scorer without test scoring."""
import importlib.metadata
import json
import os
from pathlib import Path
import time
import traceback
from common import OUT, artifact, now, read, redact, stop
from metadata import committed, fresh


def main():
    stop()
    assert read(OUT/'v19/part-a-result.json')['status'] in ('COMPLETE','STOPPED')
    assert not (OUT/'b1-selected-test').exists()
    assert not (OUT/'local-only/b1-selected-test').exists()
    root=OUT/'v19/selected-preflight';root.mkdir(exist_ok=True)
    dest=root/f'{len(list(root.iterdir())):04d}';dest.mkdir()
    fresh(dest/'intent.json',dict(utc=now(),pid=os.getpid(),source=artifact(__file__),
        official_audio_read=False,metric_calls=0))
    start=time.monotonic()
    try:
        import torch
        from threadpoolctl import threadpool_limits
        from v18_freeze import V18Freeze
        frozen=V18Freeze()
        from b1_selected_execution import capacity
        from b1_streaming_scores import numeric_runtime
        from pq_baseline_audit import prepare_model
        from b1_clap_runtime import load_clap_v2
        from b1_collected_evidence import digest
        limits=threadpool_limits(limits=2);torch.set_num_threads(2);torch.manual_seed(20261108)
        os.environ.update(HF_HUB_OFFLINE='1',TRANSFORMERS_OFFLINE='1')
        canonical=read(frozen.canonical['path'])
        storage=capacity()
        predictor,pq=prepare_model();clap,clap_pin=load_clap_v2()
        assert numeric_runtime()==canonical['numeric']
        assert pq==canonical['pq'] and clap_pin==canonical['clap']
        fixed=OUT/'local-only/b1-official-fixed'
        scorer=read(fixed/'scores/binding.json')
        assert scorer==read(OUT/'b1-official-fixed/runtime.json')['scorer']
        assert scorer['pq']==pq and scorer['clap']==clap_pin
        assert scorer['numeric_runtime']==numeric_runtime()
        assert {n:importlib.metadata.version(n) for n in scorer['packages']}==scorer['packages']
        renderer=read(fixed/'renders/binding.json')
        assert renderer['manifest']==frozen.rows
        for row in frozen.rows:
            desc=row['audio']['clean']
            spec=dict(source_sha256=desc['sha256'],support_frames=1320960,
                sample_rate=44100,channels=2,subtype='PCM_16',
                exporter=renderer['sources']['scripts/v16/b1_execution.py'])
            p=fixed/'renders/references'/digest(spec)/'result.json'
            saved=read(p)
            assert saved['specification']==spec
            # No official waveform is opened in this preflight.
            assert Path(saved['audio']['path']).is_file()
        assert read(OUT/'v19/selected-fixtures/0000/result.json')['status']=='PASS'
        frozen.verify()
        limits.restore_original_limits()
        outcome=dict(status='PASS',freeze=frozen.registration,canonical=frozen.canonical,
            frozen_implementation_count=len(frozen.document['implementations']),
            legacy_analysis_sources_unchanged_since_freeze=frozen.additional,
            environment_packages=frozen.document['environment']['packages'],
            canonical_model_identity_verified=True,canonical_numeric_runtime_verified=True,
            storage=storage,original_test_references=1400,official_audio_read=False,
            metric_calls=0,model_inference_calls=0,new_gpu_hours=0,scientific_label='EXPLORATORY')
    except BaseException as exc:
        outcome=dict(status='FAIL',error=redact(str(exc)),traceback=redact(traceback.format_exc()),
            official_audio_read=False,metric_calls=0,new_gpu_hours=0)
    outcome.update(utc=now(),wall_seconds=time.monotonic()-start)
    fresh(dest/'result.json',outcome)
    print(json.dumps(outcome),flush=True)
    if outcome['status']!='PASS':raise SystemExit(1)


if __name__=='__main__':main()
