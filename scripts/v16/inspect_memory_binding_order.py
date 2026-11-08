"""Diagnose process import-order identity without scoring or changing a cache."""
from common import *
import copy
import traceback
import torch
from threadpoolctl import threadpool_limits
from b1_memory_selection import MemorySelection
from pq_baseline_audit import prepare_model


def main():
    ctx = launch('memory-binding-import-order', __file__, parameters=dict(
        hypothesis='Torch-first import reproduces existing runtime pool order',
        model_calls=0, official_audio_read=False, cache_changed=False))
    dest = OUT/'memory-binding-import-order'
    dest.mkdir()
    put(dest/'intent.json', dict(utc=now(), parameters=ctx['parameters'],
        original=artifact(OUT/'local-only/b1-memory-selection-controls/execution/binding.json')))
    limits = threadpool_limits(limits=2)
    torch.set_num_threads(2)
    torch.manual_seed(20261108)
    os.environ.update(HF_HUB_OFFLINE='1', TRANSFORMERS_OFFLINE='1')
    predictor, model = prepare_model()
    fixture = read(OUT/'b1-file-execution-controls/fixture.json')
    class Inspect(MemorySelection):
        def write(self, path, value):
            if path.name == 'binding.json':
                old = read(path)
                differences = {k: dict(before=old.get(k), after=value.get(k))
                               for k in set(old)|set(value) if old.get(k) != value.get(k)}
                put(dest/'comparison.json', dict(exact_match=not differences, differences=differences,
                    candidate_binding_sha256=hashlib.sha256(json.dumps(value,sort_keys=True).encode()).hexdigest()))
                if differences:
                    raise RuntimeError('Runtime identity differs; no cache changed')
            return super().write(path,value)
    result = {}
    try:
        engine = Inspect(OUT/'local-only/b1-memory-selection-controls/execution',
            rows=fixture['rows'], paths=fixture['paths'], input_pins=fixture['input_pins'],
            predictor=predictor, model_coverage=model, support_frames=131072, scope='synthetic')
        engine.close()
        result = dict(status='PASS', exact_binding_matches=True)
    except BaseException as exc:
        result = dict(status='DIAGNOSTIC_DIFFERENCE', error_type=type(exc).__name__, message=redact(str(exc)))
    result.update(model_calls=0, official_audio_read=False, cache_changed=False, utc=now())
    put(dest/'result.json',result)
    record(ctx,'v16_memory_binding_import_order',[p for p in dest.iterdir() if p.is_file()],status=result['status'])
    print(json.dumps(result))


if __name__ == '__main__':
    main()
