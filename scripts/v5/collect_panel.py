"""Wait for a bounded panel attempt, fetch evidence, and charge its GPU budget."""

import argparse
import subprocess
import sys
import time
from pathlib import Path

from sonic_refine.common import now, read_json, sha, write_json
from sonic_panel.kaggle_accounts import authenticate


def main(wait, phase="b2"):
    root = Path("outputs/v5_panel_20261106T025157Z")
    active_path = root / phase / "active-run.json"
    active = read_json(active_path)
    kernel, attempt = active["kernel"], active["attempt_id"]
    account = active.get("account", kernel.split("/")[0])
    if account != kernel.split("/")[0]:
        raise ValueError("Active account differs from kernel owner")
    api = authenticate(account)

    while True:
        status = api.kernels_status(kernel).status.name
        if status != active["status"]:
            print(f"{kernel}: {status}", flush=True)
        active.update(status=status, checked_utc=now())
        write_json(active_path, active)
        if status in {"COMPLETE", "ERROR", "CANCELLED"}:
            break
        if not wait:
            print(active)
            return
        time.sleep(60)
    destination = root / phase / "downloads" / attempt
    prefix = f"outputs/{root.name}/{phase}/{attempt}/"
    if not (destination / "transfer.json").exists():
        subprocess.run([sys.executable, "scripts/v5/fetch_output.py", "--kernel", kernel,
                        "--out", str(destination), "--prefix", prefix], check=True)
    evidence = destination / prefix
    session = read_json(evidence / "session.json")
    quota = api.quota_view()
    gpu = quota.gpu_quota
    quota_record = {"utc": now(), "account": account, "refresh_utc": str(quota.quota_refresh_time),
                    "used_hours": gpu.time_used.total_seconds() / 3600,
                    "remaining_hours": (gpu.total_time_allowed - gpu.time_used).total_seconds() / 3600,
                    "reserved_hours": gpu.time_reserved.total_seconds() / 3600}
    write_json(destination / "quota-after.json", quota_record)
    ledger_path = root / "b2/budget-ledger.json"
    ledger = read_json(ledger_path)
    entries = ledger.setdefault("attempts", {})
    if attempt not in entries:
        before = read_json(root / "submissions" / kernel.split("/")[-1] / "quota-before.json")
        if before.get("account", "aajayagh") != account:
            raise ValueError("Quota snapshots belong to different accounts")
        api_delta = None
        if "used_hours" in before and before["refresh_utc"] == quota_record["refresh_utc"]:
            api_delta = max(0.0, quota_record["used_hours"] - before["used_hours"])
        # Count both T4s and use the API delta when it records extra allocation time.
        charged = max(session["conservative_t4_hours"], api_delta or 0.0)
        entries[attempt] = {"kernel": kernel, "account": account, "charged_t4_hours": charged,
                            "api_quota_delta_hours": api_delta,
                            "session_sha256": sha(evidence / "session.json"),
                            "status": status, "evidence": str(evidence)}
        ledger["charged_t4_hours"] += charged
        ledger["remaining_phase_t4_hours"] = ledger["phase_cap_t4_hours"] - ledger["charged_t4_hours"]
        ledger["utc"] = now()
        write_json(ledger_path, ledger)
    elif entries[attempt]["session_sha256"] != sha(evidence / "session.json"):
        raise ValueError("Attempt was charged using different evidence")
    verified = False
    if active.get("verification"):
        receipt = Path(active["verification"])
        verified = receipt.exists() and sha(receipt) == active["verification_sha256"]
    active.update(evidence=str(evidence), budget_charged=True, pending_verification=not verified)
    write_json(active_path, active)
    print({"status": status, "evidence": str(evidence),
           "charged_t4_hours": entries[attempt]["charged_t4_hours"],
           "remaining_phase_t4_hours": ledger["remaining_phase_t4_hours"],
           "quota": quota_record}, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--wait", action="store_true")
    parser.add_argument("--phase", choices=("b2", "b3"), default="b2")
    args = parser.parse_args()
    main(args.wait, args.phase)
