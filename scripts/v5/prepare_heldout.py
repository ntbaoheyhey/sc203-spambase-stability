"""Prepare the locked held-out run and private audio bundle after verified CP3."""

import argparse
from pathlib import Path
import zipfile

from sonic_refine.common import digest, now, read_json, read_jsonl, sha, write_json


def main(root, account="aajayagh"):
    if account not in {"aajayagh", "lquangnhtt"}:
        raise ValueError("Use a configured personal account for private held-out inputs")
    lock_path = root / "b2/cp3-lock.json"
    lock = read_json(lock_path)
    if lock["status"] != "verified_selected" or not 1 <= len(lock["selected"]) <= 2:
        raise ValueError("Held-out preparation requires verified eligible CP3 selections")
    if (sha(root / "b2/analysis/summary.json") != lock["analysis_sha256"]
            or sha(root / "b1/heldout-verification.json") != lock["heldout_verification_sha256"]):
        raise ValueError("CP3 analysis or held-out verification changed")
    rows = read_jsonl(root / "b1/heldout-manifest.jsonl")
    if digest(rows) != lock["heldout_rows_sha256"]:
        raise ValueError("Held-out manifest differs from CP3")
    source_records = read_json(root / "b1/heldout-ids-hashes.json")
    if sha(root / "b1/heldout-manifest.jsonl") != source_records["manifest_sha256"]:
        raise ValueError("Held-out manifest differs from the verified audio list")
    out = root / "b3"
    if (out / "heldout-spec.json").exists():
        raise ValueError("Held-out specification already exists. Preserve the original lock")
    files = {}
    for record in source_records["records"]:
        for filename, expected in record["sha256"].items():
            path = root / "b1/heldout-audio" / record["id"] / filename
            if sha(path) != expected:
                raise ValueError("Held-out audio changed after disjointness verification")
            files[f"audio/{record['id']}/{filename}"] = expected
    write_json(out / "input_manifest.json", {"files": files,
               "heldout_ids_hashes_sha256": sha(root / "b1/heldout-ids-hashes.json"),
               "cp3_lock_sha256": sha(lock_path)})
    methods = [{"run_id": "baseline", "config": lock["baseline_config"]}, *lock["selected"]]
    runs = []
    for method in methods:
        for seed in (203, 1203, 2203):
            runs.append({"run_id": f"{method['run_id']}_seed_{seed}",
                         "method": method["run_id"], "config": method["config"],
                         "config_sha256": digest(method["config"]), "generation_seed": seed,
                         "repeat": method["run_id"] == "baseline"})
    sweep = read_json(root / "b2/sweep-spec.json")
    spec = {"phase": "b3", "rows": rows, "runs": runs,
            "baseline_config": lock["baseline_config"], "parent_run_id": lock["b2_carry_sha256"],
            "cp3_lock_sha256": sha(lock_path), "scientific_files": sweep["scientific_files"],
            "input_manifest_sha256": sha(out / "input_manifest.json")}
    for filename, expected in spec["scientific_files"].items():
        if sha(filename) != expected:
            raise ValueError("Scientific recipe changed before held-out preparation")
    bundle_dir = out / "audio-dataset"
    bundle_dir.mkdir(parents=True, exist_ok=True)
    archive_path = bundle_dir / "SC203_v5_heldout.bin"
    if archive_path.exists():
        raise ValueError("Preserve the existing held-out audio archive")
    with zipfile.ZipFile(archive_path, "w", compression=zipfile.ZIP_STORED) as archive:
        for filename in sorted(files):
            source = root / "b1/heldout-audio" / Path(filename).relative_to("audio")
            archive.write(source, "heldout/" + filename)
    dataset = account + "/sc203-v5-heldout-20261106"
    write_json(bundle_dir / "dataset-metadata.json", {
        "id": dataset, "title": "SC203 v5 locked held-out audio 20261106",
        "licenses": [{"name": "other"}],
        "description": "Private research input from the pinned SonicMasterDataset held-out selection. Original dataset and source-audio terms apply."})
    write_json(out / "audio-bundle.json", {"utc": now(), "filename": archive_path.name,
               "path": str(archive_path), "sha256": sha(archive_path), "dataset": dataset,
               "status": "prepared_local_pending_private_upload",
               "cp3_lock_sha256": sha(lock_path)})
    write_json(out / "heldout-spec.json", spec)
    print({"status": "prepared_local", "sources": len(rows), "runs": len(runs),
           "spec_sha256": sha(out / "heldout-spec.json"), "audio_sha256": sha(archive_path)})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path("outputs/v5_panel_20261106T025157Z"))
    parser.add_argument("--account", default="aajayagh")
    args = parser.parse_args()
    main(args.root, args.account)
