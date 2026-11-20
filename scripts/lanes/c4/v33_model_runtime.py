"""Reuse pinned SM5 assets and unchanged CLI with explicit author-FP32 flags."""
import json
import os
from pathlib import Path
import subprocess
import sys
from sonicmaster_cli_worker import mounted, sha


def setup_sm5(runtime_sha256):
    pin = json.loads(Path("src/lanes/c4/baselines/sonicmaster_pins.json").read_text())
    binding = json.loads(Path("outputs/lanes/c4/provenance/sonicmaster_cli_source_binding.json").read_text())
    for row in binding["files"]:
        if row["arm"] == "SM5":
            assert sha(row["path"]) == row["sha256"]
    runtime = mounted("k0-stage/result.json", runtime_sha256).parent
    assets = json.loads((runtime/"result.json").read_text())["assets"]
    expected = {row["sha256"]: row for row in pin["assets"]["files"]}
    verified = {}
    for row in assets:
        path = Path(row["path"])
        assert not path.is_absolute() and ".." not in path.parts
        assert row["sha256"] in expected
        source = runtime/path
        assert source.stat().st_size == row["bytes"] == expected[row["sha256"]]["bytes"]
        assert sha(source) == row["sha256"]
        verified[row["sha256"]] = source
    cache = Path("c4-v33-hub-cache").resolve()
    for role in ("text", "vae"):
        model = pin["assets"]["models"][role]
        model_root = cache/("models--"+model["repo"].replace("/", "--"))
        snapshot = model_root/"snapshots"/model["revision"]
        for digest, source in verified.items():
            item = expected[digest]
            if item["role"] == role:
                target = snapshot/item["path"]
                target.parent.mkdir(parents=True, exist_ok=True)
                if target.exists() or target.is_symlink():
                    assert target.resolve() == source.resolve()
                else:
                    target.symlink_to(source.resolve())
        (model_root/"refs").mkdir(parents=True, exist_ok=True)
        (model_root/"refs/main").write_text(model["revision"])
    checkpoint = next(verified[d] for d, item in expected.items()
                      if item["role"] == "sonicmaster" and item["path"] == "model.safetensors")
    env = dict(os.environ, HF_HUB_CACHE=str(cache), HUGGINGFACE_HUB_CACHE=str(cache),
               HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1", HF_DATASETS_OFFLINE="1")
    for key in ("HF_TOKEN", "HUGGINGFACE_TOKEN", "HUGGINGFACEHUB_API_TOKEN"):
        env.pop(key, None)
    return checkpoint, env


def run_sm5(source, target, prompt, checkpoint, env, precision):
    import numpy as np
    import soundfile as sf
    source_info = sf.info(source)
    from src.lanes.c4.baselines.v33_precision import validate_precision
    validate_precision(precision)
    observer = Path("scripts/lanes/c4/v33_sm5_observer.py")
    cli = Path("src/lanes/c4/baselines/vendor/sonicmaster/SM5/infer_single.py")
    observation = target.with_suffix(".observation.json")
    log = target.with_suffix(".log")
    precision_path = target.with_suffix(".precision.json")
    precision_path.write_text(json.dumps(precision, indent=2)+"\n")
    command = [sys.executable, str(observer), "--cli", str(cli), "--observation", str(observation),
               "--precision-json", str(precision_path), "--",
               "--ckpt", str(checkpoint), "--input", str(source), "--prompt", prompt, "--output", str(target)]
    with log.open("w") as stream:
        subprocess.run(command, env=env, stdout=stream, stderr=subprocess.STDOUT, check=True)
    record = json.loads(observation.read_text())
    assert record["status"] == "COMPLETE"
    result, sr = sf.read(target, dtype="float32", always_2d=True)
    assert sr == source_info.samplerate == 44100 and result.shape == (source_info.frames, 2)
    assert np.isfinite(result).all()
    record["output_subtype"] = sf.info(target).subtype
    assert record["output_subtype"] == "PCM_16"
    assert record["tf32"] == {"matmul": True, "cudnn": True}
    assert record["binding"]["executed_ast_unchanged"] and not record["binding"]["overrides"]
    return result, record
