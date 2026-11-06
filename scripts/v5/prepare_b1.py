"""Select and hash new held-out sources without computing any model scores."""

import argparse
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed
import hashlib
from pathlib import Path
import shutil
import time
import urllib.error
import urllib.request

import soundfile as sf

from sonic_panel.b0 import validation_subset
from sonic_refine.common import DATA_REV, digest, now, read_json, read_jsonl, sha, write_json, write_jsonl
from sonic_refine.data import catalog, load_audio, viewer_row


def choose_heldout(rows, excluded):
    eligible = [row for row in rows if row["official_split"] == "test"
                and row["source_id"] not in excluded and row["group"] in {"EQ", "Dynamics"}
                and len(row["specifics"]) == 1 and not row["hidden_clipping"]
                and row["clip_end"] - row["clip_start"] == 30
                and row["input_sr"] == row["gt_sr"] == 44100]
    by_attribute = defaultdict(lambda: defaultdict(list))
    by_source = defaultdict(list)
    for row in eligible:
        by_attribute[row["specifics"][0]][row["source_id"]].append(row)
        by_source[row["source_id"]].append(row)
    if len(by_source) < 128:
        raise ValueError(f"Only {len(by_source)} unused eligible sources")
    selected, used = [], set()
    for attribute in sorted(by_attribute, key=lambda key: (len(by_attribute[key]), key)):
        sources = sorted(by_attribute[attribute], key=lambda sid: digest([6203, "heldout", attribute, sid]))
        available = [sid for sid in sources if sid not in used]
        for sid in available[:8]:
            row = min(by_attribute[attribute][sid], key=lambda item: digest([6203, "variant", item["id"]]))
            selected.append(dict(row, split="heldout_pending"))
            used.add(sid)
    for sid in sorted(by_source, key=lambda sid: digest([6203, "heldout", sid])):
        if len(selected) == 128:
            break
        if sid not in used:
            row = min(by_source[sid], key=lambda item: digest([6203, "variant", item["id"]]))
            selected.append(dict(row, split="heldout_pending"))
            used.add(sid)
    return selected, {"eligible_sources": len(by_source),
                      "available_sources_by_attribute": {key: len(value) for key, value in by_attribute.items()}}


def fetch_audio(row, root):
    folder = root / row["id"]
    folder.mkdir(parents=True, exist_ok=True)
    receipt = folder / "audio.json"
    if receipt.exists():
        saved = read_json(receipt)
        if saved["row_sha256"] != digest(row) or any(sha(folder / key) != value for key, value in saved["sha256"].items()):
            raise ValueError("Existing held-out receipt changed")
        return saved
    for attempt in range(8):
        try:
            time.sleep(1)
            remote = viewer_row(row)
            hashes, pcm_hashes = {}, {}
            for key, name in [("input_flac", "input.flac"), ("gt_flac", "target.flac")]:
                temporary = folder / (name + ".part")
                with urllib.request.urlopen(remote[key][0]["src"], timeout=120) as response, temporary.open("wb") as stream:
                    shutil.copyfileobj(response, stream)
                with sf.SoundFile(temporary) as audio:
                    if (audio.samplerate, audio.channels, audio.frames) != (44100, 2, 1323000):
                        raise ValueError("Unexpected held-out audio format")
                temporary.replace(folder / name)
                hashes[name] = sha(folder / name)
                pcm_hashes[name] = hashlib.sha256(load_audio(folder / name).tobytes()).hexdigest()
            result = {"source_id": row["source_id"], "id": row["id"], "revision": DATA_REV,
                      "row_sha256": digest(row), "sha256": hashes, "pcm_sha256": pcm_hashes,
                      "metrics_computed": False}
            write_json(receipt, result)
            return result
        except urllib.error.HTTPError as exc:
            if exc.code not in {429, 500, 502, 503, 504} or attempt == 7:
                raise
            delay = max(30, min(300, 15 * 2 ** attempt))
            retry_after = exc.headers.get("Retry-After", "")
            if retry_after.isdigit():
                delay = max(delay, int(retry_after))
            print(f"Retry {row['id']} after HTTP {exc.code}, waiting {delay}s", flush=True)
            time.sleep(delay)
        except (OSError, TimeoutError):
            if attempt == 7:
                raise
            time.sleep(min(120, 2 ** attempt))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--metadata", type=Path, required=True)
    parser.add_argument("--history", type=Path, nargs="+", required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    out = args.out
    if out.is_absolute() or out.parts[0] != "outputs" or ".." in out.parts:
        raise ValueError("Use a relative v5 output directory")
    out.mkdir(parents=True, exist_ok=True)
    metadata_receipt = read_json(args.metadata / "receipt.json")
    for item in metadata_receipt["files"]:
        if sha(args.metadata / item["path"]) != item["sha256"]:
            raise ValueError("Metadata hash mismatch")
    rows, _ = catalog(args.metadata)
    row_by_id = {row["id"]: row for row in rows}
    excluded = set()
    inputs = {}
    for filename in ["configs/kaggle/manifest.jsonl", "configs/kaggle/manifest_research.jsonl"]:
        excluded.update(row["source_id"] for row in read_jsonl(filename))
        inputs[filename] = sha(filename)
    historical_hashes = defaultdict(set)
    historical_pcm = defaultdict(set)
    checked_audio = set()
    for root in args.history:
        for receipt in sorted(root.rglob("audio.json")):
            row_id = receipt.parent.name
            if row_id not in row_by_id:
                continue
            excluded.add(row_by_id[row_id]["source_id"])
            record = read_json(receipt)
            for filename, checksum in record["sha256"].items():
                historical_hashes[checksum].add(row_by_id[row_id]["source_id"])
                path = receipt.parent / filename
                if path.exists() and checksum not in checked_audio:
                    if sha(path) != checksum:
                        raise ValueError("Historical audio hash mismatch")
                    pcm = hashlib.sha256(load_audio(path).tobytes()).hexdigest()
                    historical_pcm[pcm].add(row_by_id[row_id]["source_id"])
                    checked_audio.add(checksum)
    selected, overview = choose_heldout(rows, excluded)
    manifest = out / "heldout-manifest.jsonl"
    if manifest.exists() and read_jsonl(manifest) != selected:
        raise ValueError("Held-out selection changed during resume")
    write_jsonl(manifest, selected)
    validation = validation_subset(read_jsonl("configs/kaggle/manifest_research.jsonl"), 64)
    write_jsonl(out / "validation-manifest.jsonl", validation)
    write_json(out / "selection.json", {"utc": now(), "dataset_revision": DATA_REV,
               "metadata_receipt_sha256": sha(args.metadata / "receipt.json"), "historical_manifests": inputs,
               "excluded_source_ids": sorted(excluded), "heldout_manifest_sha256": sha(manifest),
               "n_sources": len(selected), "attributes": dict(Counter(row["specifics"][0] for row in selected)),
               "selection_uses_scores": False, "historical_audio_files_hashed": len(checked_audio), **overview})
    completed = []
    with ThreadPoolExecutor(max_workers=1) as pool:
        futures = [pool.submit(fetch_audio, row, out / "heldout-audio") for row in selected]
        for future in as_completed(futures):
            completed.append(future.result())
            write_json(out / "heldout-progress.json", {"utc": now(), "completed": len(completed),
                       "expected": len(selected), "metrics_computed": False})
            print(f"Held-out hashes {len(completed)}/{len(selected)}", flush=True)
    seen_files, seen_pcm = {}, {}
    for record in completed:
        for filename, checksum in record["sha256"].items():
            pcm = record["pcm_sha256"][filename]
            if checksum in historical_hashes or pcm in historical_pcm:
                raise ValueError(f"Held-out duplicates historical audio for {record['id']}")
            if seen_files.get(checksum, record["source_id"]) != record["source_id"] or seen_pcm.get(pcm, record["source_id"]) != record["source_id"]:
                raise ValueError("Held-out contains duplicate audio across sources")
            seen_files[checksum], seen_pcm[pcm] = record["source_id"], record["source_id"]
    completed.sort(key=lambda item: item["source_id"])
    write_json(out / "heldout-ids-hashes.json", {"status": "disjoint_verified_unscored", "records": completed,
               "manifest_sha256": sha(manifest), "n_sources": len(completed), "metrics_computed": False})


if __name__ == "__main__":
    main()
