import sys
import tempfile
import unittest
import json
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts/lanes/c4"))
import ext_blend_v35 as blend
import ext_blend_job_v35 as jobs
from ext_blend_job_v35 import source_versions
from account_pool_c4 import ext_output_audience
from guards import validate_lease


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
            root = Path(temp)
            for n in range(1, 9):
                shard = f"s{n:03}"
                rows = [dict(released(f"{shard}_r{i}"), source_id=f"{shard}_track{i//4}") for i in range(20)]
                panels[shard] = {r["row_id"]: r for r in rows}
                previous = []
                pieces = [("p1", rows[:4], "PARTIAL"), ("final", rows, "FINAL")] if n == 1 else [("final", rows, "FINAL")]
                for suffix, available, status in pieces:
                    name = f"c4-v35-ext-blend-{shard}-{suffix}"
                    ref = "renderer/sc203-" + name
                    out = root / name / "collected" / blend.OUT
                    out.mkdir(parents=True)
                    spec = dict(self.spec, expected=panels[shard], shard_id=shard, kernel_ref=ref)
                    release = dict(design_commit=blend.DESIGN, shard_id=shard, status=status, rows=available)
                    manifest, fresh, _, size = blend.render(spec, release, previous, root, out)
                    previous.append(manifest)
                    (out / "result.json").write_text(json.dumps(dict(kernel_ref=ref, new_waveforms=14*fresh,
                        new_waveform_bytes=size, wall_s=1, cpu_s=0.5, gpu_h=0)))
            with patch.object(jobs, "JOBS", root), patch.object(jobs, "recipes", side_effect=panels.__getitem__):
                index = jobs.coverage()
        self.assertEqual((index["ready_sources"], index["ready_rows"], index["ready_keys"]), (40, 160, 2560))
        self.assertEqual((index["ready_aliases"], index["interior_waveforms"]), (320, 2240))
        self.assertEqual(index["summed_reported_cost"]["new_waveforms"], 2240)
        self.assertEqual(index["summed_reported_cost"]["worker_s"], 9)
        self.assertTrue(all(not s["missing_row_ids"] for s in index["shards"]))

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
