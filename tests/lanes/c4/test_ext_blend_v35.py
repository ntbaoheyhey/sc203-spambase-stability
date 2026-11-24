import json
import os
import subprocess
import sys
import tempfile
import unittest
from contextlib import contextmanager
from functools import partial
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts/lanes/c4"))
import ext_blend_v35 as blend
import ext_blend_job_v35 as jobs
from ext_blend_job_v35 import source_versions
from account_pool_c4 import ext_output_audience
from guards import BRANCH, stop_guard, validate_lease


def locator(path, version=1):
    return dict(ref="source/frozen-release", version=version, path=path)


def released(row_id):
    return dict(row_id=row_id, source_id="track", effect="dark", prompt="same prompt", status="READY",
                reason="", x=locator(row_id+"/X.flac"), s=locator(row_id+"/S.wav"), latent=locator(row_id+"/z.npz"))


def fake_audio(root, out, row, ref, *, native_input=False):
    records = []
    (out / row["row_id"]).mkdir()
    for level in blend.LEVELS:
        audio = {0: row["s"], 100: row["x"]}.get(level)
        if audio is None:
            audio = dict(ref=ref, version=1, path=f"{row['row_id']}/a{level}.wav")
        records.append(blend.output_row(row, level, "READY", audio, support_pcm_float32_sha256="f"*64))
    return records, 14*8


@contextmanager
def packaging_checkout(root):
    """Give the packager a private branch and the committed worker bytes under test."""
    revision = subprocess.check_output(["git", "-C", jobs.ROOT, "rev-parse", "HEAD"], text=True).strip()
    objects = subprocess.check_output(
        ["git", "-C", jobs.ROOT, "rev-parse", "--path-format=absolute", "--git-path", "objects"], text=True).strip()
    subprocess.run(["git", "init", "--quiet", "--template=", "-b", BRANCH, root], check=True)
    (root / ".git/objects/info/alternates").write_text(objects + "\n")
    subprocess.run(["git", "-C", root, "update-ref", "HEAD", revision], check=True)
    subprocess.run(["git", "-C", root, "restore", "--source", revision, "--worktree", "--", *jobs.FILES], check=True)
    (root / "jobs").mkdir()
    lease = dict(authority="C1", version=4, leases={"C3":["source"], "C4":["renderer"]})
    before = Path.cwd()
    os.chdir(root)
    try:
        with (patch.object(jobs, "ROOT", root), patch.object(jobs, "JOBS", root/"jobs"),
              patch.object(jobs, "SCRATCH", root/"scratch"),
              patch.object(jobs, "c4_guard", partial(validate_lease, lease)),
              patch("guards.stop_guard", partial(stop_guard, lanes=root/"coordination")),
              patch("guards.shutil.disk_usage", return_value=SimpleNamespace(free=60_000_000_000)),
              patch("notify_lane.inbox_ids", return_value=set())):
            yield revision
    finally:
        os.chdir(before)


def synthetic_val_release(root):
    batch = jobs.registered_batches()["v001"]
    rows = [dict(r, types=r["effect"].split("|"), status="READY", reason="",
                 x=locator(rid+"/x.flac"), s=locator(rid+"/s.wav")) for rid, r in batch.items()]
    release = dict(design_commit=blend.VAL_DESIGN, roster_sha256=blend.VAL_ROSTER_SHA,
                   role="held_out_for_design", status="FINAL", rows=rows)
    source = root/"release.json"
    source.write_text(json.dumps(release))
    return batch, release, source, locator("val_eval_pr5/manifest.json")


class ExtBlendContract(unittest.TestCase):
    def setUp(self):
        self.r1, self.r2 = released("r1"), released("r2")
        self.expected = {r["row_id"]: {k:r[k] for k in ("row_id","source_id","effect","prompt")} for r in (self.r1,self.r2)}
        self.spec = dict(split="EXT", design_commit=blend.DESIGN, shard_id="s001", expected=self.expected,
                         input_manifest=locator("manifest.json"), kernel_ref="c4/render-part-one")

    def release(self, rows, status):
        return dict(design_commit=blend.DESIGN, shard_id="s001", status=status, rows=rows)

    def test_partial_resume_preserves_every_published_key_and_endpoint(self):
        with tempfile.TemporaryDirectory() as temp, patch.object(blend,"render_row",side_effect=fake_audio) as worker:
            out=Path(temp)
            partial, new, reused, _ = blend.render(self.spec, self.release([self.r1],"PARTIAL"), [], out, out)
            self.assertEqual((new,reused), (1,0))
            original = partial["rows"][:16]
            self.assertEqual(original[0]["audio"],self.r1["s"])
            self.assertEqual(original[-1]["audio"],self.r1["x"])
            self.assertTrue(all(r["status"]=="PENDING" and r["audio"] is None for r in partial["rows"][16:]))
            spec=dict(self.spec,kernel_ref="c4/render-part-two",input_manifest=locator("final.json"))
            final,new,reused,_=blend.render(spec,self.release([self.r1,self.r2],"FINAL"),[partial],out,out)
            self.assertEqual(final["rows"][:16],original)
            self.assertEqual((new,reused,worker.call_count),(1,1,2))
            self.assertEqual(len({(r["row_id"],r["alpha"]) for r in final["rows"]}),32)
            self.assertEqual({r["audio"]["ref"] for r in final["rows"][17:31]}, {spec["kernel_ref"]})
            bad=dict(self.r1,s=locator("another-S.wav"))
            with self.assertRaisesRegex(ValueError,"already rendered"):
                blend.render(spec,self.release([bad,self.r2],"FINAL"),[final],out,out)

    def test_missing_input_and_conflicting_releases(self):
        error=dict(self.r2,status="ERROR",s=None,latent=None,reason="SM5 export failed")
        with tempfile.TemporaryDirectory() as temp, patch.object(blend,"render_row",side_effect=fake_audio):
            out=Path(temp)
            final,*_=blend.render(self.spec,self.release([self.r1,error],"FINAL"),[],out,out)
        self.assertEqual(len([r for r in final["rows"] if r["status"]=="ERROR" and r["reason"]]),16)
        for release in [self.release([self.r1],"FINAL"), self.release([self.r1,self.r1],"PARTIAL"),
                        self.release([dict(self.r1,prompt="different")],"PARTIAL"),
                        self.release([dict(self.r1,status="PENDING",reason="missing"),self.r2],"FINAL")]:
            with self.assertRaises(ValueError):
                blend.check_release(release,blend.DESIGN,"s001",self.expected)
        with self.assertRaisesRegex(ValueError,"Two versions"):
            source_versions(locator("manifest.json"),[dict(self.r1,x=locator("X.flac",2))])

    def test_enriching_the_same_locator_keeps_the_original_ready_grid(self):
        with tempfile.TemporaryDirectory() as temp, patch.object(blend, "render_row", side_effect=fake_audio):
            out = Path(temp)
            partial, *_ = blend.render(self.spec, self.release([self.r1], "PARTIAL"), [], out, out)
            with_hash = dict(self.r1, x=dict(self.r1["x"], sha256="a"*64))
            new_release = self.release([with_hash, self.r2], "FINAL")
            final, fresh, reused, _ = blend.render(self.spec, new_release, [partial], out, out)
        self.assertEqual((fresh, reused), (1, 1))
        self.assertEqual(partial["rows"][:16], final["rows"][:16])
        self.assertFalse(blend.same_file(with_hash["x"], dict(with_hash["x"], sha256="b"*64)))

    def test_locator_resolves_the_named_mount(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp)
            for slug in ["frozen-release","other"]:
                file=root / "notebooks/source" / slug / "items/s.txt"
                file.parent.mkdir(parents=True)
                file.write_text(slug)
            self.assertEqual(blend.mount_path(root,locator("items/s.txt")).read_text(),"frozen-release")
            with self.assertRaises(ValueError):
                blend.checked_locator(locator("../s.txt"))
            with self.assertRaises(ValueError):
                blend.checked_locator(dict(locator("s.txt"), ref="../.."))

    def test_private_release_is_owned_by_c4_and_viewed_only_by_c3(self):
        lease = dict(authority="C1", version=4, leases={"C3": ["scorer"], "C4": ["renderer"]})
        ref = "renderer/sc203-c4-v35-ext-blend-s001-0123456789ab-r1"
        def checked(account=None, kernel_ref=None):
            return validate_lease(lease, account, kernel_ref)
        with patch("account_pool_c4.c4_guard", side_effect=checked):
            ext_output_audience({"scorer"}, [ref])
            with self.assertRaises(ValueError):
                ext_output_audience({"outsider"}, [ref])
            with self.assertRaises(ValueError):
                ext_output_audience({"scorer"}, ["renderer/sc203-c4-v35-ext-blend-dev-r1"])
            with self.assertRaises(RuntimeError):
                ext_output_audience({"scorer"}, [ref.replace("renderer/", "elsewhere/")])

    def test_panel_index_counts_each_key_once_after_archived_partial_release(self):
        panels = {}
        with tempfile.TemporaryDirectory() as temp, patch.object(blend, "render_row", side_effect=fake_audio):
            root = Path(temp) / "jobs"
            publication = []
            for n in range(1, 9):
                shard = f"s{n:03}"
                rows = [dict(released(f"{shard}_r{i}"), source_id=f"{shard}_track{i//4}") for i in range(20)]
                panels[shard] = {r["row_id"]: r for r in rows}
                previous = []
                pieces = [("final", rows, "FINAL")]
                if n == 1:
                    unavailable = dict(rows[4], status="ERROR", reason="Input read failed", x=None, s=None, latent=None)
                    pieces = [("p1", rows[:4], "PARTIAL"), ("amended", [*rows[:4], unavailable], "PARTIAL"), *pieces]
                for suffix, available, status in pieces:
                    name = f"c4-v35-ext-blend-{shard}-{suffix}"
                    ref = "renderer/sc203-" + name
                    out = root / name / "collected" / blend.OUT
                    out.mkdir(parents=True)
                    publication.append(name)
                    spec = dict(self.spec, expected=panels[shard], shard_id=shard, kernel_ref=ref)
                    release = dict(design_commit=blend.DESIGN, shard_id=shard, status=status, rows=available)
                    manifest, fresh, _, size = blend.render(spec, release, previous, root, out)
                    previous.append(manifest)
                    (out / "result.json").write_text(json.dumps(dict(kernel_ref=ref, status="COMPLETE_C4_BLEND_GRID",
                        all_pass=True, new_waveforms=14*fresh,
                        new_waveform_bytes=size, wall_s=1, cpu_s=0.5, gpu_h=0)))
            (root.parent / "RUNS.csv").write_text("id\n" + "\n".join(publication) + "\n")
            with (patch.object(jobs, "JOBS", root), patch.object(jobs, "recipes", side_effect=panels.__getitem__),
                  patch("notify_lane.inbox_ids", return_value=set())):
                index = jobs.coverage()
                for stamp, name in enumerate(reversed(publication), start=1):
                    os.utime(root / name / "collected" / blend.OUT / "manifest.json", (stamp, stamp))
                replay = jobs.coverage()
                self.assertEqual(json.dumps(replay), json.dumps(index))
                self.assertEqual([p.name for p, _ in jobs.prior_manifests("s001", require_collected=True)],
                                 publication[:3])
                self.assertEqual([loc["ref"] for loc in replay["shards"][0]["manifests"]],
                                 ["renderer/sc203-" + name for name in publication[:3]])
        self.assertEqual((index["ready_sources"], index["ready_rows"], index["ready_keys"]), (40, 160, 2560))
        self.assertEqual((index["ready_aliases"], index["interior_waveforms"]), (320, 2240))
        self.assertEqual(index["summed_reported_cost"]["new_waveforms"], 2240)
        self.assertEqual(index["summed_reported_cost"]["worker_s"], 10)
        self.assertTrue(all(not s["missing_row_ids"] for s in index["shards"]))
        self.assertNotIn("analysis_eligibility", index)

    def test_val_handoff_and_saved_index_separate_excluded_ready_and_pending_rows(self):
        shard = "v051"
        batch = jobs.registered_batches()[shard]
        excluded = "1808180_deg2"
        eligible = next(rid for rid, row in batch.items() if row["source_id"] != "1808180")
        rows = [dict(batch[rid], status="READY", reason="", x=locator(rid + "/X.flac"), s=locator(rid + "/S.wav"))
                for rid in (excluded, eligible)]
        rows.append(dict(batch["1808180_deg4"], status="ERROR", reason="Input read failed", x=None, s=None))
        name = "c4-v35-val-blend-v051-partial-r1"
        ref = "renderer/sc203-" + name
        release = dict(design_commit=blend.VAL_DESIGN, shard_id=shard, status="PARTIAL", rows=rows)
        spec = dict(split="SONIC_VAL", design_commit=blend.VAL_DESIGN, shard_id=shard, expected=batch,
                    input_manifest=locator("val_eval_pr5/manifest.json"), kernel_ref=ref)
        job = dict(status="COMPLETE", version=1, kernel_ref=ref, input_manifest=spec["input_manifest"],
                   authority={"split": "SONIC_VAL"}, shard_id=shard, output_viewer="vanthinhh")
        with tempfile.TemporaryDirectory() as temp, patch.object(blend, "render_row", side_effect=fake_audio):
            root = Path(temp)
            folder = root / name
            out = folder / "collected" / blend.VAL_OUT
            out.mkdir(parents=True)
            (root / "requests").mkdir()
            shared = root / "Documents/ChatGPT/sc203-lanes"
            shared.mkdir(parents=True)
            _, fresh, _, size = blend.render(spec, release, [], root, out)
            summary = dict(status="COMPLETE_C4_BLEND_GRID", all_pass=True, kernel_ref=ref, shard_id=shard,
                           design_commit=blend.VAL_DESIGN, split="SONIC_VAL", n_ready_keys=fresh*16,
                           n_expected_keys=len(batch)*16, n_aliases=fresh*2, new_waveforms=fresh*14,
                           n_new_rows=fresh, new_waveform_bytes=size, n_sources=2, wall_s=3.0, cpu_s=2.0, gpu_h=0)
            jobs.write_json(out / "result.json", summary)
            original = (out / "manifest.json").read_bytes()
            with (patch.object(jobs, "JOBS", root), patch.object(jobs, "BASE", root),
                  patch.object(jobs, "SCRATCH", root / "scratch"), patch.object(jobs, "job_folder", return_value=folder),
                  patch("notify_lane.Path.home", return_value=root), patch("record_run.record"),
                  patch("account_pool_c4.grant_inputs")):
                self.assertTrue(jobs.deliver(folder, job))
                self.assertTrue(jobs.deliver(folder, job))
            self.assertEqual((out / "manifest.json").read_bytes(), original)
            index = jobs.read_json(root / "requests/v35_val_blend.json")
            self.assertEqual((index["expected_keys"], index["ready_keys"]), (25280, 32))
            self.assertEqual(index["summed_reported_cost"]["new_waveforms"], 28)
            total = index["analysis_eligibility"]
            self.assertEqual((total["expected_keys"], total["ready_keys"], total["excluded_ready_keys"]), (24992, 16, 16))
            raw = next(s for s in index["shards"] if s["shard_id"] == shard)
            scope = raw["analysis_eligibility"]
            self.assertEqual((raw["expected_keys"], scope["expected_keys"], scope["ready_rows"]), (336, 304, 1))
            self.assertIn("1808180_deg4", raw["missing_row_ids"])
            self.assertEqual(raw["missing_reasons"]["1808180_deg4"], "Input read failed")
            self.assertEqual({reason for rid, reason in raw["missing_reasons"].items() if rid != "1808180_deg4"},
                             {"C3 đã phát hành X/S. C4 chưa giao lưới BLEND."})
            groups = index["input_releases"]["groups"]
            self.assertEqual([g["input_ready_rows"] for g in groups], [141, 418, 504, 517])
            self.assertEqual([g["delivered_keys"] for g in groups], [0, 0, 32, 0])
            self.assertEqual((groups[2]["analysis_delivered_keys"], groups[2]["awaiting_output_rows"]), (16, 502))
            self.assertNotIn("1808180_deg4", scope["missing_row_ids"])
            self.assertNotIn(eligible, scope["missing_row_ids"])
            self.assertEqual(set(scope["excluded_row_ids"]), {excluded, "1808180_deg4"})
            body = (shared / "OUTBOX_C4.md").read_text()
            self.assertIn(f"Theo C1-171, đã giao 2/{len({r['source_id'] for r in batch.values()})} bài, "
                          "2/21 biến thể, 32/336 khóa.", body)
            self.assertIn(f"Theo C1-186, đã giao 1/{scope['expected_sources']} bài, 1/19 biến thể, 16/304 khóa.", body)
            for text in ("32/336", "16/304", excluded, jobs.ANALYSIS_PIN, jobs.ANALYSIS_SHA, blend.VAL_ROSTER_SHA):
                self.assertIn(text, body)
            self.assertEqual((shared / "INBOX_C3.md").read_text().count("ID " + jobs.handoff_id(folder) + " TYPE"), 1)

    def test_archived_partial_does_not_replace_a_newer_live_checkpoint_reason(self):
        with tempfile.TemporaryDirectory() as temp, patch.object(blend, "render_row", side_effect=fake_audio):
            root = Path(temp)
            old = root / "jobs/c4-v35-ext-blend-s001-first-r1"
            new = root / "jobs/c4-v35-ext-blend-s001-second-r1"
            previous = []
            for folder, reason in ((old, "Awaiting S"), (new, "Input failed")):
                out = folder / "collected" / blend.OUT
                out.mkdir(parents=True)
                release = self.release([self.r1, dict(self.r2, status="ERROR", reason=reason, s=None)], "PARTIAL")
                spec = dict(self.spec, kernel_ref="renderer/sc203-" + folder.name,
                            input_manifest=locator(folder.name + "/inputs.json"))
                manifest, *_ = blend.render(spec, release, previous, root, out)
                previous.append(manifest)
            jobs.write_json(old / "collected" / blend.OUT / "result.json", dict(
                kernel_ref=previous[0]["kernel_ref"], status="COMPLETE_C4_BLEND_GRID", all_pass=True))
            (root / "RUNS.csv").write_text("id\n" + old.name + "\n")
            jobs.write_json(new / "manifest.json", dict(authority={"design_commit": blend.DESIGN}, status="ERROR",
                            created_utc="2026-11-23T10:00:00+00:00", end_utc="2026-11-23T10:02:00+00:00"))
            with (patch.object(jobs, "JOBS", root / "jobs"), patch("notify_lane.inbox_ids", return_value=set()),
                  patch.object(jobs, "recipes", side_effect=lambda shard: self.expected if shard == "s001" else {})):
                ordered = jobs.prior_manifests("s001", require_collected=True)
                coverage = jobs.coverage()["shards"][0]
            self.assertEqual([folder for folder, _ in ordered], [old, new])
            self.assertEqual(coverage["missing_reasons"]["r2"], "Input failed")
            self.assertEqual([loc["ref"] for loc in coverage["manifests"]], [previous[0]["kernel_ref"]])

    def test_last_row_checkpoint_after_worker_failure_needs_a_publishable_retry(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            with packaging_checkout(root) as revision:
                batch, release, source, loc = synthetic_val_release(root)
                first = jobs.prepare("renderer", release_path=source, locator=loc, val_shard="v001")
                self.assertEqual(jobs.read_json(first/"manifest.json")["code_commit"], revision)
                package = jobs.unpack(first/"run.py")["spec"]
                checkpoint = first/"collected"/blend.VAL_OUT
                checkpoint.mkdir(parents=True)
                projected = blend.val_release(release, "v001", batch)
                with patch.object(blend, "render_row", side_effect=fake_audio):
                    blend.render(package, projected, [], root, checkpoint)
                job_path = first/"manifest.json"
                job = jobs.read_json(job_path)
                job.update(status="ERROR", version=1, end_utc="2026-11-22T15:00:00Z")
                jobs.write_json(job_path, job)
                retry = jobs.prepare("renderer", release_path=source, locator=loc, val_shard="v001", attempt=2)
                self.assertNotEqual(first, retry, "Failed checkpoint must not be returned as a delivered release")
                spec = jobs.unpack(retry/"run.py")["spec"]
                out = retry/"collected"/blend.VAL_OUT
                out.mkdir(parents=True)
                with patch.object(blend, "render_row", side_effect=AssertionError("would render an existing row")):
                    manifest, new, reused, written = blend.render(spec, projected, spec["previous"], root, out)
                self.assertEqual((new, reused, written), (0,len(batch),0))
                self.assertEqual(manifest["rows"], jobs.read_json(checkpoint/"manifest.json")["rows"])
                index = jobs.coverage("SONIC_VAL")
                self.assertEqual(index["ready_keys"], 0)
                self.assertFalse(index["shards"][0]["manifests"])
                self.assertTrue(all("checkpoint" in reason for reason in index["shards"][0]["missing_reasons"].values()))
                jobs.write_json(out/"result.json", dict(kernel_ref=spec["kernel_ref"], status="COMPLETE_C4_BLEND_GRID",
                    all_pass=True, new_waveforms=0, new_waveform_bytes=0, wall_s=1.5, cpu_s=0.9, gpu_h=0))
                self.assertEqual(jobs.coverage("SONIC_VAL")["ready_keys"], 0)
                # Real collection has already appended the C3 pointer when it refreshes coverage.
                with patch("notify_lane.inbox_ids", return_value={jobs.handoff_id(retry)}):
                    delivered = jobs.coverage("SONIC_VAL")
                self.assertEqual(delivered["ready_keys"], len(batch)*16)
                self.assertEqual([r["ref"] for r in delivered["shards"][0]["manifests"]], [spec["kernel_ref"]])
                failed, = delivered["shards"][0]["unreleased_checkpoints"]
                self.assertEqual(failed["ref"], package["kernel_ref"])
                self.assertIsNone(failed["measured_cost"])

                # Both archived snapshots contain every row. Only the retry was published.
                (root / "RUNS.csv").write_text("id\n" + retry.name + "\n")
                (retry / "manifest.json").unlink()
                os.utime(checkpoint / "manifest.json", (20, 20))
                os.utime(out / "manifest.json", (10, 10))
                self.assertEqual(jobs.prepare("renderer", release_path=source, locator=loc,
                                              val_shard="v001", attempt=3), retry)
                job_path.unlink()
                self.assertEqual(jobs.prepare("renderer", release_path=source, locator=loc,
                                              val_shard="v001", attempt=3), retry)

    def test_packaging_refuses_wrong_branch_and_uncommitted_worker_bytes(self):
        with tempfile.TemporaryDirectory() as tmp, packaging_checkout(Path(tmp).resolve()):
            root = Path.cwd()
            _, _, source, loc = synthetic_val_release(root)
            set_head = ["git", "-C", root, "symbolic-ref", "HEAD"]
            subprocess.run([*set_head, "refs/heads/research-v5-panel"], check=True)
            with self.assertRaisesRegex(RuntimeError, "Wrong branch"):
                jobs.prepare("renderer", release_path=source, locator=loc, val_shard="v001")
            subprocess.run([*set_head, "refs/heads/" + BRANCH], check=True)
            worker = root / jobs.FILES[0]
            worker.write_bytes(worker.read_bytes() + b"\n# uncommitted fixture edit\n")
            with self.assertRaisesRegex(ValueError, "Commit the worker source"):
                jobs.prepare("renderer", release_path=source, locator=loc, val_shard="v001")
            self.assertEqual(list(jobs.JOBS.iterdir()), [])

    def test_partial_replay_reuses_only_matching_statuses_and_reasons(self):
        with tempfile.TemporaryDirectory() as temp, patch.object(blend, "render_row", side_effect=fake_audio):
            root = Path(temp)
            missing = dict(self.r2, status="PENDING", reason="Awaiting S", s=None)
            source = self.release([self.r1, missing], "PARTIAL")
            manifest, *_ = blend.render(self.spec, source, [], root, root)
            done = blend.retained_rows([manifest], blend.DESIGN, "s001", self.expected)
            rows = {r["row_id"]: r for r in source["rows"]}
            self.assertTrue(jobs.covers_release(manifest, rows, done, "PARTIAL"))
            self.assertTrue(jobs.covers_release(manifest, {"r1":self.r1}, done, "PARTIAL"))
            self.assertFalse(jobs.covers_release(manifest, rows, done, "FINAL"))
            for change in (self.r2, dict(missing, reason="New reason"), dict(missing, status="ERROR")):
                self.assertFalse(jobs.covers_release(manifest, dict(rows, r2=change), done, "PARTIAL"))

    def test_deliver_grants_both_requested_viewers_before_notifying_c3(self):
        recipe = {"r1": self.expected["r1"]}
        ref = "renderer/sc203-c4-v35-ext-blend-s001-0123456789ab-r1"
        job = dict(status="COMPLETE", version=1, authority={"split": "EXT"}, shard_id="s001",
                   kernel_ref=ref, output_viewer="vanthinhh", input_manifest=self.spec["input_manifest"])
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp) / ref.split("/sc203-")[1]
            out = folder / "collected" / blend.OUT
            out.mkdir(parents=True)
            spec = dict(self.spec, kernel_ref=ref, expected=recipe)
            with patch.object(blend, "render_row", side_effect=fake_audio):
                blend.render(spec, self.release([self.r1], "FINAL"), [], out, out)
            summary = dict(status="COMPLETE_C4_BLEND_GRID", all_pass=True, kernel_ref=ref, shard_id="s001",
                           design_commit=blend.DESIGN, split="EXT", n_ready_keys=16, n_expected_keys=16,
                           n_aliases=2, new_waveforms=14, n_new_rows=1, n_sources=1,
                           new_waveform_bytes=112, wall_s=1.0, cpu_s=0.8, gpu_h=0)
            (out / "result.json").write_text(json.dumps(summary))
            with (patch.object(jobs, "job_folder", return_value=folder),
                  patch.object(jobs, "recipes", return_value=recipe), patch.object(jobs, "save_coverage"),
                  patch("record_run.record"), patch("notify_lane.append") as notify,
                  patch("account_pool_c4.grant_inputs") as grant):
                grant.side_effect = RuntimeError("viewer readback failed")
                with self.assertRaises(RuntimeError):
                    jobs.deliver(folder, job)
                notify.assert_not_called()
                grant.side_effect = None
                self.assertTrue(jobs.deliver(folder, job))
                grant.assert_called_with({"vanthinhh", "cementtttt"}, kernels=[ref], output_release=True)
                notify.assert_called_once()


if __name__ == "__main__":
    unittest.main()
