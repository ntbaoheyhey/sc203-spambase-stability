"""Exactly two predeclared D3 variants on the C3 DEV_FIT vocal panel."""
import hashlib
import json
import os
from pathlib import Path
import random
import time
from sonicmaster_cli_worker import mounted, sha


def main(spec):
    assert (Path("/")/"kaggle/input").is_dir()
    started = time.perf_counter()
    os.environ["CUDA_VISIBLE_DEVICES"] = "0"
    for name, expected in spec["source_hashes"].items():
        assert sha(name) == expected
    from src.lanes.c4.baselines.v33_contract import validate_fit, canonical_hash
    manifest = validate_fit(spec["input_manifest"])
    assert canonical_hash(manifest) == spec["input_manifest_sha256"]
    rows = [row for row in manifest["rows"] if row.get("vocal_panel") is True]
    assert rows, "C3 must identify the vocal panel before the probe"
    from src.lanes.c4.eval.extractors import prepare_runtime
    pin = json.loads(Path("src/lanes/c4/eval/separator_pins.json").read_text())
    bundle = json.loads(Path("src/lanes/c4/eval/separator_sources.json").read_text())
    _, runtime = prepare_runtime(pin, bundle)
    from v33_model_runtime import setup_sm5
    checkpoint, env = setup_sm5(pin["runtime_sha256"])
    return render_prepared(spec, manifest, rows, pin, runtime, checkpoint, env, started, Path("c4-v33-d3"))


def render_prepared(spec, manifest, rows, pin, runtime, checkpoint, env, started, out):
    """Render with the original D3 numerical path in one isolated T4 process."""
    from v33_model_runtime import run_sm5
    import numpy as np
    import soundfile as sf
    import torch
    from src.lanes.c4.baselines.v33_precision import validate_precision
    validate_precision(manifest["sm5_precision"])
    from demucs.pretrained import get_model
    from demucs.apply import apply_model
    from src.lanes.c4.baselines.v33_transforms import compose_d3, residual, wave
    torch.set_num_threads(2)
    random.seed(0); np.random.seed(0); torch.manual_seed(0)
    assert torch.cuda.device_count() == 1 and "T4" in torch.cuda.get_device_name(0)
    separator = get_model("htdemucs").eval()
    out.mkdir(exist_ok=False)
    support = manifest["waveform"]["frames"]
    results = []
    for row in rows:
        folder = out/row["pair_id"]; folder.mkdir()
        inputs, vocals, input_receipts = {}, {}, {}
        separator.to("cuda:0")
        for arm in ("X", "S"):
            source_pin = row["inputs"][arm]
            source = mounted(source_pin["path"], source_pin["sha256"])
            assert sf.info(source).subtype == source_pin["subtype"]
            value, sr = sf.read(source, dtype="float32", always_2d=True)
            assert sr == 44100 and value.shape == (source_pin["frames"], 2)
            input_pcm_hash = hashlib.sha256(value.astype("<f4").tobytes()).hexdigest()
            if source_pin.get("pcm_float32_sha256"):
                assert input_pcm_hash == source_pin["pcm_float32_sha256"]
            input_receipts[arm] = dict(source_pin, pcm_float32_sha256=input_pcm_hash)
            # Restore the full C3 clip, including its final partial SM5 chunk.
            # Cropping before inference changes overlap/carry inside scored support.
            inputs[arm] = wave(value.copy())
            tensor = torch.from_numpy(inputs[arm].T.copy()).to("cuda:0")
            ref = tensor.mean(0); mean, std = ref.mean(), ref.std()
            assert std > 0, "Silent input needs explicit C3 diagnosis; no arbitrary scale"
            # Same seed for each invocation; deterministic input-independent shift policy.
            random.seed(0); np.random.seed(0); torch.manual_seed(0)
            with torch.inference_mode():
                stems = apply_model(separator, ((tensor-mean)/std)[None], device="cuda:0",
                                    shifts=1, split=True, overlap=0.25, progress=False, num_workers=0)[0]
                vocal = (stems*std+mean)[separator.sources.index("vocals")]
            vocals[arm] = vocal.detach().cpu().numpy().T.copy()
            wave(vocals[arm])
            del tensor, stems, vocal
        separator.to("cpu"); torch.cuda.empty_cache()
        accompaniment = residual(inputs["X"], vocals["X"])
        identity = float(np.max(np.abs(vocals["X"].astype(np.float64)+accompaniment-inputs["X"])))
        assert identity <= 1e-6
        native_stems = {}
        for label, value in (("vocal_X", vocals["X"]), ("vocal_S", vocals["S"]),
                             ("accompaniment_X", accompaniment)):
            target = folder/(label+"_native.wav")
            sf.write(target, value, 44100, subtype="FLOAT")
            native_stems[label] = dict(path=target.as_posix(), sha256=sha(target))
        restored = {}; observations = {}
        for label, stem in (("vocal", vocals["X"]), ("accompaniment", accompaniment)):
            source = folder/(label+"_input.wav")
            sf.write(source, stem, 44100, subtype="FLOAT")
            restored[label], observations[label] = run_sm5(source, folder/(label+"_sm5.wav"),
                                                          row["prompt"], checkpoint, env,
                                                          manifest["sm5_precision"])
        variants = compose_d3(inputs["S"], vocals["S"], restored["vocal"], restored["accompaniment"])
        outputs = {}
        for label, value in variants.items():
            assert value.shape == inputs["S"].shape
            value = value[:support].copy()
            target = folder/(label+".wav")
            sf.write(target, value, 44100, subtype="FLOAT")
            reloaded, sr = sf.read(target, dtype="float32", always_2d=True)
            assert sr == 44100 and np.array_equal(reloaded, value)
            outputs[label] = dict(path=target.as_posix(), sha256=sha(target), frames=support, channels=2,
                                  pcm_float32_sha256=hashlib.sha256(reloaded.astype("<f4").tobytes()).hexdigest(),
                                  scoring_support=[0, support],
                                  sample_rate=44100, subtype="FLOAT", peak=float(np.abs(value).max()))
        record = dict(pair_id=row["pair_id"], source_id=row["source_id"], inputs=input_receipts,
                      outputs=outputs, prompt=row["prompt"], seed=0, separator_identity_max_error=identity,
                      sm5=observations, native_stems=native_stems,
                      inference_frames=len(inputs["S"]), scoring_support=[0, support])
        results.append(record)
        (folder/"record.json").write_text(json.dumps(record, indent=2, allow_nan=False)+"\n")
    result = dict(status="COMPLETE_C4_V33_D3", all_pass=True, rows=results, split="DEV_FIT",
                  source_hashes=spec["source_hashes"], input_manifest_sha256=spec["input_manifest_sha256"],
                  variants=["SEP_SM", "SEP_SM_V"], separator_weights=pin["demucs_checkpoints"],
                  separator_settings=dict(shifts=1, split=True, overlap=0.25, segment="author_default", seed=0),
                  runtime=runtime, wall_s=time.perf_counter()-started, gpu_h=None, used_gpus=1,
                  separator_precision=dict(dtype="float32", matmul_allow_tf32=torch.backends.cuda.matmul.allow_tf32,
                                           cudnn_allow_tf32=torch.backends.cudnn.allow_tf32),
                  metric_calls=0, clean_waveform_reads=0, verdict="C3_SCORING_REQUIRED")
    (out/"result.json").write_text(json.dumps(result, indent=2, allow_nan=False)+"\n")
