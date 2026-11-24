"""Inspect the actual HTSAT inputs and repeat CLAP inference on selected DEV_FIT clips."""
import csv
import inspect
import sys
from pathlib import Path


def main(spec, out):
    root = Path.cwd().parent / 'input'
    assert Path.cwd().parts == (Path.cwd().anchor, 'kaggle', 'working') and root.is_dir()
    for name, code in spec['files'].items():
        path = Path(name)
        assert name.startswith('src/lanes/c3/') and '..' not in path.parts
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(code)
    sys.path.insert(0, str(Path.cwd()))
    from src.lanes.c3.eval.scorer_v33 import FRAMES, RATE, configure_runtime
    pins = configure_runtime(spec['account'], full=True)
    import numpy as np
    import torch
    from src.lanes.c3.devfit32_batch_v34 import load_quality_model, waveform_reader
    from src.lanes.c3.fad_k4_v34 import original_vectors

    vectors = original_vectors(root, spec)
    off_arm = 'IAD_SONIC_w0000'
    keys = sorted(spec['rows'])
    assert len(keys) == 224 and set(keys) == set(spec['waveforms'])
    prior_l2 = {key: np.linalg.norm(vectors[key, off_arm] - vectors[key, 'S']) for key in keys}
    largest = max(keys, key=prior_l2.get)
    prescribed = '1683638_deg7'
    read = waveform_reader(root, RATE, FRAMES)
    torch.set_num_threads(2)
    model = load_quality_model('clap', pins['metric_pins'])

    # Observe the normalized int16 values passed to HTSAT by the pinned scorer.
    # This avoids reconstructing the resampler, crop boundaries or rounding rule.
    inputs = []
    def capture(module, args):
        tensor = args[0]['waveform'].detach().cpu().numpy()
        assert tensor.shape == (3, 480000) and np.isfinite(tensor).all()
        codes = np.rint(tensor.astype(np.float64) * 32767).astype(np.int16)
        assert np.array_equal((codes / 32767.).astype(np.float32), tensor)
        inputs.append(codes)

    branch = inspect.getclosurevars(model).nonlocals['branch']
    handle = branch.register_forward_pre_hook(capture)
    output = []
    try:
        for key in dict.fromkeys((prescribed, largest)):
            waveform_pins = spec['waveforms'][key]
            labels = ('off', 'S_FLOAT', 'S_PCM16', 'S_PCM16_repeat')
            embeddings = {'prior_off': vectors[key, off_arm], 'prior_S': vectors[key, 'S']}
            codes = {}
            for label in labels:
                pin = waveform_pins[label.removesuffix('_repeat')]
                inputs.clear()
                embeddings[label] = np.asarray(model(read(pin).astype(np.float64)))
                assert embeddings[label].shape == (512,) and np.isfinite(embeddings[label]).all()
                codes[label], = inputs
            comparisons = [('prior_off','prior_S'), ('off','S_FLOAT'), ('off','S_PCM16'),
                           ('S_FLOAT','S_PCM16'), ('S_PCM16','S_PCM16_repeat'),
                           ('prior_off','off'), ('prior_S','S_PCM16')]
            for left, right in comparisons:
                a, b = embeddings[left], embeddings[right]
                changes = [None] * 3
                if left in codes and right in codes:
                    changes = np.count_nonzero(codes[left] != codes[right], axis=1).tolist()
                output.append(dict(row_id=key, source_id=spec['rows'][key]['source_id'],
                                   prescribed_pcm_clip=key == prescribed, largest_prior_l2=key == largest,
                                   n_screened=224, n_sources_screened=32, left=left, right=right,
                                   embedding_l2=float(np.linalg.norm(a-b)), support_frames=FRAMES,
                                   n_int16=1440000 if changes[0] is not None else None,
                                   int16_different=sum(changes) if changes[0] is not None else None,
                                   window1=changes[0], window2=changes[1], window3=changes[2]))
    finally:
        handle.remove()
    out.mkdir(exist_ok=True)
    with (out / 'clap_probe.csv').open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=output[0])
        writer.writeheader()
        writer.writerows(output)
    print('Selected', prescribed, largest, 'rows', len(output), flush=True)
