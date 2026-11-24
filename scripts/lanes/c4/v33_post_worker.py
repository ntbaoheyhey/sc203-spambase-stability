"""Apollo configuration 2 on the exact C3 SM5 output; no configuration search."""
import hashlib
import json
import os
from pathlib import Path
import sys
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
    import numpy as np
    import soundfile as sf
    import torch
    torch.set_num_threads(2); torch.manual_seed(0)
    assert torch.cuda.device_count() == 1 and "T4" in torch.cuda.get_device_name(0)
    pin = json.loads(Path("src/lanes/c4/baselines/apollo_pins.json").read_text())
    base = Path("src/lanes/c4/baselines/vendor/apollo")
    for row in pin["files"]:
        assert sha(base/row["path"]) == row["sha256"]
    weight = next(row for row in pin["model"]["files"] if row["rfilename"] == "pytorch_model.bin")
    checkpoint = mounted("c4-apollo-smoke/pytorch_model.bin", weight["lfs"]["sha256"])
    assert checkpoint.stat().st_size == weight["lfs"]["size"]
    sys.path.insert(0, str(base.resolve()))
    import inference as upstream
    config = pin["profiles"]["published_chunk"]
    chunk, overlap, padding = upstream.resolve_chunking(config["chunk_seconds"], config["overlap_seconds"], config["chunk_pad_seconds"])
    model = upstream.look2hear.models.BaseModel.from_pretrain(str(checkpoint),
                                                            sr=44100, win=20, feature_dim=256, layer=6).to("cuda:0").eval()
    out = Path(spec.get("output_dir", "c4-v33-post")); out.mkdir(exist_ok=False)
    rows = []; support = manifest["waveform"]["frames"]
    for row in manifest["rows"]:
        source_pin = row["inputs"]["S"]
        source = mounted(source_pin["path"], source_pin["sha256"])
        assert sf.info(source).subtype == source_pin["subtype"]
        value, sr = sf.read(source, dtype="float32", always_2d=True)
        assert sr == 44100 and value.shape == (source_pin["frames"], 2) and np.isfinite(value).all()
        input_pcm_hash = hashlib.sha256(value.astype("<f4").tobytes()).hexdigest()
        if source_pin.get("pcm_float32_sha256"):
            assert input_pcm_hash == source_pin["pcm_float32_sha256"]
        # Fixed model context uses the full clip; scoring alone uses the prefix.
        tensor = torch.from_numpy(value.T.copy())[None]
        with torch.inference_mode():
            restored = upstream.run_model(model, tensor, torch.device("cuda:0"), chunk_samples=chunk,
                                          overlap_samples=overlap, chunk_pad_samples=padding,
                                          chunk_batch_size=config["chunk_batch_size"])
        assert restored.shape == tensor.shape and torch.isfinite(restored).all()
        value = restored[0].detach().cpu().numpy().T[:support].copy()
        target = out/(row["pair_id"]+"-POST.wav")
        sf.write(target, value, 44100, subtype="FLOAT")
        reloaded, sr = sf.read(target, dtype="float32", always_2d=True)
        assert sr == 44100 and np.array_equal(reloaded, value)
        rows.append(dict(pair_id=row["pair_id"], source_id=row["source_id"],
                         input=dict(source_pin, pcm_float32_sha256=input_pcm_hash),
                         inference_frames=source_pin["frames"], scoring_support=[0, support],
                         output=dict(path=target.as_posix(), sha256=sha(target), frames=support, sample_rate=44100,
                                     pcm_float32_sha256=hashlib.sha256(reloaded.astype("<f4").tobytes()).hexdigest(),
                                     scoring_support=[0, support],
                                     channels=2, subtype="FLOAT", peak=float(np.abs(value).max()))))
    result = dict(status="COMPLETE_C4_V33_POST", all_pass=True, rows=rows, split="DEV_FIT", configuration=2,
                  source_hashes=spec["source_hashes"], input_manifest_sha256=spec["input_manifest_sha256"],
                  apollo_config=config, weight_sha256=weight["lfs"]["sha256"], metric_calls=0,
                  precision=dict(dtype="float32", matmul_allow_tf32=torch.backends.cuda.matmul.allow_tf32,
                                 cudnn_allow_tf32=torch.backends.cudnn.allow_tf32),
                  clean_waveform_reads=0, wall_s=time.perf_counter()-started, gpu_h=None, used_gpus=1)
    (out/"result.json").write_text(json.dumps(result, indent=2, allow_nan=False)+"\n")
