"""Configuration propagation with tiny CPU arrays; never load a checkpoint."""
import numpy as np

from msr_lab import models, study_audio
from msr_lab.runlog import resolve_config


def test_study_backend_passes_resolved_wpe_and_chunk(monkeypatch):
    captured = {}
    class Store:
        def __init__(self, **kwargs):
            captured.update(kwargs)
    def fixture_wpe(x, audio_config):
        captured['wpe'] = audio_config
        return x
    monkeypatch.setattr(study_audio, 'ModelStore', Store)
    monkeypatch.setattr(study_audio, 'wpe', fixture_wpe)
    backend = study_audio.Backend({'device': 'cpu', 'chunk_seconds': 2, 'wpe_taps': 4})
    x = np.ones((2, 16), dtype=np.float32)
    assert backend('W', x, 'fixture', 'vocals') is x
    assert captured['audio_config']['chunk_seconds'] == 2
    assert captured['wpe']['wpe_taps'] == 4
    assert captured['wpe']['wpe_delay'] == 3


def test_configurable_guard_emits_observed_feature():
    class Store:
        audio_config = resolve_config({'audio': {'guard_drop_db': 5}})['audio']
        def run(self, name, x):
            return x*0.2
    x = np.ones((2, 16), dtype=np.float32)
    events = []
    store = Store()
    y, guarded = models.dereverb_with_guard(store, x, event_callback=events.append)
    assert guarded and np.array_equal(x, y)
    assert events[0]['drop_db'] > events[0]['guard_drop_db'] == 5
    store.audio_config['guard_drop_db'] = 20
    y, guarded = models.dereverb_with_guard(store, x)
    assert not guarded and np.allclose(y, x*0.2)


def test_overlap_override_preserves_identity_and_changes_window_count():
    x = np.arange(32, dtype=np.float32).reshape(2, 16)
    counts = []
    for overlap in [0.25, 0.75]:
        calls = []
        def forward(y):
            calls.append(y.shape)
            return y
        y = models.overlap_add(forward, x, chunk=8, audio_config={'overlap': overlap})
        assert np.allclose(x, y)
        counts.append(len(calls))
    assert counts[1] > counts[0]
