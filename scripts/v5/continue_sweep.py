"""Continue verified B2 shards after an existing collector releases its predecessor.

Runs only the registered sweep and CP3 analysis. Every submission still passes the
standalone budget, identity, source, and clean-commit gates in submit_panel.py.
"""

import argparse
import fcntl
import os
from pathlib import Path
import subprocess
import time

from sonic_panel.kaggle_accounts import authenticate
from sonic_refine.common import now, read_json, sha, write_json

ROOT = Path("outputs/v5_panel_20261106T025157Z")
CONTROL = "../sonicmaster-kaggle/.qa/kaggle-control/bin/python"
SCIENCE = "../../.venv/bin/python"


def ready(root, expected):
    active = read_json(root / "b2/active-run.json")
    if active["attempt_id"] != expected:
        raise ValueError("Unexpected active attempt; preserve the other worker's state")
    if (active["status"] != "COMPLETE" or not active.get("budget_charged")
            or active.get("pending_verification", True)):
        return None
    verified = read_json(active["verification"])
    carry = Path(active["evidence"]) / "b2-carry.json"
    if (sha(active["verification"]) != active["verification_sha256"]
            or verified["status"] != "verified" or sha(carry) != verified["carry_sha256"]):
        raise ValueError("Completed attempt's verification or carry changed")
    ledger = read_json(root / "b2/budget-ledger.json")
    projection = read_json(ledger["projection_path"])
    if projection.get("carry_sha256") != verified["carry_sha256"]:
        return None  # The existing helper may still be projecting this carry.
    if (sha(ledger["projection_path"]) != ledger["projection_sha256"]
            or projection["remaining_phase_t4_hours"] != ledger["remaining_phase_t4_hours"]
            or projection["completed_clips"] != verified["completed"]):
        raise ValueError("Budget projection is inconsistent with verified evidence")
    if (verified["completed"] < 3264 and
            (projection["decision"] != "within_cap_conditional_b3"
             or projection["projected_remaining_total_t4_hours"] > ledger["remaining_phase_t4_hours"])):
        raise ValueError("Updated sweep projection exceeds the authorized phase budget")
    return active, verified, ledger


def choose_account(current, available, maximum_charge):
    for account in (current, *[name for name in ("aajayagh", "lquangnhtt") if name != current]):
        if available.get(account, 0) >= maximum_charge:
            return account
    return None


def verify_personal_mapping(root, account):
    base = root / "accounts" / account
    mapping_path = base / "asset-map.json"
    mapping = read_json(mapping_path)
    smoke = read_json(base / "remote-smoke-verification.json")
    if (mapping["account"] != account or mapping["status"] != "verified_private"
            or smoke["account"] != account or smoke["status"] != "verified_assets_cpu"
            or smoke["asset_map_sha256"] != sha(mapping_path)):
        raise ValueError("Personal assets lack the completed CPU hash verification")
    for ref, path in mapping["receipts"].items():
        proof = read_json(path)
        if (sha(path) != mapping["receipt_sha256"][ref] or proof["dataset"] != ref
                or proof["account"] != account or proof["status"] != "verified_private"
                or proof["build_sha256"] != sha(Path(path).parent / "build.json")):
            raise ValueError("Personal asset identity changed")
    return mapping_path


class Driver:
    def __init__(self, root):
        self.root = root
        self.folder = root / "b2/continuation"
        self.folder.mkdir(parents=True, exist_ok=True)
        self.environment = dict(os.environ, PYTHONPATH="src", PYTHONUNBUFFERED="1")
        self.science_environment = dict(self.environment,
            PYTHONPATH=f"{root}/b2/analysis-deps:{root}/verify-deps:src",
            OPENBLAS_NUM_THREADS="1", VECLIB_MAXIMUM_THREADS="1")

    def state(self, stage, **details):
        row = {"utc": now(), "stage": stage, **details}
        write_json(self.folder / "state.json", row)
        print(row, flush=True)

    def run(self, name, arguments, science=False):
        self.state("running_local_step", step=name)
        with (self.folder / (name + ".log")).open("a") as log:
            subprocess.run([SCIENCE if science else CONTROL, *map(str, arguments)],
                env=self.science_environment if science else self.environment,
                stdout=log, stderr=subprocess.STDOUT, check=True)

    def quota(self):
        result = {}
        for account in ("aajayagh", "lquangnhtt"):
            api = authenticate(account)
            quota = api.quota_view()
            gpu = quota.gpu_quota
            result[account] = (gpu.total_time_allowed - gpu.time_used - gpu.time_reserved).total_seconds() / 3600
        write_json(self.folder / "quota.json", {"utc": now(), "available_hours": result})
        return result

    def checkpoint(self, lock):
        path = Path("docs/v5/CHECKPOINTS.md")
        marker = "## CP3 — sweep đầy đủ đã kiểm chứng"
        if marker in path.read_text():
            raise ValueError("Preserve the recorded CP3 checkpoint")
        summary = read_json(self.root / "b2/analysis/summary.json")
        lines = ["", "", marker, "", "UTC " + now() + ". Tự chuyển bước theo A1/A8.", "",
            "Đã kiểm đủ 3264 clip của 48 cấu hình và ba baseline repeat trên 64 nguồn validation. "
            "Mỗi metric có 1000 bootstrap trial, fANOVA, PED-ANOVA, CV năm fold và sensitivity baseline.", "",
            "| Metric | Min | Max | Biên độ | SD noise | Mean CV R² |",
            "|---|---|---|---|---|---|"]
        for row in summary["metrics"]:
            lines.append("| " + row["metric"] + " | " + " | ".join(f"{row[key]:.9g}" for key in
                ("min", "max", "range", "noise_sd", "surrogate_cv_r2_mean")) + " |")
        lines += ["", "Khóa CP3: `" + sha(self.root / "b2/cp3-lock.json") + "`.",
            "Trạng thái: `" + lock["status"] + "`. Held-out chưa chấm tại thời điểm khóa.", ""]
        if lock["selected"]:
            for selected in lock["selected"]:
                config = selected["config"]
                lines.append("- `" + selected["run_id"] + "`: " + ", ".join(f"{key}={value}" for key, value in config.items()))
            lines += ["", "B3 phải được dự toán lại theo các cấu hình này và đối chiếu trần 36 T4-giờ trước khi gửi."]
        else:
            lines += ["Không có cấu hình đạt quy tắc chọn. Phase kết thúc tại CP3 theo tiền đăng ký; held-out giữ chưa chấm."]
        lines += ["", "Bảng importance và CI đầy đủ ở `docs/v5/REPORT_v5.md`; bằng chứng gốc ở `" +
                  str(self.root / "b2/analysis") + "`. Các ngưỡng khoa học giữ nguyên.", ""]
        with path.open("a") as stream:
            stream.write("\n".join(lines))
        write_json(self.folder / "cp3-checkpoint-recorded.json", {"utc": now(),
            "status": "recorded", "cp3_lock_sha256": sha(self.root / "b2/cp3-lock.json"),
            "checkpoint_sha256": sha(path), "report_sha256": sha("docs/v5/REPORT_v5.md")})

    def carry_dataset(self, account, active):
        slug = "sc203-v5-carry-" + active["attempt_id"] + "-20261106"
        folder = self.root / "accounts" / account / slug
        command = ["scripts/v5/personal_assets.py", "--account", account, "--kind", "carry",
                   "--source", active["evidence"], "--slug", slug, "--push"]
        if not (folder / "upload-intent.json").exists():
            try:
                self.run("create-carry-" + slug, command)
            except subprocess.CalledProcessError:
                if not (folder / "upload.json").exists():
                    raise  # Creation was not acknowledged. Preserve its intent.
                # Kaggle may acknowledge creation before its metadata is readable.
        # Never resubmit an ambiguous mutation. Poll the exact private dataset.
        api = authenticate(account)
        for attempt in range(60):
            try:
                status = api.dataset_status(account + "/" + slug)
            except Exception as exc:
                code = getattr(getattr(exc, "response", None), "status_code", None)
                if code not in {403, 404, 429, 500, 502, 503, 504}:
                    raise RuntimeError("Private carry status request failed") from None
                status = "metadata_pending"
            if status == "ready":
                break
            self.state("waiting_carry_metadata", account=account, dataset=slug, poll=attempt)
            time.sleep(30)
        else:
            raise RuntimeError("Private carry metadata is still unavailable; reconcile before retry")
        if not (folder / "verified.json").exists():
            self.run("verify-carry-" + slug, command)
        proof = read_json(folder / "verified.json")
        if proof["status"] != "verified_private" or proof["account"] != account:
            raise ValueError("Private carry verification failed")
        return ["--resume-dataset", account + "/" + slug, "--resume-dataset-receipt",
                folder / "verified.json", "--resume-archive", "SC203_v5_carry.bin"]

    def continue_from(self, predecessor):
        self.state("waiting_predecessor", attempt=predecessor)
        # Another helper owns the predecessor. Do not collect, verify, or submit it.
        while True:
            active = read_json(self.root / "b2/active-run.json")
            if active["attempt_id"] == predecessor:
                current = ready(self.root, predecessor)
                if current:
                    break
                if active["status"] in {"ERROR", "CANCELLED"}:
                    raise RuntimeError("The predecessor did not complete successfully")
            elif active["attempt_id"] != "sweep-a" + str(int(predecessor.split("-a")[-1]) - 1):
                raise RuntimeError("Another continuation changed the active attempt")
            time.sleep(30)
        submitted = 0
        while submitted < 8:
            active, verified, ledger = current
            if verified["completed"] == 3264:
                self.state("sweep_verified_complete", completed=3264)
                self.run("analyze-sweep", ["scripts/v5/analyze_sweep.py", "--workers", "3"], science=True)
                self.run("lock-cp3", ["scripts/v5/lock_cp3.py"], science=True)
                self.run("report-cp3", ["scripts/v5/report.py"], science=True)
                lock = read_json(self.root / "b2/cp3-lock.json")
                self.checkpoint(lock)
                self.state("cp3_verified", status=lock["status"], selected=lock["selected"],
                           lock_sha256=sha(self.root / "b2/cp3-lock.json"))
                return
            maximum = min(7200, int((ledger["remaining_phase_t4_hours"] - ledger["b3_reserved_t4_hours"]) * 1800))
            if maximum < 600:
                raise RuntimeError("No budget for another bounded shard")
            current_account = active.get("account", active["kernel"].split("/")[0])
            account = choose_account(current_account, self.quota(), 2 * maximum / 3600)
            if account is None:
                self.state("waiting_account_quota")
                time.sleep(30)
                continue
            extras = []
            if account != "aajayagh":
                extras += ["--asset-map", verify_personal_mapping(self.root, account)]
            if account == current_account:
                extras += ["--resume-kernel", active["kernel"]]
            else:
                extras += self.carry_dataset(account, active)
            suffix = "sweep-a" + str(int(active["attempt_id"].split("-a")[-1]) + 1)
            slug = "sc203-v5-b2-" + suffix.replace("-a", "-20261106-a")
            # Recheck after a possibly lengthy carry upload, before any submission.
            if ready(self.root, active["attempt_id"])[1]["carry_sha256"] != verified["carry_sha256"]:
                raise ValueError("Active carry changed during account preparation")
            self.run("submit-" + suffix, ["scripts/v5/submit_panel.py", "--account", account,
                "--slug", slug, "--suffix", suffix, "--spec", self.root / "b2/sweep-spec.json",
                "--entry", "sonic_panel.b2", "--merge", "sonic_panel.merge_b2", "--hard-seconds", maximum,
                "--job-arg=--max-seconds=__MAX_SECONDS__", "--resume-sha", verified["carry_sha256"], *extras, "--push"])
            submitted += 1
            self.run("collect-" + suffix, ["scripts/v5/collect_panel.py", "--wait"])
            self.run("verify-" + suffix, ["scripts/v5/verify_panel.py"], science=True)
            active = read_json(self.root / "b2/active-run.json")
            self.run("project-" + suffix, ["scripts/v5/project_sweep.py", "--steady",
                self.root / "b2/verifications/preflight-steady-a1.json", "--carry",
                Path(active["evidence"]) / "b2-carry.json", "--output-name", "remaining-budget-after-" + suffix + ".json"], science=True)
            current = ready(self.root, suffix)
            if current is None:
                raise RuntimeError("Completed shard did not pass the next-step gates")
        raise RuntimeError("Continuation limit reached; inspect receipts before continuing")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--after", required=True)
    args = parser.parse_args()
    driver = Driver(ROOT)
    lock = (driver.folder / "writer.lock").open("a")
    fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    try:
        driver.continue_from(args.after)
    except Exception as exc:
        # SDK errors may contain credentials or signed URLs; don't serialize them.
        driver.state("needs_reconciliation", error_type=type(exc).__name__)
        raise SystemExit(1) from None
