"""Prepare a private Kaggle input from authorized, pinned HF files; no tokens saved."""

from pathlib import Path
import fnmatch
import hashlib
import json
import os
import shutil
import sys

from huggingface_hub import HfApi, hf_hub_download
from huggingface_hub.utils import disable_progress_bars

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
from sonic_refine.common import MODEL_REV, TEXT_REV, VAE_REV, sha, write_json  # noqa: E402

SPECS = {
    "sonicmaster": ("amaai-lab/SonicMaster", MODEL_REV, ["model.safetensors"]),
    "text": (
        "google/flan-t5-large",
        TEXT_REV,
        [
            "config.json",
            "model.safetensors",
            "tokenizer*",
            "special_tokens_map.json",
            "spiece.model",
        ],
    ),
    "vae": (
        "stabilityai/stable-audio-open-1.0",
        VAE_REV,
        ["vae/config.json", "vae/diffusion_pytorch_model.safetensors"],
    ),
}


def main():
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    disable_progress_bars()
    api = HfApi(token=os.environ.get("HF_TOKEN"))
    manifest = {"schema": "sc203-frozen-assets-1", "models": {}, "files": []}
    for role, (repo, revision, patterns) in SPECS.items():
        info = api.model_info(repo, revision=revision, files_metadata=True)
        if info.sha != revision:
            raise ValueError("Remote revision mismatch")
        manifest["models"][role] = {"repo": repo, "revision": revision}
        selected = [
            f
            for f in info.siblings
            if any(fnmatch.fnmatch(f.rfilename, p) for p in patterns)
            or f.rfilename.lower()
            in {
                "license",
                "license.md",
                "license.txt",
                "notice",
                "notice.txt",
                "readme.md",
            }
        ]
        print(
            json.dumps(
                {
                    "model": role,
                    "files": len(selected),
                    "bytes": sum(f.size or 0 for f in selected),
                }
            ),
            flush=True,
        )
        for file in selected:
            name = file.rfilename
            flat = role + "__" + name.replace("/", "__")
            dest = out / flat
            expected = file.lfs.sha256 if file.lfs else None
            valid = dest.exists() and dest.stat().st_size == file.size
            if valid and expected:
                valid = sha(dest) == expected
            if not valid:
                cached = hf_hub_download(
                    repo,
                    name,
                    revision=revision,
                    cache_dir=ROOT / ".qa/hf-cache",
                    token=os.environ.get("HF_TOKEN"),
                )
                partial = dest.with_suffix(dest.suffix + ".part")
                shutil.copyfile(cached, partial)
                partial.replace(dest)
            actual = sha(dest)
            if expected and actual != expected:
                raise ValueError("Remote LFS hash mismatch: " + name)
            if not expected:
                raw = dest.read_bytes()
                git_hash = hashlib.sha1(
                    b"blob " + str(len(raw)).encode() + b"\0" + raw
                ).hexdigest()
                if git_hash != file.blob_id:
                    raise ValueError("Remote Git blob mismatch: " + name)
            manifest["files"].append(
                {
                    "role": role,
                    "path": name,
                    "file": flat,
                    "bytes": dest.stat().st_size,
                    "sha256": actual,
                }
            )
            print(
                json.dumps(
                    {"ready": flat, "bytes": dest.stat().st_size, "sha256": actual}
                ),
                flush=True,
            )
    write_json(out / "SC203_ASSETS.json", manifest)
    write_json(
        out / "dataset-metadata.json",
        {
            "id": "aajayagh/sc203-frozen-assets-20261104",
            "title": "SC203 Frozen Assets 20261104",
            "licenses": [{"name": "other"}],
            "description": "Private research input: pinned SonicMaster, Flan-T5 and authorized Stable Audio Open VAE. Original licenses and model cards are included; their separate terms continue to apply. Contains no credentials. Not a public redistribution.",
        },
    )
    print("ASSETS_READY", flush=True)


if __name__ == "__main__":
    main()
