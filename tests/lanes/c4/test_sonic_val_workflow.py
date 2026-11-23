import hashlib
import csv
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import numpy as np
import soundfile as sf

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts/lanes/c4"))
import ext_blend_v35 as blend
import notify_lane as mail
import selector_timing_v35 as timing
import sonic_val_roster_v35 as roster
from sonic_val_roster_v35 import registered_batches


class FileDelivery(unittest.TestCase):
    def test_supplement_preserves_earlier_publication_and_repairs_its_pointer(self):
        with tempfile.TemporaryDirectory() as temp, patch.object(mail.Path, "home", return_value=Path(temp)):
            shared = Path(temp) / "Documents/ChatGPT/sc203-lanes"
            shared.mkdir(parents=True)
            outbox, inbox = shared / "OUTBOX_C4.md", shared / "INBOX_C3.md"
            with patch.object(mail, "pointer", side_effect=OSError("interrupted")), self.assertRaises(OSError):
                mail.append("C3", "C4-old", "REQUEST", "Original manifest SHA")
            original = outbox.read_bytes()
            self.assertTrue(mail.append("C3", "C4-old", "REQUEST", "Original manifest SHA", initial_supplement="C1-186"))
            self.assertEqual(outbox.read_bytes(), original)
            self.assertEqual(inbox.read_text().count("ID C4-old TYPE"), 1)
            self.assertTrue(mail.append("C3", "C4-new", "REQUEST", "New manifest SHA", initial_supplement="C1-186"))
            self.assertFalse(mail.append("C3", "C4-new", "REQUEST", "New manifest SHA", initial_supplement="C1-186"))
            self.assertEqual(outbox.read_text().count("C1-186"), 1)
            previous = outbox.read_bytes()
            self.assertFalse(mail.append("C3", "C4-new", "REQUEST", "New manifest SHA", initial_supplement="C1-186",
                                         coverage_summary="Execution and eligible track counts"))
            self.assertEqual(outbox.read_bytes(), previous)
            with self.assertRaisesRegex(ValueError, "Conflicting"):
                mail.append("C3", "C4-old", "REQUEST", "Changed manifest SHA", initial_supplement="C1-186")
            with self.assertRaisesRegex(ValueError, "Conflicting"):
                mail.append("C3", "C4-new", "REQUEST", "New manifest SHA", initial_supplement="Changed amendment")

    def test_interrupted_multicast_repairs_only_the_missing_pointer_and_preserves_legacy(self):
        with tempfile.TemporaryDirectory() as folder, patch.object(mail.Path, "home", return_value=Path(folder)):
            shared = Path(folder) / "Documents/ChatGPT/sc203-lanes"
            shared.mkdir(parents=True)
            real_pointer = mail.pointer

            def break_second(directory, stamp, lane, mid, kind):
                self.assertIn("Evidence for 20 rows", (directory / "OUTBOX_C4.md").read_text())
                if lane == "C3":
                    raise OSError("interrupted")
                return real_pointer(directory, stamp, lane, mid, kind)

            with patch.object(mail, "pointer", side_effect=break_second), self.assertRaises(OSError):
                mail.append(("C2", "C3"), "C4-test", "INFO", "Evidence for 20 rows")
            self.assertEqual(mail.recover(), 1)
            self.assertFalse(mail.append(("C3", "C2"), "C4-test", "INFO", "Evidence for 20 rows"))
            self.assertEqual(mail.recover(), 0)
            for lane in ("C2", "C3"):
                copy = (shared / f"INBOX_{lane}.md").read_text()
                self.assertEqual(copy.count("ID C4-test TYPE INFO"), 1)
                self.assertIn("OUTBOX_C4.md", copy)
                self.assertNotIn("Evidence for 20 rows", copy)
            historical = "## 2026-11-01T01:00:00Z FROM C4 TO C1 ID C4-old TYPE REQUEST\nOld full item\n"
            (shared / "INBOX_C1.md").write_text(historical)
            self.assertFalse(mail.append("C1", "C4-old", "INFO", "A retry"))
            self.assertEqual((shared / "INBOX_C1.md").read_text(), historical)
            self.assertNotIn("C4-old", (shared / "OUTBOX_C4.md").read_text())
            with self.assertRaisesRegex(ValueError, "Conflicting"):
                mail.append("C3", "C4-test", "INFO", "Changed handoff")


class RegisteredVAL(unittest.TestCase):
    def test_full_execution_grid_maps_to_the_pinned_analysis_rows_without_rebatching(self):
        batches = registered_batches()
        shards = [dict(shard_id=name, missing_row_ids=[]) for name in batches]
        index = {}
        roster.annotate_val_coverage(index, batches, shards)
        original = index["execution_roster"]
        scope = index["analysis_eligibility"]
        self.assertEqual((original["expected_sources"], original["expected_rows"]), (279, 1580))
        self.assertEqual((scope["expected_sources"], scope["ready_sources"], scope["expected_rows"], scope["ready_rows"],
                          scope["expected_keys"], scope["ready_keys"]), (275, 275, 1562, 1562, 24992, 24992))
        self.assertEqual((scope["vocal"]["ready_sources"], scope["vocal"]["ready_rows"]), (211, 1477))
        panels = scope["focus_faults"]
        counts = {fault: (p["ready_sources"], p["ready_rows"], p["vocal"]["ready_sources"], p["vocal"]["ready_rows"])
                  for fault, p in panels.items()}
        self.assertEqual(counts, {"dark": (50, 55, 35, 38), "xband": (102, 114, 63, 72),
                                  "comp": (59, 64, 44, 48), "volume": (37, 40, 28, 30)})
        self.assertEqual((scope["excluded_ready_keys"], scope["ready_aliases"], scope["interior_waveforms"]),
                         (288, 3124, 21868))
        groups = index["input_releases"]["groups"]
        self.assertEqual([g["delivered_keys"] for g in groups], [2256, 6688, 8064, 8272])
        self.assertEqual([g["analysis_delivered_keys"] for g in groups], [2256, 6688, 7920, 8128])
        self.assertTrue(all(g["awaiting_output_rows"] == 0 for g in groups))
        changed = {s["shard_id"]: len(s["analysis_eligibility"]["excluded_row_ids"]) for s in shards
                   if s["analysis_eligibility"]["excluded_row_ids"]}
        self.assertEqual(changed, {"v051": 2, "v057": 7, "v061": 7, "v068": 2})
        excluded = {"1808180", "1879672", "1948933", "2137220"}
        self.assertEqual(set(scope["excluded_source_ids"]), excluded)
        raw = roster.roster_bytes(original["manifest_commit"], original["manifest_path"], original["manifest_sha256"])
        effective = roster.roster_bytes(scope["manifest_commit"], scope["manifest_path"], scope["manifest_sha256"])
        self.assertEqual(effective, b"".join(line for line in raw.splitlines(keepends=True)
                                             if json.loads(line)["source_id"] not in excluded))
        self.assertEqual(len(effective.splitlines()), 2121)
        self.assertEqual(len(set(timing.selector_ids().values())), 24)
        self.assertFalse(excluded & set(timing.selector_ids().values()))

    def test_c3_shard_demand_at_v076_and_the_v051_boundary(self):
        batches = registered_batches()
        shards = [dict(shard_id=name, missing_row_ids=list(rows) if "v051" <= name <= "v057" or name > "v076" else [])
                  for name, rows in batches.items()]
        index = {}
        roster.annotate_val_coverage(index, batches, shards)
        source_shards = index["input_releases"]["by_shard"]
        missing = {name: s["missing_analysis_rows"] for name, s in source_shards.items() if s["missing_analysis_rows"]}
        self.assertEqual(missing, {"e007": 10, "e008": 110, "e011": 63, "e012": 99})
        self.assertEqual(sum(s["missing_interior_waveforms"] for s in source_shards.values()), 282 * 14)

        next(s for s in shards if s["shard_id"] == "v051")["missing_row_ids"] = []
        roster.annotate_val_coverage(index, batches, shards)
        source_shards = index["input_releases"]["by_shard"]
        self.assertEqual(source_shards["e007"], dict(execution_rows=137, delivered_execution_rows=137,
                         analysis_rows=135, delivered_analysis_rows=135, missing_analysis_rows=0, missing_interior_waveforms=0))
        self.assertEqual(source_shards["e008"]["delivered_analysis_rows"], 9)
        self.assertEqual(source_shards["e008"]["missing_interior_waveforms"], 101 * 14)
        self.assertEqual(sum(s["missing_interior_waveforms"] for s in source_shards.values()), 263 * 14)

    def test_partial_compression_coverage_uses_the_registered_single_fault(self):
        population = roster.analysis_primary_rows()
        vocal_rows = [row for row in population.values() if row["vocal_label"] == "vocal"]
        single_comp = next(row["row_id"] for row in vocal_rows if row["focus_fault"] == "comp")
        clipped_comp = next(row["row_id"] for row in vocal_rows if row["types"] == ["comp"] and row["hidden_clipping"][0])
        ready = {single_comp, clipped_comp}
        batches = registered_batches()
        shards = [dict(shard_id=name, missing_row_ids=sorted(rows.keys() - ready)) for name, rows in batches.items()]
        index = {}
        roster.annotate_val_coverage(index, batches, shards)
        scope = index["analysis_eligibility"]
        self.assertEqual(scope["vocal"]["ready_keys"], 32)
        comp = scope["focus_faults"]["comp"]
        self.assertEqual((comp["ready_sources"], comp["ready_rows"], comp["vocal"]["ready_keys"]), (1, 1, 16))
        self.assertEqual(comp["expected_rows"], 64)

    def test_population_and_original_float_curve_through_a_partial_release(self):
        batches = registered_batches()
        rows = {r: v for batch in batches.values() for r, v in batch.items()}
        self.assertEqual((len(batches), len(rows), len({r["source_id"] for r in rows.values()})), (84, 1580, 279))
        self.assertTrue(all(len(b) <= 21 for b in batches.values()))
        self.assertFalse(set(timing.selector_ids().values()) & {r["source_id"] for r in rows.values()})
        batch = batches["v001"]
        key = next(iter(batch))
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source = root / "native"
            source.mkdir()
            out = root / blend.VAL_OUT
            out.mkdir()
            ref = "c3/native"
            x = np.linspace(-.4,.4,64, dtype=np.float32).reshape(32,2)
            sf.write(source/"x.flac", x, blend.RATE, subtype="PCM_24")
            sf.write(source/"s.wav", x[::-1], blend.RATE, subtype="PCM_16")
            def pin(file):
                return dict(ref=ref, version=2, path=file, sha256=hashlib.sha256((source/file).read_bytes()).hexdigest())
            row = dict(batch[key], types=batch[key]["effect"].split("|"), status="READY", reason="", x=pin("x.flac"), s=pin("s.wav"))
            c3 = dict(design_commit=blend.VAL_DESIGN, revision=blend.VAL_REVISION, role="held_out_for_design",
                      status="FINAL", rows=[row])
            projected = blend.val_release(c3, "v001", batch)
            spec = dict(split="SONIC_VAL", design_commit=blend.VAL_DESIGN, shard_id="v001", expected=batch,
                        input_manifest=dict(ref=ref, version=2, path="manifest.json"), kernel_ref="c4/render")
            with patch.object(blend, "FULL", 32), patch.object(blend, "SUPPORT", 16):
                manifest, new, reused, byte_count = blend.render(spec, projected, [], root, out)
                self.assertEqual((manifest["status"], new, reused), ("PARTIAL", 1, 0))
                self.assertGreater(byte_count, 0)
                ready = [r for r in manifest["rows"] if r["status"] == "READY"]
                self.assertEqual(len(ready), 16)
                self.assertEqual((ready[0]["audio"], ready[-1]["audio"]), (row["s"], row["x"]))
                expected = .05*sf.read(source/"x.flac")[0][:16] + .95*sf.read(source/"s.wav")[0][:16]
                output, _ = sf.read(root/ready[1]["audio"]["path"], dtype="float32")
                np.testing.assert_array_equal(output, expected.astype(np.float32))
                _, new, reused, size = blend.render(spec, projected, [manifest], root, out)
                self.assertEqual((new, reused, size), (0,1,0))
                bad_key = list(batch)[1]
                bad = dict(batch[bad_key], types=batch[bad_key]["effect"].split("|"), status="READY", reason="",
                           x=dict(row["x"], path="absent.flac"), s=row["s"])
                updated = blend.val_release(dict(c3, rows=[bad]), "v001", batch)
                failed, *_ = blend.render(spec, updated, [manifest], root, out)
                errors = [r for r in failed["rows"] if r["status"] == "ERROR"]
                self.assertEqual(len(errors), 16)
                self.assertTrue(all(r["row_id"] == bad_key and r["audio"] is None and r["reason"] for r in errors))
                later, *_ = blend.render(spec, projected, [failed], root, out)
                self.assertEqual(later["issues"][bad_key], failed["issues"][bad_key])
            with self.assertRaises(ValueError):
                blend.val_release(dict(c3, role="separator_selection"), "v001", batch)
            with self.assertRaises(ValueError):
                blend.val_release(dict(c3, rows=[dict(row, types=["wrong"])]), "v001", batch)
            with self.assertRaises(ValueError):
                blend.val_release(dict(c3, rows=[dict(row, prompt="different")]), "v001", batch)


class SelectorTimes(unittest.TestCase):
    def setUp(self):
        self.ids = {"101_deg1": "101", "102_deg1": "102"}
        self.key = ("c2/selector", 1)
        settings = dict(device="cuda:0", dtype="float32", batch_size=1, tf32=True, tf32_cudnn=True, amp=False)
        self.run = dict(key=self.key, image="same-image", summary={}, rows=[], manifest=dict(
            input_manifest=dict(ref="c3/pr5", version=1, path="selector_pr5/manifest.json", sha256="c"*64), rows=[]))
        for model in timing.MODELS:
            self.run["summary"][model] = dict(settings=settings.copy(), gpu="Tesla T4", allocated_gpus=2,
                used_gpus=1, torch="2.5.1", cuda="12.4", warmup_calls=0, weight_sha256="a"*64,
                decoder_load_s=1, separator_load_s=2, post_pr5_wall_s=20)
            for rid, sid in self.ids.items():
                row = dict(row_id=rid, source_id=sid, separator=model, arm=model, status="READY", reason="",
                           measurement_ref=self.key[0], measurement_version=1)
                self.run["manifest"]["rows"].append(dict(row, reused=False, audio={"sha256":"b"*64}))
                self.run["rows"].append(dict(row, read_s=1, separator_s=2, decoder_s=3, inference_s=5,
                                             write_readback_s=1, row_wall_s=7, frames=blend.FULL, sample_rate=blend.RATE))
        h = dict(image="same-image", active_gpu="Tesla T4", allocated_devices=["Tesla T4"]*2, torch_version="2.5.1",
                 cuda_version="12.4", active_device="cuda:0", batch_rows=1, precision="FP32", tf32=True,
                 amp=False, warm_up_rows=0)
        self.stage = dict(ref="c3/pr5", version=1, file_sha256="c"*64, hardware=h, pr5_worker_wall_s=22, setup_s=5,
                          model_load_s=3, rows=[dict(row_id=k, source_id=s, status="READY", timing_ref="c3/pr5",
                              latent=dict(ref="c3/pr5", version=1, path=f"selector_pr5/items/{k}/latents.npz"),
                              input_io_s=0.1, pr5_inference_s=2.25, output_io_s=0.15, row_wall_s=2.5)
                              for k,s in self.ids.items()])

    def test_same_inputs_and_disjoint_measured_stages(self):
        heads, rows = timing.tables(self.ids, [self.run], [self.stage])
        self.assertEqual(len(rows), 6)
        self.assertTrue(all(r["paired_pr5_rows"] == 1 and r["paired_pr5_audio_s"] == 30
                            and r["paired_pr5_inference_s"] == 2.25 and r["paired_staged_inference_s"] == 7.25
                            and r["pr5_timing_refs"] == "c3/pr5@1" for r in rows))
        for h in heads:
            self.assertEqual((h["full_direct_s"], h["full_staged_s"], h["post_pr5_wall_s"]), (None,37,20))
            self.assertEqual(h["full_staged_s_per_audio_s"], 37/60)
            self.assertEqual(h["paired_rows"], 2)
            self.assertTrue(h["protocol_hardware_and_batch"])
        for stage in [[], [dict(self.stage, rows=self.stage["rows"][:1])],
                      [dict(self.stage, hardware=dict(self.stage["hardware"], active_gpu="P100"))]]:
            if stage and len(stage[0]["rows"]) == 1:
                with self.assertRaisesRegex(ValueError, "absent"):
                    timing.tables(self.ids, [self.run], stage)
            else:
                heads,_ = timing.tables(self.ids, [self.run], stage)
                self.assertTrue(all(h["full_staged_s"] is None for h in heads))
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            timing.tables(self.ids, [self.run,self.run], [self.stage])

    def test_same_worker_joins_two_stage_clocks_with_distinct_manifest_paths(self):
        ref, version = self.run["key"]
        self.stage.update(ref=ref, version=version)
        self.run["manifest"]["input_manifest"].update(ref=ref, version=version)
        for row in self.stage["rows"]:
            row["timing_ref"] = ref
            row["latent"].update(ref=ref, version=version)
        heads, _ = timing.tables(self.ids, [self.run], [self.stage])
        for row in heads:
            sources = json.loads(row["measured_chain"])
            upstream, = sources["pr5"]
            restored, = sources["c2"]
            self.assertEqual((upstream["ref"], upstream["path"]), (ref, "selector_pr5/manifest.json"))
            self.assertEqual((restored["ref"], restored["path"]), (ref, "selector/manifest.json"))
            self.assertEqual(restored["input_manifest"]["sha256"], upstream["sha256"])
            self.assertEqual((row["pr5_wall_from_load_s"], row["post_pr5_wall_s"],
                              row["full_staged_s"], row["native_audio_s"]), (17, 20, 37, 60))
            self.assertIsNone(row["full_direct_s"])
            self.assertTrue(row["complete_comparable_pipeline_timing"])
            self.assertNotIn("hai worker", row["time_note"])

    def test_missing_c2_input_digest_keeps_stage_costs_and_leaves_pipeline_unpaired(self):
        from copy import deepcopy

        no_digest = deepcopy(self.run)
        del no_digest["manifest"]["input_manifest"]["sha256"]
        heads, tracks = timing.tables(self.ids, [no_digest], [self.stage])
        for row in heads:
            self.assertEqual((row["ready_rows"], row["post_pr5_wall_s"], row["shared_pr5_wall_from_load_s"]),
                             (2, 20, 17))
            self.assertIsNone(row["pr5_wall_from_load_s"])
            self.assertIsNone(row["full_staged_s_per_audio_s"])
            self.assertFalse(row["complete_comparable_pipeline_timing"])
            self.assertIn("SHA-256", row["time_note"])
        for row in tracks:
            self.assertEqual((row["inference_s"], row["shared_pr5_inference_s"], row["paired_pr5_rows"]),
                             (5, 2.25, 0))
            self.assertIsNone(row["paired_staged_inference_s"])

        # A retry can point to the same version while omitting the digest of its own input.
        no_digest["key"] = ("c2/retry", 1)
        for row in no_digest["manifest"]["rows"]:
            row["reused"] = True
        heads, tracks = timing.tables(self.ids, [self.run, no_digest], [self.stage])
        self.assertTrue(all(row["post_pr5_wall_s"] == 40 and row["full_staged_s"] is None for row in heads))
        self.assertTrue(all(row["paired_pr5_rows"] == 1 for row in tracks))

    def test_native_staging_is_shared_and_kept_outside_restoration_wall(self):
        ids = timing.selector_ids()
        shared = timing.shared_native_stage(ids)
        self.assertEqual((shared["shared_native_ready_tracks"], shared["shared_native_ready_rows"],
                          shared["shared_native_audio_s"]), (24, 168, 5040))
        self.assertAlmostEqual(shared["shared_native_transport_wall_s"], 703.159403298)
        heads, _ = timing.tables(ids, [], [], transport=shared)
        self.assertTrue(all(h["shared_native_audio_s"] == 5040 and h["native_audio_s"] == 0
                            and h["post_pr5_wall_s"] is None and h["full_staged_s"] is None for h in heads))
        heads, _ = timing.tables(self.ids, [self.run], [self.stage], transport={"shared_native_transport_wall_s":700})
        self.assertTrue(all(h["full_staged_s"] == 37 for h in heads))

    def test_one_t4_pr5_is_reported_before_c2_without_admitting_it_for_selection(self):
        self.stage["hardware"].update(allocated_devices=["Tesla T4"], matches_registered_hardware=False)
        heads, tracks = timing.tables(self.ids, [], [self.stage])
        for row in heads:
            self.assertEqual((row["shared_pr5_ready_rows"], row["shared_pr5_native_audio_s"]), (2,60))
            self.assertEqual((row["shared_pr5_worker_wall_s"], row["shared_pr5_setup_s"],
                              row["shared_pr5_model_load_s"], row["shared_pr5_wall_from_load_s"]), (22,5,3,17))
            attempt, = json.loads(row["shared_pr5_attempts"])
            self.assertEqual(attempt["hardware"]["allocated_devices"], ["Tesla T4"])
            self.assertFalse(row["shared_pr5_matches_registered_hardware"])
            self.assertIsNone(row["full_staged_s"])
        for row in tracks:
            self.assertEqual((row["shared_pr5_timed_rows"], row["shared_pr5_inference_s"]), (1,2.25))
            self.assertEqual(row["paired_pr5_rows"], 0)
        heads,_ = timing.tables(self.ids, [self.run], [self.stage])
        self.assertTrue(all(h["full_staged_s"] is None and not h["complete_comparable_pipeline_timing"] for h in heads))
        for arm in self.run["summary"].values():
            arm["allocated_gpus"] = 1
        heads,_ = timing.tables(self.ids, [self.run], [self.stage])
        self.assertTrue(all(h["full_staged_s"] == 37 and not h["protocol_hardware_and_batch"]
                            and not h["complete_comparable_pipeline_timing"] for h in heads))

    def test_c1_189_default_export_records_zero_row_preflight_once_outside_arm_clocks(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            evidence = root / "hardware_check.json"
            evidence.write_bytes(subprocess.check_output(["git", "show", f"{timing.CHECK_PIN}:{timing.CHECK_PATH}"]))
            dest = root / "output"
            cmd = [sys.executable, timing.__file__, "--pr5-hardware-check", str(evidence), "--output", str(dest)]
            subprocess.run(cmd, cwd=ROOT, check=True)
            history_bytes = (dest / timing.PR5_HISTORY).read_bytes()
            attempts = json.loads(history_bytes)["attempts"]
            self.assertEqual(len(attempts), 2)
            failed, = [a for a in attempts if a["ref"] == timing.CHECK_REF]
            self.assertEqual((failed["version"], failed["requested_rows"], failed["ready_rows"],
                              failed["successful_native_audio_s"]), (1, 168, 0, 0))
            hw = failed["allocation_check"]
            self.assertEqual((hw["sha256"], hw["started_pr5"], hw["status"]), (timing.CHECK_SHA, False, "ALLOCATION_MISMATCH"))
            self.assertEqual((hw["driver_devices"], hw["cuda_devices"]), (["Tesla T4"] * 2, ["Tesla T4"]))
            self.assertEqual(hw["allocation_check_s"], 2.14293675)
            self.assertAlmostEqual(hw["allocation_check_gpu_hours"], 2 * 2.14293675 / 3600)
            self.assertIsNone(failed["pr5_manifest"])
            self.assertIsNone(failed["pr5_wall_from_load_s"])
            self.assertIsNone(failed["pr5_s_per_new_audio_s"])
            with (dest / "selector_timing.csv").open() as stream:
                heads = list(csv.DictReader(stream))
            for row in heads:
                self.assertEqual(row["shared_pr5_cost_history_sha256"], hashlib.sha256(history_bytes).hexdigest())
                self.assertNotIn(timing.CHECK_REF, row["measured_chain"])
                self.assertNotIn(timing.CHECK_REF, row["shared_pr5_attempts"])
                self.assertEqual((row["shared_pr5_worker_wall_s"], row["shared_pr5_ready_rows"],
                                  row["ready_rows"], row["full_staged_s_per_audio_s"]), ("2227.10630288", "168", "0", ""))
            subprocess.run(cmd, cwd=ROOT, check=True)
            self.assertEqual((dest / timing.PR5_HISTORY).read_bytes(), history_bytes)
            reduced = json.loads(history_bytes)
            reduced["attempts"].remove(next(a for a in reduced["attempts"] if a["ref"] == timing.CHECK_REF))
            prior_csv = (dest / "selector_timing.csv").read_bytes()
            with self.assertRaisesRegex(ValueError, "Include previously published"):
                timing.write_timing(dest, [{"model": "fixture"}], [{"row": "fixture"}], reduced)
            self.assertEqual((dest / timing.PR5_HISTORY).read_bytes(), history_bytes)
            self.assertEqual((dest / "selector_timing.csv").read_bytes(), prior_csv)
            evidence.write_bytes(evidence.read_bytes() + b"\n")
            with self.assertRaisesRegex(ValueError, "C1-189 pin"):
                timing.load_pr5_check(evidence)

    def test_successful_allocation_check_joins_one_render_without_charging_preload(self):
        check = dict(timing.load_pr5_check(), ref=self.stage["ref"], version=1, requested_rows=len(self.ids),
                     image=self.stage["hardware"]["image"], status="ELIGIBLE", reason="", started_pr5=True,
                     cuda_devices=["Tesla T4"] * 2, file_sha256="d"*64)
        del check["n_rendered"]
        self.stage.update(n_new=2, n_reused=0, new_audio_seconds=60)
        history = timing.pr5_attempt_history(self.ids, [self.stage], [self.stage], [check, check])
        item, = history["attempts"]
        self.assertEqual((item["pr5_wall_from_load_s"], item["pr5_s_per_new_audio_s"]), (17, 17/60))
        self.assertEqual(item["allocation_check"]["allocation_check_s"], 2.14293675)
        heads, _ = timing.tables(self.ids, [self.run], [self.stage])
        self.assertTrue(all(h["full_staged_s"] == 37 for h in heads))
        pending, = timing.pr5_attempt_history(self.ids, [], [], [check])["attempts"]
        self.assertIsNone(pending["ready_rows"])
        self.assertIsNone(pending["pr5_wall_from_load_s"])
        with self.assertRaisesRegex(ValueError, "Conflicting evidence"):
            timing.pr5_attempt_history(self.ids, [], [], [check, dict(check, file_sha256="e"*64)])
        with self.assertRaisesRegex(ValueError, "conflicts with its hardware"):
            timing.pr5_attempt_history(self.ids, [], [self.stage], [dict(check, started_pr5=False)])

    def test_timing_reexport_preserves_the_published_quality_render(self):
        job = dict(ref="c2/quality", version=1, sha256="a" * 64)
        history = dict(attempts=[])
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp)
            row = dict(quality_chain=json.dumps({"c2": [job]}), measured_chain="quality")
            timing.write_timing(dest, [row], [{"track": "fixture"}], history)
            for omitted_or_changed in ([], [dict(job, sha256="b" * 64)]):
                before = (dest / "selector_timing.csv").read_bytes()
                replacement = dict(row, quality_chain=json.dumps({"c2": omitted_or_changed}))
                with self.assertRaisesRegex(ValueError, "previously published C2 quality render"):
                    timing.write_timing(dest, [replacement], [{"track": "fixture"}], history)
                self.assertEqual((dest / "selector_timing.csv").read_bytes(), before)
            timing.write_timing(dest, [dict(row, measured_chain="replicate")], [{"track": "fixture"}], history)
            with (dest / "selector_timing.csv").open() as stream:
                saved, = csv.DictReader(stream)
            self.assertEqual(saved["measured_chain"], "replicate")
            self.assertEqual(json.loads(saved["quality_chain"])["c2"], [job])

    def test_stopped_preflight_keeps_its_pending_manifest_outside_render_clocks(self):
        check = dict(timing.load_pr5_check(), ref=self.stage["ref"], requested_rows=len(self.ids),
                     image=self.stage["hardware"]["image"])
        pending = [dict(row_id=rid, source_id=sid, status="PENDING", s=None, latent=None)
                   for rid, sid in self.ids.items()]
        stage = dict(self.stage, status="PARTIAL", n_requested=len(pending), n_ready=0, n_new=0,
                     n_reused=0, new_audio_seconds=0, setup_s=None, model_load_s=None,
                     pr5_worker_wall_s=0.000004304, rows=pending)
        history = timing.pr5_attempt_history(self.ids, [], [], [check, check], initial_manifests=[stage, stage])
        item, = history["attempts"]
        self.assertEqual((item["ready_rows"], item["successful_native_audio_s"]), (0, 0))
        proof = item["pending_manifest"]
        self.assertEqual(proof["sha256"], stage["file_sha256"])
        self.assertEqual(proof["reported_pr5_worker_wall_s"], 0.000004304)
        self.assertEqual(proof["clock_process_attribution"], "UNVERIFIED")
        self.assertNotIn("initialization_wall_s", proof)
        self.assertEqual(proof["pending_rows"], len(self.ids))
        self.assertTrue(all(item[k] is None for k in ("pr5_manifest", "pr5_wall_from_load_s", "pr5_s_per_new_audio_s")))
        for invalid in [dict(stage, model_load_s=1), dict(stage, n_new=1), dict(stage, rows=self.stage["rows"])]:
            with self.subTest(invalid=invalid), self.assertRaisesRegex(ValueError, "stopped hardware check"):
                timing.pr5_attempt_history(self.ids, [], [], [check], initial_manifests=[invalid])
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp)
            legacy_item = dict(item)
            legacy_item.pop("pending_manifest")
            legacy_item["initial_manifest"] = dict(path=proof["path"], sha256=proof["sha256"],
                                                   initialization_wall_s=0.000004304)
            legacy = dict(history, attempts=[legacy_item])
            timing.write_timing(dest, [{"model": "fixture"}], [{"track": "fixture"}], legacy)
            timing.write_timing(dest, [{"model": "fixture"}], [{"track": "fixture"}], history)
            saved, = json.loads((dest / timing.PR5_HISTORY).read_bytes())["attempts"]
            self.assertNotIn("initial_manifest", saved)
            self.assertEqual(saved["pending_manifest"], proof)
            check_only = timing.pr5_attempt_history(self.ids, [], [], [check])
            with self.assertRaisesRegex(ValueError, "Include previously published"):
                timing.write_timing(dest, [{"model": "fixture"}], [{"track": "fixture"}], check_only)

    def test_device_pair_keeps_diagnostic_and_gate_costs_separate_for_one_attempt(self):
        ref, attempt = self.stage["ref"], "a" * 32
        check = dict(timing.load_pr5_check(), ref=ref, attempt_id=attempt, requested_rows=len(self.ids),
                     image=self.stage["hardware"]["image"])
        proc = dict(ref=ref, version=1, attempt_id=attempt, pid=9, ppid=7, cuda_visible_devices_at_entry=None)
        pair = dict(ref=ref, version=1, attempt_id=attempt, file_sha256="d" * 64, frozen_source_sha256="e" * 64,
                    parent=proc, child=dict(proc, pid=10, ppid=9), pr5_entry=proc, diagnostic_wall_s=12,
                    diagnostic_gpu_hours=24/3600, original_outputs={
                        "hardware_check.json": dict(bound=True, issued_sha256=check["file_sha256"]),
                        "manifest.json": dict(bound=False, issued_sha256="f" * 64)})
        trace = dict(ref=ref, version=1, attempt_id=attempt, file_sha256="1"*64, pid=63, ppid=9,
                     gate_names=check["cuda_devices"], cuda_visible_devices_at_entry="0",
                     cuda_visible_devices_after_import="0", started_unix_ns=100, ended_unix_ns=200,
                     initial_exec_mask={"status": "OBSERVED", "values": []},
                     mask_at_python_entry={"python": "0", "libc": "0"})
        spawn = dict(ref=ref, version=1, attempt_id=attempt, file_sha256="2"*64, pid=9, ppid=7,
                     env_argument="inherited", mask={"python": None, "libc": None},
                     before_call_unix_ns=90, after_call_unix_ns=210)
        parent = dict(ref=ref, version=1, attempt_id=attempt, file_sha256="3"*64, pid=9, ppid=7,
                      trace_start_perf_ns=1_000_000_000, allocation_start_perf_ns=1_025_000_000,
                      before_allocation_check_s=0.025, trace_stop_unix_ns=50,
                      samples=[dict(stage="allocation_start", unix_ns=20),
                               dict(stage="before_spawn", unix_ns=48, mask={"python": "0", "libc": "0"})])
        history = timing.pr5_attempt_history(self.ids, [], [], [check, check], device_pairs=[pair, pair],
                                             gate_children=[trace, trace], gate_spawns=[spawn, spawn],
                                             gate_parents=[parent, parent])
        item, = history["attempts"]
        self.assertEqual(item["gate_child"]["timing_scope"], "INCLUDED_IN_ALLOCATION_CHECK")
        self.assertEqual(item["gate_child"]["sha256"], trace["file_sha256"])
        self.assertEqual(item["gate_child"]["cuda_visible_devices_at_entry"], "0")
        self.assertEqual(item["gate_spawn"]["timing_scope"], "INCLUDED_IN_ALLOCATION_CHECK")
        self.assertEqual(item["gate_spawn"]["sha256"], spawn["file_sha256"])
        self.assertEqual(item["gate_spawn"]["mask"], {"python": None, "libc": None})
        self.assertEqual(item["gate_parent"]["sha256"], parent["file_sha256"])
        self.assertEqual(item["gate_parent"]["before_allocation_check_s"], 0.025)
        self.assertAlmostEqual(item["gate_parent"]["before_allocation_gpu_hours"], 0.025*2/3600)
        self.assertEqual(item["gate_parent"]["pre_spawn_sample_unix_ns"], 48)
        self.assertEqual(item["gate_parent"]["pre_spawn_sample_mask"], {"python": "0", "libc": "0"})
        self.assertFalse(item["gate_parent"]["pre_spawn_observations_agree"])
        with self.assertRaisesRegex(ValueError, "matching spawn"):
            timing.pr5_attempt_history(self.ids, [], [], [check], device_pairs=[pair],
                                       gate_children=[trace], gate_parents=[parent])
        later_call = dict(spawn, before_call_unix_ns=35_000_000_050, after_call_unix_ns=38_000_000_020)
        observed = timing.gate_parent_record(parent, later_call, check)
        self.assertEqual(observed["before_allocation_check_s"], 0.025)
        self.assertEqual(observed["parent_stop_to_call_unix_s"], 35)
        self.assertEqual(observed["allocation_sample_to_call_end_unix_s"], 38)
        for change in (dict(pid=10), dict(attempt_id="f"*32), dict(before_allocation_check_s=35),
                       dict(samples=[]), dict(samples=parent["samples"]*2)):
            with self.subTest(parent_change=change), self.assertRaises(ValueError):
                timing.gate_parent_record(dict(parent, **change), spawn, check)
        self.assertEqual(item["gate_child"]["initial_exec_mask"]["values"], [])
        self.assertEqual(item["gate_child"]["mask_at_python_entry"]["libc"], "0")
        for bad_spawn in (dict(spawn, pid=7), dict(spawn, attempt_id="f"*32), dict(spawn, before_call_unix_ns=101),
                          dict(spawn, after_call_unix_ns=199), dict(spawn, env_argument="replacement")):
            with self.subTest(spawn=bad_spawn), self.assertRaisesRegex(ValueError, "Parent spawn trace"):
                timing.pr5_attempt_history(self.ids, [], [], [check], device_pairs=[pair],
                                           gate_children=[trace], gate_spawns=[bad_spawn])
        for mismatch in (dict(trace, ref="other/run"), dict(trace, ppid=99), dict(trace, attempt_id="b"*32),
                         dict(trace, gate_names=["Tesla T4"]*2)):
            with self.subTest(mismatch=mismatch), self.assertRaises(ValueError):
                timing.pr5_attempt_history(self.ids, [], [], [check], device_pairs=[pair], gate_children=[mismatch])
        self.assertEqual(item["device_pair"]["diagnostic_wall_s"], 12)
        self.assertEqual(item["device_pair"]["diagnostic_gpu_hours"], 24/3600)
        self.assertEqual(item["allocation_check"]["allocation_check_s"], check["allocation_check_s"])
        self.assertEqual((item["ready_rows"], item["successful_native_audio_s"]), (0, 0))
        self.assertIsNone(item["pr5_wall_from_load_s"])
        self.assertIsNone(item["pr5_s_per_new_audio_s"])
        with self.assertRaisesRegex(ValueError, "different parent"):
            timing.pr5_attempt_history(self.ids, [], [], [check], device_pairs=[dict(pair, child=dict(proc, ppid=2))])
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp)
            timing.write_timing(dest, [{"model": "fixture"}], [{"track": "fixture"}], history)
            with self.assertRaisesRegex(ValueError, "gate_parent.json"):
                without_parent = timing.pr5_attempt_history(self.ids, [], [], [check], device_pairs=[pair],
                                                            gate_children=[trace], gate_spawns=[spawn])
                timing.write_timing(dest, [{"model": "fixture"}], [{"track": "fixture"}], without_parent)
            with self.assertRaisesRegex(ValueError, "gate_spawn.json"):
                without_spawn = timing.pr5_attempt_history(self.ids, [], [], [check], device_pairs=[pair], gate_children=[trace])
                timing.write_timing(dest, [{"model": "fixture"}], [{"track": "fixture"}], without_spawn)
            with self.assertRaisesRegex(ValueError, "gate_child.json"):
                without_trace = timing.pr5_attempt_history(self.ids, [], [], [check], device_pairs=[pair])
                timing.write_timing(dest, [{"model": "fixture"}], [{"track": "fixture"}], without_trace)
            with self.assertRaisesRegex(ValueError, "device_pair.json"):
                timing.write_timing(dest, [{"model": "fixture"}], [{"track": "fixture"}],
                                    timing.pr5_attempt_history(self.ids, [], [], [check]))

        check = dict(check, started_pr5=True, status="ELIGIBLE", reason="", cuda_devices=["Tesla T4"]*2)
        stage = dict(self.stage, attempt_id=attempt)
        with self.assertRaisesRegex(ValueError, "not bound"):
            timing.pr5_attempt_history(self.ids, [], [stage], [check], device_pairs=[pair])
        pair["original_outputs"]["manifest.json"] = dict(bound=True, issued_sha256=stage["file_sha256"])
        history = timing.pr5_attempt_history(self.ids, [], [stage], [check], device_pairs=[pair])
        self.assertEqual(history["attempts"][0]["pr5_wall_from_load_s"], stage["pr5_worker_wall_s"] - stage["setup_s"])
        for other in (dict(stage, file_sha256="b" * 64), dict(stage, attempt_id="c" * 32)):
            with self.assertRaisesRegex(ValueError, "different issued manifest"):
                timing.pr5_attempt_history(self.ids, [], [other], [check], device_pairs=[pair])

    def test_shared_pr5_sample_and_child_use_monotonic_time_across_clock_steps(self):
        identity = dict(ref="c2/clocked", version=1, attempt_id="attempt", pid=9)
        mask = dict(python=None, libc=None)

        def point(tick, step=0):
            return dict(perf_ns=tick, unix_ns=1000 + tick + step)

        def capture(read_start):
            sample = dict(identity, sample_id=f"attempt/9/before_spawn/{read_start}",
                          read_start=point(read_start), read_end=point(120), mask=mask)
            raw = json.dumps(sample, sort_keys=True, separators=(",", ":")).encode()
            return dict(sample=sample, sha256=hashlib.sha256(raw).hexdigest())

        shared = capture(115)
        parent = dict(identity, ppid=7, file_sha256="a"*64, trace_start_perf_ns=50, allocation_start_perf_ns=100,
                      before_allocation_check_s=50e-9, trace_stop_perf_ns=125, trace_stop_unix_ns=1125,
                      samples=[dict(point(101), stage="allocation_start"),
                               dict(point(120), stage="before_spawn", mask=mask, shared=shared)])
        for shift in (0, -35_900_000_000, 35_900_000_000):
            with self.subTest(shift=shift):
                spawn = dict(identity, ppid=7, file_sha256="b"*64, env_argument="inherited", mask=mask, shared=shared,
                             call_start=point(130), call_end=point(190, shift),
                             before_call_unix_ns=1130, after_call_unix_ns=1190+shift)
                child = dict(attempt_id="attempt", ppid=9, started_perf_ns=140, ended_perf_ns=180,
                             started_unix_ns=1140, ended_unix_ns=1180+shift)
                check = dict(driver_devices=["Tesla T4"]*2, gate_clock=dict(start=point(100), end=point(200, shift)),
                             allocation_check_s=100e-9)
                result = timing.gate_spawn_record(spawn, child, clocked=True)
                self.assertEqual(result["timing_scope"], "INCLUDED_IN_ALLOCATION_CHECK")
                measured = timing.gate_parent_record(parent, spawn, check)["shared_sample"]
                self.assertEqual(measured, dict(sample_id="attempt/9/before_spawn/115", sha256=shared["sha256"],
                                                gate_elapsed_ns=100, read_elapsed_ns=5, gate_wall_minus_elapsed_ns=shift))
        for different_sample in (capture(116), dict(shared, sha256="f"*64)):
            with self.assertRaisesRegex(ValueError, "same original sample"):
                timing.gate_parent_record(parent, dict(spawn, shared=different_sample), check)
        with self.assertRaisesRegex(ValueError, "monotonic timestamps"):
            timing.gate_spawn_record(spawn, dict(child, started_perf_ns=129), clocked=True)
        with self.assertRaisesRegex(ValueError, "allocation stopwatch"):
            timing.gate_parent_record(parent, spawn, dict(check, allocation_check_s=110e-9))

    def test_foreign_unbound_manifest_contributes_only_its_observed_digest(self):
        check = dict(ref="c2/paired", version=1, started_pr5=False)
        old = b'{"ref":"c2/previous","version":1,"n_ready":1}'
        sha = hashlib.sha256(old).hexdigest()
        pair = dict(ref=check["ref"], version=1, original_outputs={"manifest.json": dict(bound=False, issued_sha256=sha)})
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "manifest.json").write_bytes(old)
            (root / "device_pair.json").write_text(json.dumps(pair))
            report, pending = timing.adjacent_pr5_evidence(root / "hardware_check.json", check)
            self.assertIsNone(pending)
            self.assertEqual(report["original_outputs"]["manifest.json"]["issued_sha256"], sha)
            (root / "manifest.json").write_bytes(old + b"\n")
            with self.assertRaisesRegex(ValueError, "Unbound manifest differs"):
                timing.adjacent_pr5_evidence(root / "hardware_check.json", check)

    def test_collected_preflight_requires_the_reports_listed_by_its_owner(self):
        ref = "owner/selector-pr5"
        hardware = json.dumps(dict(ref=ref, version=1, started_pr5=False)).encode()
        pair = json.dumps(dict(ref=ref, version=1, diagnostic_wall_s=14.5)).encode()
        child = b'{"observation":"child"}'
        data = {"hardware_check.json": hardware, "device_pair.json": pair, "gate_child.json": child}
        check = dict(json.loads(hardware), file_sha256=hashlib.sha256(hardware).hexdigest())
        with tempfile.TemporaryDirectory() as tmp:
            job = Path(tmp) / "timing-r4"
            folder = job / "collected/selector_pr5"
            folder.mkdir(parents=True)
            path = folder / "hardware_check.json"
            path.write_bytes(hardware)
            ledger = job / "manifest.json"
            outputs = [dict(path=f"collected/selector_pr5/{name}", sha256=hashlib.sha256(raw).hexdigest())
                       for name, raw in data.items()]
            outputs.append(dict(path="collected/other/gate_child.json", sha256="0"*64))
            record = dict(kernel_ref=ref, version=1, outputs=outputs)
            ledger.write_text(json.dumps(record))
            with self.assertRaisesRegex(ValueError, r"device_pair.json.*gate_child.json"):
                timing.adjacent_pr5_evidence(path, check)
            (folder / "device_pair.json").write_bytes(pair)
            (folder / "gate_child.json").write_bytes(child + b"\n")
            with self.assertRaisesRegex(ValueError, hashlib.sha256(child).hexdigest()):
                timing.adjacent_pr5_evidence(path, check)
            (folder / "gate_child.json").write_bytes(child)
            report, pending = timing.adjacent_pr5_evidence(path, check)
            self.assertEqual(report["diagnostic_wall_s"], 14.5)
            self.assertIsNone(pending)
            ledger.write_text(json.dumps(dict(record, version=2)))
            with self.assertRaisesRegex(ValueError, "different releases"):
                timing.adjacent_pr5_evidence(path, check)
            ledger.unlink()
            (folder / "gate_child.json").unlink()
            report, _ = timing.adjacent_pr5_evidence(path, check)
            self.assertEqual(report["file_sha256"], hashlib.sha256(pair).hexdigest())

    def test_after_load_failed_retry_charges_wall_once_and_keeps_unique_audio(self):
        import copy
        self.stage.update(stage_ref="c3/native", stage_sha256="a"*64, pipeline_sha256="b"*64,
                          roster_sha256=timing.SELECTOR_SHA, dataset_revision=blend.VAL_REVISION)
        failed = copy.deepcopy(self.stage)
        failed.update(ref="c3/failed", status="PARTIAL", pr5_worker_wall_s=9, setup_s=4, model_load_s=1.5)
        for row in failed["rows"]:
            row.update(status="ERROR", reason="failed export")
        heads, _ = timing.tables(self.ids, [self.run], [failed, self.stage])
        for h in heads:
            self.assertEqual((h["pr5_wall_from_load_s"], h["pr5_load_s"], h["full_staged_s"], h["native_audio_s"]),
                             (22, 4.5, 42, 60))
        failed["model_load_s"] = None
        heads, _ = timing.tables(self.ids, [self.run], [failed, self.stage])
        self.assertEqual(heads[0]["full_staged_s"], 42)
        self.assertIsNone(heads[0]["pr5_load_s"])
        failed["stage_sha256"] = "f"*64
        heads, _ = timing.tables(self.ids, [self.run], [failed, self.stage])
        self.assertIsNone(heads[0]["full_staged_s"])

    def test_distinct_timing_replicate_keeps_the_quality_upstream_and_render_separate(self):
        import copy
        quality = copy.deepcopy(self.run)
        quality["key"] = ("c2/quality", 1)
        original = copy.deepcopy(self.stage)
        original.update(ref="c3/quality-inputs", file_sha256="d"*64, pr5_worker_wall_s=111)
        original["hardware"]["allocated_devices"] = ["Tesla T4"]
        quality["manifest"]["input_manifest"].update(ref=original["ref"], sha256=original["file_sha256"])
        heads,_ = timing.tables(self.ids, [self.run], [self.stage], quality_runs=[quality], quality_stages=[original])
        for h in heads:
            q, t = json.loads(h["quality_chain"]), json.loads(h["measured_chain"])
            self.assertEqual((q["c2"][0]["ref"], q["pr5"][0]["ref"], q["pr5"][0]["worker_wall_s"]),
                             ("c2/quality", "c3/quality-inputs", 111))
            self.assertEqual((t["c2"][0]["ref"], t["pr5"][0]["ref"], h["pr5_refs"], h["full_staged_s"]),
                             ("c2/selector", "c3/pr5", "c3/pr5@1", 37))
            self.assertEqual(h["shared_pr5_worker_wall_s"], 22)
        with self.assertRaisesRegex(ValueError, "actual upstream"):
            timing.tables(self.ids, [self.run], [self.stage], quality_runs=[quality], quality_stages=[self.stage])

    def test_pr5_retry_counts_both_workers_and_checks_source_row_clocks(self):
        import copy
        first = copy.deepcopy(self.stage)
        first["ref"] = "c3/first"
        orig = first["rows"][0]
        orig.update(timing_ref=first["ref"], latent=dict(orig["latent"], ref=first["ref"]))
        first["rows"][1].update(status="ERROR", reason="interrupted at export")
        self.stage["rows"][0] = orig.copy()
        runs = [self.run]
        heads, tracks = timing.tables(self.ids, runs, [first, self.stage])
        self.assertTrue(all(h["pr5_load_s"] == 6 and h["full_staged_s"] == 54 and h["native_audio_s"] == 60 for h in heads))
        self.assertEqual(tracks[0]["pr5_timing_refs"], "c3/first@1")
        self.assertEqual((tracks[0]["shared_pr5_timed_observations"], tracks[0]["shared_pr5_inference_s"]), (1,2.25))
        heads, _ = timing.tables(self.ids, runs, [self.stage])
        self.assertIsNone(heads[0]["full_staged_s"])
        rid = orig["row_id"]
        self.run["pr5_rows"] = {rid:dict(ref=first["ref"], version=1, **{k:orig[k] for k in ("input_io_s","pr5_inference_s","output_io_s","row_wall_s")})}
        self.run["pr5_rows"][rid]["pr5_inference_s"] += 1
        with self.assertRaisesRegex(ValueError, "C2 timing"):
            timing.tables(self.ids, runs, [first, self.stage])

    def test_reads_c2_collection_format_and_refuses_a_dev_fixture(self):
        protocol = json.loads(subprocess.check_output(["git", "show", blend.VAL_ROSTER_PIN+":docs/v35/sonic_val/pipeline.json"]))
        weights = protocol["separator_set"]["weight_sha256"]
        arms = protocol["selection"]["input_separator_arm_ids"]
        manifest = self.run["manifest"]
        manifest.update(design_commit=blend.VAL_DESIGN, role="VAL_SELECTOR", roster_sha256=timing.SELECTOR_SHA,
                        weights=weights, checkpoint_sha256=timing.CHECKPOINT, freeze=protocol["primary_method"]["freeze"],
                        w=0.5, native_frames=blend.FULL, sample_rate=blend.RATE, scoring_support=[0, blend.SUPPORT])
        for entry, raw in zip(manifest["rows"], self.run["rows"]):
            model = entry["separator"]
            entry.update(arm=arms[model], weight_sha256=weights[model], w=0.5)
            raw["arm"] = arms[model]
            self.run["summary"][model]["weight_sha256"] = weights[model]
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp)
            out = folder / "collected/selector"
            out.mkdir(parents=True)
            (folder/"manifest.json").write_text(json.dumps(dict(kernel_ref=self.key[0],version=1,code_commit=blend.VAL_ROSTER_PIN)))
            (out/"manifest.json").write_text(json.dumps(manifest))
            result = dict(split="VAL_SELECTOR", arms=self.run["summary"])
            (out/"result.json").write_text(json.dumps(result))
            with (out/"timing.csv").open("w", newline="") as stream:
                writer = csv.DictWriter(stream, fieldnames=list(self.run["rows"][0]))
                writer.writeheader()
                writer.writerows(self.run["rows"])
            loaded = timing.load_c2(folder)
            self.assertEqual(loaded["key"], self.key)
            headers,_ = timing.tables(self.ids, [loaded], [])
            self.assertEqual(headers[0]["post_pr5_wall_s"], 20)
            (out/"result.json").write_text(json.dumps(dict(result, split="DEV_FIT")))
            with self.assertRaisesRegex(ValueError, "selector outputs"):
                timing.load_c2(folder)

    def test_reuse_keeps_original_time_and_missing_rows_keep_their_reason(self):
        import copy
        retry = copy.deepcopy(self.run)
        retry["key"] = ("c2/retry",1)
        for row in retry["manifest"]["rows"]:
            row["reused"] = True
        for a in retry["summary"].values():
            a["post_pr5_wall_s"] = 4
        headers,_ = timing.tables(self.ids, [self.run, retry], [self.stage])
        self.assertEqual((headers[0]["native_audio_s"], headers[0]["post_pr5_wall_s"], headers[0]["reused_observations"]), (60,24,2))
        headers,_ = timing.tables(self.ids, [retry], [self.stage])
        self.assertIsNone(headers[0]["post_pr5_s_per_audio_s"])
        self.run["manifest"]["rows"][0].update(status="ERROR", reason="worker error", audio=None)
        self.run["rows"][0].update(status="ERROR", reason="worker error")
        headers,tracks = timing.tables(self.ids, [self.run], [self.stage])
        self.assertEqual((headers[0]["error_observations"], headers[0]["native_audio_s"], headers[0]["paired_rows"]), (1,30,1))
        self.assertIsNone(headers[0]["full_staged_s"])
        self.assertIn("worker error", tracks[0]["missing"])
        headers,tracks = timing.tables(timing.selector_ids(), [], [])
        self.assertTrue(all(h["ready_rows"] == 0 and h["planned_rows"] == 168 and h["post_pr5_wall_s"] is None for h in headers))
        self.assertEqual(len(tracks),72)
