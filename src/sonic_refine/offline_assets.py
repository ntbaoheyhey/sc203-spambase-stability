"""Resolve verified private model inputs without notebook credentials."""

import os
from pathlib import Path, PurePosixPath
from .common import MODEL_REV, TEXT_REV, VAE_REV, read_json, sha

REVISIONS = {"sonicmaster": MODEL_REV, "text": TEXT_REV, "vae": VAE_REV}
REPOSITORIES = {
    "sonicmaster": "amaai-lab/SonicMaster",
    "text": "google/flan-t5-large",
    "vae": "stabilityai/stable-audio-open-1.0",
}
REQUIRED = {
    ("sonicmaster", "model.safetensors"),
    ("text", "config.json"),
    ("text", "model.safetensors"),
    ("text", "tokenizer_config.json"),
    ("text", "spiece.model"),
    ("vae", "vae/config.json"),
    ("vae", "vae/diffusion_pytorch_model.safetensors"),
}


def resolve_offline_assets(manifest_path=None, runtime=None):
    value = manifest_path or os.environ.get("SC203_ASSET_MANIFEST")
    if not value:
        return None
    manifest_path = Path(value).resolve()
    manifest = read_json(manifest_path)
    if manifest.get("schema") != "sc203-frozen-assets-1":
        raise ValueError("Unknown offline asset schema")
    expected = {
        role: {"repo": REPOSITORIES[role], "revision": rev}
        for role, rev in REVISIONS.items()
    }
    if manifest.get("models") != expected:
        raise ValueError("Offline model revisions differ from protocol")
    root = Path(
        runtime or os.environ.get("SC203_ASSET_RUNTIME", "/kaggle/temp/sc203_frozen")
    )
    root = root / sha(manifest_path)
    seen = set()
    checked = []
    for record in manifest["files"]:
        role, relative, flat = record["role"], record["path"], record["file"]
        logical = PurePosixPath(relative)
        if (
            role not in REVISIONS
            or logical.is_absolute()
            or ".." in logical.parts
            or "\\" in relative
        ):
            raise ValueError("Unsafe offline asset path")
        if not flat or Path(flat).name != flat or "\\" in flat:
            raise ValueError("Offline input must use flat filenames")
        identity = (role, relative)
        if identity in seen:
            raise ValueError("Duplicate offline asset")
        seen.add(identity)
        source = manifest_path.parent / flat
        if source.stat().st_size != record["bytes"] or sha(source) != record["sha256"]:
            raise ValueError("Offline asset hash mismatch: " + flat)
        checked.append((source.resolve(), root / role / relative))
    if not REQUIRED <= seen:
        raise ValueError("Required offline model files are missing")
    for source, destination in checked:
        destination.parent.mkdir(parents=True, exist_ok=True)
        if destination.is_symlink() or destination.exists():
            if destination.resolve() != source:
                raise ValueError("Offline runtime path conflict")
        else:
            destination.symlink_to(source)
    return {
        "checkpoint": str(root / "sonicmaster/model.safetensors"),
        "text": str(root / "text"),
        "vae": str(root / "vae"),
        "model_revision": MODEL_REV,
        "text_revision": TEXT_REV,
        "vae_revision": VAE_REV,
        "offline_manifest_sha256": sha(manifest_path),
    }
