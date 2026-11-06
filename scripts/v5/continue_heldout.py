"""Follow verified CP3 with the registered held-out work, subject to the phase cap."""

import fcntl
from pathlib import Path
import subprocess
import time

from continue_sweep import Driver, ROOT, choose_account, verify_personal_mapping
from sonic_panel.kaggle_accounts import authenticate
from sonic_refine.common import now, read_json, sha, write_json


def locked_cp3(root):
    checkpoint = root / "b2/continuation/cp3-checkpoint-recorded.json"
    if not checkpoint.exists():
        return None
    lock_path = root / "b2/cp3-lock.json"
    proof = read_json(checkpoint)
    lock = read_json(lock_path)
    if (proof["cp3_lock_sha256"] != sha(lock_path) or proof["status"] != "recorded"
            or lock["status"] not in {"verified_selected", "verified_no_selection"}
            or bool(lock["selected"]) != (lock["status"] == "verified_selected")):
        raise ValueError("CP3 must be verified and recorded before held-out work")
    if sha(root / "b2/analysis/summary.json") != lock["analysis_sha256"]:
        raise ValueError("The validation selection changed after CP3")
    return lock


def allowed_projection(root):
    ledger = read_json(root / "b2/budget-ledger.json")
    projection = read_json(ledger["projection_path"])
    if (sha(ledger["projection_path"]) != ledger["projection_sha256"]
            or projection.get("phase") != "b3"
            or projection["cp3_lock_sha256"] != sha(root / "b2/cp3-lock.json")
            or projection["spec_sha256"] != sha(root / "b3/heldout-spec.json")
            or projection["remaining_phase_t4_hours"] != ledger["remaining_phase_t4_hours"]):
        raise ValueError("B3 projection is not tied to the current locks and ledger")
    if (projection["decision"] != "within_cap"
            or projection["b3_projected_t4_hours"] > ledger["remaining_phase_t4_hours"]):
        return None
    return ledger, projection


def commit_documents(message):
    allowed = {"docs/v5/CHECKPOINTS.md", "docs/v5/REPORT_v5.md", "docs/v5/HANDOFF.md"}
    changed = subprocess.check_output(["git", "status", "--porcelain"], text=True).splitlines()
    paths = {line[3:] for line in changed}
    if not paths.issubset(allowed) or any(line[:2] != " M" for line in changed):
        raise ValueError("Unexpected or staged workspace changes; preserve them before continuing")
    if paths:
        subprocess.run(["git", "add", "--", *sorted(paths)], check=True)
        subprocess.run(["git", "commit", "-m", message], check=True)


class HeldoutDriver(Driver):
    def __init__(self, root):
        super().__init__(root)
        self.folder = root / "b3/continuation"
        self.folder.mkdir(parents=True, exist_ok=True)

    def upload_audio(self, account):
        slug = "sc203-v5-heldout-20261106"
        folder = self.root / "accounts" / account / slug
        command = ["scripts/v5/personal_assets.py", "--account", account, "--kind", "heldout",
                   "--phase", "b3", "--source", self.root / "b3/audio-dataset", "--slug", slug, "--push"]
        if not (folder / "upload-intent.json").exists():
            try:
                self.run("upload-heldout-audio", command)
            except subprocess.CalledProcessError:
                if not (folder / "upload.json").exists():
                    raise
        api = authenticate(account)
        for _ in range(60):
            try:
                status = api.dataset_status(account + "/" + slug)
            except Exception as exc:
                code = getattr(getattr(exc, "response", None), "status_code", None)
                if code not in {403, 404, 429, 500, 502, 503, 504}:
                    raise RuntimeError("Held-out dataset metadata request failed") from None
                status = "metadata_pending"
            if status == "ready":
                break
            self.state("waiting_heldout_audio_metadata", account=account)
            time.sleep(30)
        else:
            raise RuntimeError("Reconcile the existing private held-out dataset before retrying")
        if not (folder / "verified.json").exists():
            self.run("verify-heldout-audio", command)
        proof = read_json(folder / "verified.json")
        bundle = read_json(self.root / "b3/audio-bundle.json")
        if (proof["account"] != account or proof["status"] != "verified_private"
                or proof["dataset"] != bundle["dataset"]
                or proof["files"][bundle["filename"]]["sha256"] != bundle["sha256"]):
            raise ValueError("Held-out audio is not the private copy of the locked bundle")

    def finalize(self, lock):
        self.run("report-final", ["scripts/v5/report.py"], science=True)
        final = self.root / "b3/analysis-verification.json"
        receipt = {"utc": now(), "status": "complete_pending_agent_review",
                   "cp3_lock_sha256": sha(self.root / "b2/cp3-lock.json"),
                   "outcome": lock["status"], "report_sha256": sha("docs/v5/REPORT_v5.md")}
        if lock["status"] == "verified_selected":
            verified = read_json(final)
            if (verified["status"] != "verified"
                    or verified["identity"]["cp3_lock_sha256"] != receipt["cp3_lock_sha256"]):
                raise ValueError("Final report requires verified held-out statistics")
            receipt.update(outcome="heldout_verified", final_analysis_sha256=sha(final),
                           charged_t4_hours=verified["charged_t4_hours"])
            with Path("docs/v5/CHECKPOINTS.md").open("a") as stream:
                stream.write("\n\n## B3 — hoàn tất và kiểm chứng\n\nUTC " + now() + ". "
                    f"Đã kiểm {verified['completed_clips']} clip trên 128 nguồn và ba seed. "
                    "Đã tính lại mọi bootstrap, Wilcoxon, FAD và Holm trước khi khóa receipt thống kê. "
                    f"Tổng hạch toán {verified['charged_t4_hours']:.9f}/36 T4-giờ. "
                    "Kết quả từng metric, CI và xung đột ở `docs/v5/REPORT_v5.md`.\n\n"
                    "SHA256 receipt thống kê cuối: `" + sha(final) + "`.\n")
        else:
            if (self.root / "b3/active-run.json").exists():
                raise ValueError("A no-selection conclusion must leave held-out unscored")
            receipt["charged_t4_hours"] = read_json(self.root / "b2/budget-ledger.json")["charged_t4_hours"]
        commit_documents("Record verified SC203 v5 experimental conclusions")
        receipt["commit"] = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
        write_json(self.folder / "completion.json", receipt)
        self.state("complete_pending_agent_review", **{k: v for k, v in receipt.items() if k != "utc"})

    def execute(self):
        self.state("waiting_verified_cp3")
        while (lock := locked_cp3(self.root)) is None:
            time.sleep(30)
        if lock["status"] == "verified_no_selection":
            self.finalize(lock)
            return
        current = read_json(self.root / "b2/active-run.json")["account"]
        while True:
            account = choose_account(current, self.quota(), 4)
            if account:
                break
            self.state("waiting_account_quota")
            time.sleep(30)
        mapping = verify_personal_mapping(self.root, account) if account != "aajayagh" else None
        self.run("prepare-heldout", ["scripts/v5/prepare_heldout.py", "--account", account], science=True)
        self.run("project-heldout-initial", ["scripts/v5/project_heldout.py", "--output-name", "initial-budget-projection.json"], science=True)
        if allowed_projection(self.root) is None:
            self.state("budget_decision_required", projection=str(self.root / "b3/initial-budget-projection.json"))
            return
        self.upload_audio(account)
        commit_documents("Record validation-only CP3 before held-out inference")
        expected = len(read_json(self.root / "b3/heldout-spec.json")["runs"]) * 128
        active, completed = None, 0
        for number in range(1, 9):
            permitted = allowed_projection(self.root)
            if permitted is None:
                self.state("budget_decision_required")
                return
            ledger, projection = permitted
            if completed == expected:
                self.run("analyze-heldout", ["scripts/v5/analyze_heldout.py"], science=True)
                self.run("verify-heldout-analysis", ["scripts/v5/analyze_heldout.py", "--verify"], science=True)
                self.finalize(lock)
                return
            maximum = min(7200, int(ledger["remaining_phase_t4_hours"] * 1800))
            if maximum < 600:
                self.state("budget_decision_required")
                return
            while self.quota()[account] < 2 * maximum / 3600:
                self.state("waiting_account_quota", account=account)
                time.sleep(30)
            extras = ["--asset-map", mapping] if mapping else []
            if active:
                extras += ["--resume-kernel", active["kernel"], "--resume-sha",
                           read_json(active["verification"])["carry_sha256"]]
            suffix = f"heldout-a{number}"
            self.run("submit-" + suffix, ["scripts/v5/submit_panel.py", "--phase", "b3", "--account", account,
                "--slug", f"sc203-v5-b3-heldout-20261106-a{number}", "--suffix", suffix,
                "--spec", self.root / "b3/heldout-spec.json", "--entry", "sonic_panel.b2", "--merge", "sonic_panel.merge_b2",
                "--hard-seconds", maximum, "--job-arg=--max-seconds=__MAX_SECONDS__", *extras, "--push"])
            self.run("collect-" + suffix, ["scripts/v5/collect_panel.py", "--phase", "b3", "--wait"])
            self.run("verify-" + suffix, ["scripts/v5/verify_panel.py", "--phase", "b3"], science=True)
            active = read_json(self.root / "b3/active-run.json")
            if active["pending_verification"] or sha(active["verification"]) != active["verification_sha256"]:
                raise ValueError("Held-out verification changed")
            completed = read_json(active["verification"])["completed"]
            self.run("project-" + suffix, ["scripts/v5/project_heldout.py", "--carry", Path(active["evidence"]) / "b2-carry.json",
                "--output-name", "remaining-budget-after-" + suffix + ".json"], science=True)
        raise RuntimeError("Inspect held-out receipts before any further continuation")


if __name__ == "__main__":
    driver = HeldoutDriver(ROOT)
    writer = (driver.folder / "writer.lock").open("a")
    fcntl.flock(writer, fcntl.LOCK_EX | fcntl.LOCK_NB)
    try:
        driver.execute()
    except Exception as exc:
        driver.state("needs_reconciliation", error_type=type(exc).__name__)
        raise SystemExit(1) from None
