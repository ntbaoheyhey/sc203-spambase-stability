"""Build and submit one private, offline, budget-bounded panel attempt."""

import argparse
import base64
import io
import subprocess
import zipfile
from pathlib import Path

from sonic_refine.common import now, read_json, sha, write_json
from sonic_panel.kaggle_accounts import authenticate, sources_for


def main(args):
    root = Path("outputs/v5_panel_20261106T025157Z")
    phase = args.phase
    mapping = read_json(args.asset_map) if args.asset_map else None
    datasets, sources = sources_for(args.account, mapping, args.resume_kernel, args.resume_dataset)
    if bool(args.resume_sha) != bool(args.resume_kernel or args.resume_dataset):
        raise ValueError("A carry source and verified carry hash must be provided together")
    if args.resume_archive and (not args.resume_dataset or Path(args.resume_archive).name != args.resume_archive):
        raise ValueError("A resume archive requires a personal dataset and a single filename")
    if mapping:
        for ref in datasets:
            proof_path = mapping.get("receipts", {}).get(ref)
            # Carry uses its own verification and may be supplied separately.
            if ref == args.resume_dataset:
                proof_path = args.resume_dataset_receipt
            if not proof_path:
                raise ValueError("Personal datasets require verified privacy and inventory receipts")
            proof = read_json(proof_path)
            if proof["dataset"] != ref or proof["account"] != args.account or proof["status"] != "verified_private":
                raise ValueError("Personal dataset receipt does not match the requested asset")
    out = root / "submissions" / args.slug
    if out.exists():
        raise ValueError("Attempt already prepared. Reconcile its remote state before retrying")
    if not args.slug.startswith("sc203-v5-") or not 600 <= args.hard_seconds <= 7200:
        raise ValueError("Use a v5 attempt with a timeout of at most two hours")
    if Path(args.suffix).name != args.suffix:
        raise ValueError("Output suffix must be a single directory name")
    if subprocess.check_output(["git", "status", "--porcelain"]).strip():
        raise ValueError("Commit the runner and amendments before submission")
    ledger = read_json(root / "b2/budget-ledger.json")
    active_path = root / phase / "active-run.json"
    if active_path.exists():
        active = read_json(active_path)
        if active["status"] not in {"COMPLETE", "ERROR", "CANCELLED"}:
            raise ValueError("Reconcile the active attempt before submitting another")
        if not active.get("budget_charged") or active.get("pending_verification", True):
            raise ValueError("Charge and verify the previous attempt before submitting another")
    maximum_charge = 2 * args.hard_seconds / 3600
    reserve = ledger.get("b3_reserved_t4_hours", ledger["b3_reserved_t4_hours_initial"])
    if phase == "b3":
        reserve = 0
        if args.entry != "sonic_panel.b2":
            raise ValueError("Held-out must use the verified configurable panel runner")
        previous = read_json(root / "b2/active-run.json")
        if previous.get("pending_verification", True) or previous["status"] != "COMPLETE":
            raise ValueError("Finish and verify B2 before held-out submission")
        cp3 = root / "b2/cp3-lock.json"
        lock = read_json(cp3)
        spec = read_json(args.spec)
        if (lock["status"] != "verified_selected" or spec.get("phase") != "b3"
                or spec["cp3_lock_sha256"] != sha(cp3)):
            raise ValueError("Held-out submission requires the locked CP3 selections")
    if args.entry == "sonic_panel.b2":
        projection = read_json(ledger["projection_path"])
        expected_decision = "within_cap_conditional_b3" if phase == "b2" else "within_cap"
        if (sha(ledger["projection_path"]) != ledger["projection_sha256"]
                or projection["decision"] != expected_decision
                or abs(projection["remaining_phase_t4_hours"] - ledger["remaining_phase_t4_hours"]) > 1e-9
                or projection["projected_remaining_total_t4_hours"] > ledger["remaining_phase_t4_hours"]):
            raise ValueError("A verified within-cap projection is required before sweep submission")
    if maximum_charge > ledger["remaining_phase_t4_hours"] - reserve:
        raise ValueError("Attempt would exceed the phase budget or B3 reserve")
    out.mkdir(parents=True)
    paths = [Path(name) for name in subprocess.check_output(["git", "ls-files"], text=True).splitlines()
             if name.startswith(("src/sonic_refine/", "src/sonic_panel/", "vendor/sonicmaster/"))]
    paths += [Path(name) for name in ["docs/v5/PREREG_v5.md", "docs/v5/PREREG_v5.sha256",
              "docs/v5/AMENDMENTS.md", "configs/kaggle/manifest_research.jsonl",
              "scripts/kaggle/requirements.txt"]]
    identity = {"commit": subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip(),
                "files": {str(path): sha(path) for path in sorted(paths)}}
    write_json(out / "code_identity.json", identity)
    stream = io.BytesIO()
    with zipfile.ZipFile(stream, "w", zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(paths):
            archive.write(path, str(path))
        archive.write(out / "code_identity.json", "run-input/code_identity.json")
        input_manifest = root / ("b1" if phase == "b2" else "b3") / "input_manifest.json"
        archive.write(input_manifest, "run-input/input_manifest.json")
        archive.write(args.spec, "run-input/spec.json")
        if phase == "b3":
            archive.write(cp3, "run-input/cp3-lock.json")
    bundle = out / "bundle.zip"
    bundle.write_bytes(stream.getvalue())
    script = Path("scripts/v5/kaggle_panel_run.py").read_text()
    substitutions = {"__BUNDLE_BASE64__": base64.b64encode(stream.getvalue()).decode(),
                     "__BUNDLE_SHA256__": sha(bundle), "__ATTEMPT_ID__": args.suffix,
                     "__OUTPUT_SUFFIX__": args.suffix, "__ENTRY_MODULE__": args.entry}
    for old, new in substitutions.items():
        script = script.replace(old, new)
    job_args = ["--spec", "run-input/spec.json", *args.job_arg]
    script = script.replace("JOB_ARGS = []", f"JOB_ARGS = {job_args!r}")
    script = script.replace("HARD_SECONDS = 1800", f"HARD_SECONDS = {args.hard_seconds}")
    script = script.replace("MERGE_MODULE = None", f"MERGE_MODULE = {args.merge!r}")
    script = script.replace("RESUME_SHA256 = None", f"RESUME_SHA256 = {args.resume_sha!r}")
    script = script.replace("RESUME_ARCHIVE_NAME = None", f"RESUME_ARCHIVE_NAME = {args.resume_archive!r}")
    script = script.replace('PHASE = "b2"', f"PHASE = {phase!r}")
    if mapping and mapping.get("offline_archive"):
        script = script.replace("OFFLINE_ARCHIVE_NAME = None", f"OFFLINE_ARCHIVE_NAME = {mapping['offline_archive']!r}")
    if phase == "b3":
        audio_bundle = read_json(root / "b3/audio-bundle.json")
        script = script.replace('AUDIO_ARCHIVE_NAME = "SC203_development.bin"',
                                f"AUDIO_ARCHIVE_NAME = {audio_bundle['filename']!r}")
        script = script.replace('RECOVERY_SHA256 = "4132958b57004be3849d81050bc4bf71e7a3b6a6523118894f89c1c069c27a38"',
                                f"RECOVERY_SHA256 = {audio_bundle['sha256']!r}")
    compile(script, "run.py", "exec")
    (out / "run.py").write_text(script)
    metadata = {"id": args.account + "/" + args.slug, "title": args.slug.replace("-", " "),
                "code_file": "run.py", "language": "python", "kernel_type": "script",
                "is_private": True, "enable_gpu": True, "enable_internet": False,
                "dataset_sources": datasets,
                "kernel_sources": sources, "competition_sources": []}
    if phase == "b3":
        metadata["dataset_sources"] = [datasets[0], audio_bundle["dataset"], *datasets[2:]]
        if audio_bundle["dataset"].split("/")[0] != args.account:
            raise ValueError("Held-out audio must belong to the selected personal account")
    write_json(out / "kernel-metadata.json", metadata)
    write_json(out / "build.json", {"utc": now(), "commit": identity["commit"],
               "bundle_sha256": sha(bundle), "spec_sha256": sha(args.spec),
               "resume_sha256": args.resume_sha, "resume_kernel": args.resume_kernel,
               "resume_dataset": args.resume_dataset, "account": args.account,
               "script_sha256": sha(out / "run.py"), "maximum_t4_hours": maximum_charge})
    if not args.push:
        print(out)
        return
    api = authenticate(args.account)

    quota = api.quota_view()
    gpu = quota.gpu_quota
    available = (gpu.total_time_allowed - gpu.time_used - gpu.time_reserved).total_seconds() / 3600
    write_json(out / "quota-before.json", {"utc": now(), "account": args.account, "available_hours": available,
               "used_hours": gpu.time_used.total_seconds() / 3600,
               "reserved_hours": gpu.time_reserved.total_seconds() / 3600,
               "refresh_utc": str(quota.quota_refresh_time)})
    if available < maximum_charge:
        raise ValueError("Wait for sufficient Kaggle quota")
    intent = {"utc": now(), "kernel": metadata["id"], "account": args.account, "attempt_id": args.suffix,
              "status": "submission_pending", "script_sha256": sha(out / "run.py")}
    write_json(out / "submission-intent.json", intent)
    write_json(active_path, intent)
    response = api.kernels_push(str(out), timeout=str(args.hard_seconds), acc="NvidiaTeslaT4")
    write_json(out / "submission.json", {"utc": now(), "response": response.to_dict()})
    remote = out / "remote"
    api.kernels_pull(metadata["id"], str(remote), metadata=True)
    actual = read_json(remote / "kernel-metadata.json")
    if not actual["is_private"] or actual["enable_internet"] or not actual["enable_gpu"]:
        raise ValueError("Remote privacy or offline GPU settings differ")
    if actual["id"] != metadata["id"]:
        raise ValueError("Remote notebook belongs to a different account")
    for key in ("dataset_sources", "kernel_sources"):
        if sorted(actual[key]) != sorted(metadata[key]):
            raise ValueError("Remote asset references differ from the submitted sources")
    if sha(remote / actual["code_file"]) != sha(out / "run.py"):
        raise ValueError("Remote source differs from submitted code")
    intent.update(status=api.kernels_status(metadata["id"]).status.name,
                  remote_identity_verified=True, hard_seconds=args.hard_seconds)
    write_json(active_path, intent)
    print(intent)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--slug", required=True)
    parser.add_argument("--suffix", required=True)
    parser.add_argument("--spec", type=Path, required=True)
    parser.add_argument("--entry", choices=("sonic_panel.preflight", "sonic_panel.b2"), required=True)
    parser.add_argument("--phase", choices=("b2", "b3"), default="b2")
    parser.add_argument("--hard-seconds", type=int, default=1800)
    parser.add_argument("--job-arg", action="append", default=[])
    parser.add_argument("--merge")
    parser.add_argument("--resume-kernel")
    parser.add_argument("--resume-dataset")
    parser.add_argument("--resume-dataset-receipt", type=Path)
    parser.add_argument("--resume-archive")
    parser.add_argument("--account", default="aajayagh")
    parser.add_argument("--asset-map", type=Path)
    parser.add_argument("--resume-sha")
    parser.add_argument("--push", action="store_true")
    main(parser.parse_args())
