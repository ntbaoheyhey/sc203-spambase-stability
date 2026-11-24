"""Preserve an import-time failure before launching the prepared model runtime."""
from common import *
ctx=launch('streaming-score-import-failure',__file__,parameters=dict(
    failed_command='PYTHONPATH=scripts/v16:src .qa/v16-metrics311/bin/python scripts/v16/test_b1_streaming_scores.py',
    metric_calls=0,official_audio_read=False,new_gpu_hours=0))
dest=OUT/'streaming-score-import-failure';dest.mkdir()
source=Path('scripts/v16/test_b1_streaming_scores.py')
raw=(OUT/'local-only/b1-streaming-score-controls.log').read_text()
assert "No module named 'torch'" in raw
assert not (OUT/'b1-streaming-score-controls-launch.json').exists()
put(dest/'result.json',dict(utc=now(),status='FAIL',stage='import before experiment launch',
    reason='Metrics-only environment has no torch; existing v14-device model runtime is required',
    traceback=redact(raw),source=artifact(source),experiment_started=False,
    metric_calls=0,new_gpu_hours=0,original_duration_seconds=None))
record(ctx,'v16_streaming_score_import_failure',[dest/'result.json',source],status='FAIL')
