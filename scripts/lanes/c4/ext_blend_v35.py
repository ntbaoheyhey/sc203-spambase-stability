"""Render the C1-163 blend on Kaggle. Only the published X and S are opened."""
import hashlib
import json
import re
import time
from pathlib import Path

from dispatch_io import write_json
from sonicmaster_cli_worker import sha


FREEZE = "314f0566aab60d1fef38d19a3b8d8a14ba8e7362"
DESIGN = "b869ec0ad0330e5d3a6e713b0846dfc15d08cb41"
LEVELS = (0, 5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 60, 70, 80, 90, 100)
RATE = 44100
FULL = 1323000
SUPPORT = 1320960
OUT = "c4-ext-blend"


def checked_locator(loc):
    if not isinstance(loc, dict) or not re.fullmatch(r"[\w.-]+/[\w.-]+", loc.get("ref", "")):
        raise ValueError(f"Invalid Kaggle output locator: {loc}")
    if any(part in (".", "..") for part in loc["ref"].split("/")):
        raise ValueError("Expected a Kaggle owner and kernel slug")
    path = loc.get("path")
    if (type(loc.get("version")) is not int or loc["version"] < 1 or not isinstance(path, str)
            or not path or Path(path).is_absolute() or ".." in Path(path).parts):
        raise ValueError(f"Invalid version or relative path: {loc}")
    if "sha256" in loc and not re.fullmatch("[a-f0-9]{64}", loc["sha256"]):
        raise ValueError(f"Invalid sha256 for {path}")
    return loc


def identity(loc):
    return loc["ref"], loc["version"], loc["path"]


def same_file(left, right):
    return (identity(left) == identity(right)
            and not (left.get("sha256") and right.get("sha256") and left["sha256"] != right["sha256"]))


def check_release(release, design, shard, expected, *, development=False):
    if release.get("design_commit") != design or release.get("shard_id") != shard:
        raise ValueError("C3 shard or design commit differs")
    if release.get("status") not in ("PARTIAL", "FINAL") or not release.get("rows"):
        raise ValueError("Missing C3 shard status or rows")
    by_id = {}
    for row in release["rows"]:
        rid = row["row_id"]
        if rid not in expected or rid in by_id or not re.fullmatch(r"[\w-]+", rid):
            raise ValueError(f"Unexpected or duplicate row_id {rid}")
        if any(row[k] != expected[rid][k] for k in ("source_id", "effect", "prompt")):
            raise ValueError(f"Recipe mismatch for {rid}")
        status = row["status"]
        if status not in ("READY", "PENDING", "ERROR") or not isinstance(row["reason"], str):
            raise ValueError(f"Invalid status or reason for {rid}")
        if (status == "READY") != (row["reason"] == ""):
            raise ValueError(f"Reason does not match status for {rid}")
        if release["status"] == "FINAL" and status == "PENDING":
            raise ValueError(f"FINAL still has pending row {rid}")
        for key in (("x", "s") if development else ("x", "s", "latent")):
            if status == "READY" or row[key] is not None:
                checked_locator(row[key])
        by_id[rid] = row
    if release["status"] == "FINAL" and by_id.keys() != expected.keys():
        raise ValueError("FINAL does not cover every expected row_id")
    return by_id


def mount_path(root, loc):
    owner, slug = loc["ref"].split("/")
    options = (root / "notebooks" / owner / slug, root / "kernels" / owner / slug, root / slug)
    hits = [base / loc["path"] for base in options if (base / loc["path"]).is_file()]
    if not hits:
        # Some Kaggle images use an extra mount namespace. A hash can disambiguate a legacy mount.
        hits = [p for p in root.rglob(loc["path"]) if p.is_file()
                and (slug in p.relative_to(root).parts or loc.get("sha256"))]
    if loc.get("sha256"):
        hits = [p for p in hits if sha(p) == loc["sha256"]]
    if len(hits) != 1:
        raise ValueError(f"Expected one mounted file for {identity(loc)}, found {len(hits)}")
    return hits[0]


def prefix(root, loc, role):
    import numpy as np
    import soundfile as sf
    path = mount_path(root, loc)
    with sf.SoundFile(path) as source:
        if ((source.samplerate, source.frames, source.channels, source.subtype)
                != (RATE, FULL, 2, "PCM_16") or source.format != {"x": "FLAC", "s": "WAV"}[role]):
            raise ValueError(f"Wrong {role} representation: {identity(loc)}")
        pcm = source.read(SUPPORT, dtype="float32", always_2d=True)
    if pcm.shape != (SUPPORT, 2) or not np.isfinite(pcm).all():
        raise ValueError(f"Invalid scored samples in {identity(loc)}")
    return pcm


def pcm_hash(samples):
    return hashlib.sha256(samples.astype("<f4", copy=False).tobytes()).hexdigest()


def output_row(row, level, status, audio=None, reason="", **extra):
    return dict(row_id=row["row_id"], source_id=row["source_id"], alpha=level / 100,
                status=status, audio=audio, alias_of={0: "S", 100: "X"}.get(level),
                reason=reason, **extra)


def render_row(root, out, row, output_ref):
    import numpy as np
    import soundfile as sf
    from src.lanes.c4.baselines.v33_transforms import mix_samples
    x = prefix(root, row["x"], "x").astype(np.float64)
    s = prefix(root, row["s"], "s").astype(np.float64)
    subdir = out / row["row_id"]
    subdir.mkdir(parents=True, exist_ok=True)
    records, written = [], 0
    for level in LEVELS:
        if level in (0, 100):
            # The locator describes the full original file. The PCM hash here describes only its scored prefix.
            audio = row["s" if level == 0 else "x"]
            digest = pcm_hash(s if level == 0 else x)
        else:
            value = mix_samples(x, s, level / 100)
            dest = subdir / f"a{level:03}.wav"
            temp = dest.with_suffix(".part")
            sf.write(temp, value, RATE, format="WAV", subtype="FLOAT")
            check, rate = sf.read(temp, dtype="float32", always_2d=True)
            if rate != RATE or not np.array_equal(check, value):
                raise ValueError(f"FLOAT export differs for {row['row_id']} at {level}/100")
            digest = pcm_hash(check)
            temp.replace(dest)
            audio = dict(ref=output_ref, version=1, path=f"{OUT}/{row['row_id']}/{dest.name}", sha256=sha(dest))
            written += dest.stat().st_size
        records.append(output_row(row, level, "READY", audio, support_pcm_float32_sha256=digest))
    return records, written


def retained_rows(manifests, design, shard, expected):
    """Keep complete published row grids. Conflicting or truncated READY grids cannot be reused."""
    retained = {}
    for manifest in manifests:
        if (manifest["design_commit"], manifest["shard_id"], manifest["freeze_commit"]) != (design, shard, FREEZE):
            raise ValueError("Resume input belongs to another design, shard or grid")
        groups = {}
        for item in manifest["rows"]:
            if item["status"] == "READY":
                groups.setdefault(item["row_id"], []).append(item)
        for rid, items in groups.items():
            if rid not in expected or len(items) != len(LEVELS):
                raise ValueError(f"Incomplete or out-of-shard READY grid for {rid}")
            pair = manifest["source_inputs"][rid]
            items = sorted(items, key=lambda r: r["alpha"])
            for level, item in zip(LEVELS, items):
                alias = {0: "S", 100: "X"}.get(level)
                if (item["alpha"] != level / 100 or item["source_id"] != expected[rid]["source_id"]
                        or item["alias_of"] != alias or not re.fullmatch("[0-9a-f]{64}", item["support_pcm_float32_sha256"])):
                    raise ValueError(f"Unexpected published row or alpha for {rid}")
                checked_locator(item["audio"])
                if alias and item["audio"] != pair[alias.lower()]:
                    raise ValueError(f"Published alias does not identify its input for {rid}")
            saved = (pair, items)
            if rid in retained and retained[rid] != saved:
                raise ValueError(f"Conflicting previously published grid for {rid}")
            retained[rid] = saved
    return retained


def render(spec, release, previous, root, out):
    expected = spec["expected"]
    design, shard = spec["design_commit"], spec["shard_id"]
    inputs = check_release(release, design, shard, expected, development=spec["split"] == "DEV_FIT")
    done = retained_rows(previous, design, shard, expected)
    reused = len(done)
    written = 0

    def save(status):
        records = []
        for rid, recipe in expected.items():
            if rid in done:
                records.extend(done[rid][1])
            else:
                row = inputs.get(rid)
                state = row["status"] if row and row["status"] != "READY" else "PENDING"
                reason = row["reason"] if row and row["reason"] else "Awaiting input or completed render"
                records.extend(output_row(recipe, a, state, reason=reason) for a in LEVELS)
        manifest = dict(design_commit=design, shard_id=shard, status=status, kernel_ref=spec["kernel_ref"],
                        input_manifest=spec["input_manifest"], split=spec["split"], freeze_commit=FREEZE,
                        scoring_support=[0, SUPPORT], rows=records,
                        source_inputs={rid: pair for rid, (pair, _) in done.items()})
        write_json(out / "manifest.json", manifest)
        return manifest

    for rid in sorted(done.keys() & inputs.keys()):
        row = inputs[rid]
        if row["status"] != "READY" or any(not same_file(done[rid][0][k], row[k]) for k in ("x", "s")):
            raise ValueError(f"C3 changed an already rendered input for {rid}")
    for rid, row in inputs.items():
        if row["status"] != "READY" or rid in done:
            continue
        records, nbytes = render_row(root, out, row, spec["kernel_ref"])
        done[rid] = ({key: row[key] for key in ("x", "s")}, records)
        written += nbytes
        save("PARTIAL")
    return save(release["status"]), len(done) - reused, reused, written


def main(spec):
    work = Path.cwd()
    root = work.parent / "input"
    if work.name != "working" or work.parent.name != "kaggle" or not root.is_dir():
        raise RuntimeError("Render real waveforms only on Kaggle")
    if spec["design_commit"] != DESIGN or spec["freeze_commit"] != FREEZE or spec["split"] not in ("DEV_FIT", "EXT"):
        raise ValueError("Unknown grid or split")
    out = Path(OUT)
    out.mkdir(exist_ok=True)
    wall, cpu = time.perf_counter(), time.process_time()
    if spec["split"] == "EXT":
        release_path = mount_path(root, dict(spec["input_manifest"], sha256=spec["manifest_sha256"]))
        release = json.loads(release_path.read_bytes())
    else:
        release = spec["dev_release"]
    previous = list(spec["previous"])
    if (out / "manifest.json").exists():
        previous.append(json.loads((out / "manifest.json").read_text()))
    manifest, new, reused, nbytes = render(spec, release, previous, root, out)
    dev_check = None
    if spec["split"] == "DEV_FIT":
        matched = {str(round(r["alpha"] * 100)): r["support_pcm_float32_sha256"] for r in manifest["rows"]}
        if matched != spec["expected_pcm"]:
            raise ValueError("Scored PCM differs from the previously delivered DEV_FIT grid")
        again, new_again, reused_again, bytes_again = render(spec, release, [manifest], root, out)
        if again != manifest or (new_again, reused_again, bytes_again) != (0, 1, 0):
            raise ValueError("Resumed DEV_FIT grid changed")
        dev_check = dict(pcm_matches=len(matched), compared_pcm=matched, resume_new_bytes=bytes_again)
    ready = [r for r in manifest["rows"] if r["status"] == "READY"]
    aliases = sum(r["alias_of"] is not None for r in ready)
    result = dict(status="COMPLETE_C4_BLEND_GRID", all_pass=True, split=spec["split"], kernel_ref=spec["kernel_ref"],
                  design_commit=spec["design_commit"], shard_id=spec["shard_id"], manifest_status=manifest["status"],
                  n_expected_keys=len(manifest["rows"]), n_ready_keys=len(ready), n_aliases=aliases,
                  n_sources=len({r["source_id"] for r in ready}), n_rows=new+reused, n_new_rows=new,
                  n_reused_rows=reused, new_waveforms=14*new, new_waveform_bytes=nbytes, dev_check=dev_check,
                  wall_s=time.perf_counter()-wall, cpu_s=time.process_time()-cpu, gpu_h=0)
    write_json(out / "result.json", result)
    print(json.dumps({k: v for k, v in result.items() if k != "dev_check"}), flush=True)
