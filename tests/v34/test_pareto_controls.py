import csv
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest


ROOT = Path(__file__).resolve().parents[2]


def write_csv(path, rows):
    with path.open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)


@unittest.skipUnless(importlib.util.find_spec("matplotlib"), "P1 uses matplotlib")
class ParetoControls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from scripts.v34 import update_pareto

        cls.pareto = update_pareto

    def test_eq_table_keeps_partial_m1_but_plot_uses_full_pairs(self):
        folder = ROOT / "outputs/lanes/c3/devfit32_v34/sc203-c3-v34-deepafx-eq16-summary-r2"
        lines, plotted = self.pareto.focus_eq_results(folder)
        self.assertEqual(set(plotted), {"S", "X"})
        self.assertTrue(any("EQ trừ M1 | Audiobox PQ | 7/16 · 8/17" in line for line in lines))
        self.assertTrue(any("EQ trừ M1 | Mel-SSIM | 16/16 · 17/17" in line for line in lines))
        self.assertTrue(any("Mel-SSIM | 7/16 · 8/17 | —" in line and "48/10000" in line for line in lines))

    def test_joint_interval_with_missing_point_and_figure_grid_mismatch(self):
        row = dict(scope="DEV_FIT32", arm="IAD_SONIC_w0250", grid_points="16", n_sources="8",
                   target_sources="32", n_pairs="56", target_pairs="224", metric="mel_ssim",
                   target_pq="7.1", iad_s_pq_min="7.2", iad_s_pq_max="7.4",
                   point_status="OUTSIDE_JOINT_SUPPORT", draws="10", seed="42", both="2",
                   blend_only="6", iad_s_only="2", neither="0", mean_delta="", lo="", hi="",
                   conditional_lo="0", conditional_hi="0.2")
        point = dict(row, supported_draws="8")
        with TemporaryDirectory() as folder:
            path = Path(folder) / "e3_joint_controls.csv"
            with path.open("w", newline="") as stream:
                writer = csv.DictWriter(stream, fieldnames=row)
                writer.writeheader()
                writer.writerows((row, dict(row, metric="mmsnr")))
            lines, overlay = self.pareto.c3_joint_controls(path, [point])
            self.assertEqual(overlay["n_sources"], "8")
            self.assertTrue(any("— | [+0.00000, +0.20000] | Có điều kiện · 2/10" in line for line in lines))
            for changed in (dict(point, grid_points="11"), dict(point, n_pairs="55"), dict(point, seed="17")):
                self.assertIsNone(self.pareto.c3_joint_controls(path, [changed])[1])

    def test_practical_dft0_release_combines_only_the_matching_joint_grid(self):
        base = ROOT / "outputs/lanes/c3/devfit32_v34"
        summary = base / "sc203-c3-v34-dft0-e0-scalar32-r1/arm_summary.csv"
        with TemporaryDirectory() as folder:
            subprocess.run([sys.executable, str(ROOT / "scripts/v34/update_pareto.py"), str(summary),
                            "--output", folder], cwd=ROOT, check=True)
            report = (Path(folder) / "P1_PARETO.md").read_text()
        self.assertIn("DFT0 thực dụng | 32 |", report)
        self.assertIn("Ngoài miền chung | 3957 / 10000 | 5291 | 455 | 297", report)
        self.assertIn("6466–7586 | 10000", report)
        self.assertIn("IAD-shuffle w=0.25 | 32 |", report)
        self.assertIn("7.57027 | mel_ssim | +0.04541 | [+0.03781, +0.05811] | Có điều kiện · 7616/10000", report)
        self.assertEqual(report.count("7.57027 | mel_ssim | +0.04541"), 1)
        self.assertIn("6462 / 10000 | 1124 | 1154 | 1260 | 6462 / 10000", report)
        self.assertIn("8171 / 10000 | 530 | 861 | 438 | 8170–8171 / 10000", report)
        self.assertIn("-0.05479 [-0.07334, -0.03658] | 22 / 32", report)
        self.assertIn("35.54 [31.09, 48.53]", report)
        self.assertIn("R E3 / R tham chiếu", report)

    def test_full_blend_grid_retains_oracle_panel_and_distinct_matching_counts(self):
        base = ROOT / "outputs/lanes/c3/devfit32_v34/sc203-c3-v34-e3-blend11-full32-r1"
        with TemporaryDirectory() as folder:
            subprocess.run([sys.executable, str(ROOT / "scripts/v34/update_pareto.py"),
                            str(base / "arm_summary.csv"), "--output", folder], cwd=ROOT, check=True)
            report = (Path(folder) / "P1_PARETO.md").read_text()
        self.assertIn("[-0.03210, +0.60376]", report.splitlines()[0])
        self.assertIn("8241 / 10000", report)
        self.assertIn("6708 / 10000 | 1533 | 878 | 881", report)
        self.assertIn("6462 / 10000 | 1124 | 1154 | 1260", report)
        self.assertIn("## Bốn nguồn E2 ban đầu", report)
        self.assertIn("+0.05897 [+0.03490, +0.08418] | -0.00732 [-0.01759, +0.00245]", report)
        self.assertIn("9162/10000", report)
        self.assertIn("4722/10000", report)
        self.assertIn("8 / 9 | 12.84% | +0.00528", report)
        self.assertIn("Cả hai | +0.05096 [+0.02883, +0.08143] | Có điều kiện · 6462/10000 | 6462", report)
        self.assertIn("Cả hai | +0.03652 [+0.01587, +0.06484] | Có điều kiện · 8171/10000 | 8169", report)
        self.assertIn("+0.003336 [+0.000351, +0.007620] | 8756 / 10000 | 8714 | 8737 | 8695", report)
        self.assertIn("0.75 | 8 / 9 | — [+0.002355, +0.013282] | 2109 / 10000", report)
        self.assertIn("16 | 0.13719 | SCNet-small | +4.12 [-1.17, +11.05] | 9420 / 10000", report)
        self.assertIn("11 | Blend | 241 / 256 | 213 / 241", report)
        self.assertIn("16 | Blend | 241 / 256 | 205 / 241", report)
        self.assertIn("16 | Blend và IAD-S | 33 / 256 | 22 / 33", report)
        self.assertIn("16 | Blend | 9282 / 10000 | 9242 / 9282", report)
        self.assertIn("16 | Blend và IAD-S | 4825 / 10000 | 4800 / 4825", report)
        self.assertIn("HTDemucs | 17 / 119 | +9.50 [+6.31, +11.65] | 4667 / 10000 | 4667 / 4667", report)
        self.assertIn("0.25 | HTDemucs | 17 / 17 | 119 |", report)
        self.assertIn("HTDemucs | 17 / 119 | -0.09606 [-0.13092, -0.06152]", report)
        self.assertIn("HTDemucs | S | 9 / 9 | -0.20050 [-0.37855, -0.01675]", report)
        self.assertIn("SCNet-small | 17 / 119 | +4.84 [+2.22, +7.86] | 4635 / 10000 | 4610 / 4635", report)
        self.assertIn("16 | 8 / 9 | 8.00146 | 0.86447 | Mel-SSIM | -0.15948 [-0.20747, +0.05743] | 7832 / 10000 | 515 / 7832", report)
        self.assertIn("16 | 8 / 9 | 8.00146 | 0.86447 | ViSQOL | — |", report)

    def test_grid_change_requires_same_draws_and_paired_endpoints(self):
        row = dict(scope="FOCUS_union", arm="IAD_SONIC_w0250", reference="BLEND_AT_MATCHED_PQ",
                   grid_points="11", mean_delta="0.1", target_pq="7.5", n_sources="28", n_pairs="140",
                   draws="10", supported_draws="7", seed="42")
        old = [dict(row, metric=metric) for metric in ("mel_ssim", "mmsnr")]
        new = {(r["scope"], r["metric"]): dict(r, grid_points="16", supported_draws="8", mean_delta="0.09")
               for r in old}
        with TemporaryDirectory() as folder:
            path = Path(folder) / "e3_paired.csv"
            with path.open("w", newline="") as stream:
                writer = csv.DictWriter(stream, fieldnames=old[0])
                writer.writeheader()
                writer.writerows(old)
            self.assertIn("7 → 8 / 10 | +1", "\n".join(self.pareto.blend_grid_sensitivity(new, path)))
            for changed in (dict(seed="43"), dict(supported_draws="9"), dict(target_pq="7.6")):
                other = dict(new)
                key = ("FOCUS_union", "mmsnr")
                other[key] = dict(other[key], **changed)
                self.assertEqual(self.pareto.blend_grid_sensitivity(other, path), [])

    def test_three_controls_preserve_the_full_blend_denominator(self):
        partition = ROOT / "outputs/lanes/c2/v34_blend16_support_partition.csv"
        report = "\n".join(self.pareto.three_control_results(partition, "16"))
        self.assertIn("6462 / 10000 | 6334", report)
        self.assertIn("Tất cả lượt có giao blend | 8422 | 230 | 308 | 8034", report)
        self.assertIn("Chỉ nhờ nội điểm, thiếu IAD-S | 420 | 187 | 148 | 202", report)
        self.assertEqual(self.pareto.three_control_results(partition, "11"), [])

    def test_missing_crossings_count_as_failed_draws_in_the_development_summary(self):
        base = dict(scope="FOCUS_union", grid_points="16", group="any_blend", comparison="e3_minus_blend",
                    metric="mel_ssim", target_pq="7", n_sources="3", n_pairs="12", draws="10")
        def row(w, matched, wins):
            return dict(base, e3_w=w, group_draws=matched, blend_supported=matched, both_fidelities_positive=wins)
        with TemporaryDirectory() as folder:
            path = Path(folder) / "partition.csv"
            rows = [row("0.25", 6, 6), row("0.5", 9, 8), row("0.75", 0, 0)]
            with path.open("w", newline="") as stream:
                writer = csv.DictWriter(stream, fieldnames=rows[0])
                writer.writeheader()
                writer.writerows(rows)
            report = "\n".join(self.pareto.matched_blend_success(path))
            self.assertIn("6/10 (60.00%) | 4 | 6/10 (60.00%) | 6/6 (100.00%)", report)
            self.assertIn("9/10 (90.00%) | 1 | 8/10 (80.00%) | 8/9 (88.89%)", report)
            self.assertIn("0/10 (0.00%) | 10 | 0/10 (0.00%) | —", report)
            with path.open("a", newline="") as stream:
                csv.DictWriter(stream, fieldnames=rows[0]).writerow(row("1", 6, 7))
            with self.assertRaises(ValueError):
                self.pareto.matched_blend_success(path)

    def test_operating_points_use_joint_counts_and_preserve_incomplete_support(self):
        base = ROOT / "outputs/lanes/c3/devfit32_v34/sc203-c3-v34-operating-e3-focus-r1"
        with (base / "operating_points.csv").open(newline="") as stream:
            template = next(csv.DictReader(stream))
        with TemporaryDirectory() as tmp:
            folder = Path(tmp)
            path = folder / "operating_points.csv"
            outside = dict(template, arm="IAD_PLABELS_VSTEM_SONIC_w0250", status="OUTSIDE_MEAN_CURVE",
                           supported_draws="5200", missing_crossings="4800", both_beat_blend="4100",
                           both_beat_dft0="5800", joint_wins="1700", joint_win_rate="0.17",
                           blend_mel_ssim="", blend_mmsnr="")
            partial = dict(outside, arm="IAD_PLABELS_VSTEM_SONIC_w0500", status="INCOMPLETE_FOCUS",
                           n_sources="12", n_pairs="61", draws="0", joint_wins="")
            def write_rows(rows):
                with path.open("w", newline="") as stream:
                    writer = csv.DictWriter(stream, fieldnames=template)
                    writer.writeheader()
                    writer.writerows(rows)

            write_rows([outside, partial])
            report = "\n".join(self.pareto.operating_point_summary([base, folder], folder))
            self.assertIn("8422 | 1578 | 8034 | 10000 | 8034/10000 (80.34%)", report)
            self.assertIn("ngoài miền blend trung bình) | 5200 | 4800 | 4100 | 5800 | 1700/10000 (17.00%)", report)
            self.assertIn("| H-C1 prompt-vocal w=0.25 | Mel-SSIM | — [-0.00446, +0.04403] | +0.03796 [+0.03013, +0.04562]", report)
            self.assertIn("| 12 / 61 | — | — | — | — | — | Chưa đủ 28 nguồn/140 cặp |", report)
            self.assertIn("| H-C1 prompt-vocal w=0.5 | 0/8 | — | — |", report)
            self.assertTrue((folder / "P1_FOCUS_JOINT.png").is_file())
            write_rows([dict(outside, joint_wins="4101")])
            with self.assertRaisesRegex(ValueError, "common-draw counts"):
                self.pareto.operating_point_summary([folder], folder)

    def test_frozen_e3_comparison_uses_the_matching_panel_and_strength(self):
        base = ROOT / "outputs/lanes/c3/devfit32_v34"
        focus = self.pareto.optional_summary(base / "sc203-c3-v34-operating-e3-focus-r1/operating_points.csv")[0]
        path = base / "sc203-c3-v34-operating-e3-fit-vocal-r1/operating_points.csv"
        lines, groups = self.pareto.frozen_e3_panels(focus, path)
        self.assertEqual(groups["DEV_FIT32 · 32/224"], (9295, 0, 12, 693))
        self.assertEqual(groups["FOCUS/vocal · 28/140"], (8034, 0, 388, 1578))
        self.assertEqual(groups["Bản phối có giọng · 17/119"], (8814, 0, 468, 718))
        self.assertIn("+0.23319 [-0.03597, +0.52512]", "\n".join(lines))
        with TemporaryDirectory() as tmp:
            partial = Path(tmp) / "operating_points.csv"
            rows = [r for r in self.pareto.optional_summary(path) if r["arm"] != focus["arm"] or r["scope"] == "DEV_FIT32"]
            with partial.open("w", newline="") as stream:
                writer = csv.DictWriter(stream, fieldnames=rows[0])
                writer.writeheader()
                writer.writerows(rows)
            lines, groups = self.pareto.frozen_e3_panels(focus, partial)
            self.assertNotIn("Bản phối có giọng · 17/119", groups)
            self.assertIn("17 / 119 dự kiến", "\n".join(lines))

    def test_report_uses_the_joint_mix_and_stem_count_only_after_k4(self):
        release = ROOT / "outputs/lanes/c3/devfit32_v34/sc203-c3-v34-mix-vocal-joint17-k4-r1/mix_vocal_joint_k4.csv"
        report = "\n".join(self.pareto.mix_vocal_joint_k4(release))
        self.assertIn("| Bản phối đạt | 8812 | 2 |", report)
        self.assertIn("| Bản phối chưa đạt | 430 | 756 |", report)
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "mix_vocal_joint_k4.csv"
            path.write_text("k4_status\nREVIEW\n")
            self.assertEqual(self.pareto.mix_vocal_joint_k4(path), [])
            row, = self.pareto.optional_summary(release)
            with path.open("w", newline="") as stream:
                writer = csv.DictWriter(stream, fieldnames=row)
                writer.writeheader()
                writer.writerow(dict(row, both=row["mix_wins"]))
            with self.assertRaisesRegex(ValueError, "mixture and vocal counts"):
                self.pareto.mix_vocal_joint_k4(path)

    def test_guard_coverage_and_fad_use_the_exact_arm_and_source_draws(self):
        source = ROOT / "outputs/lanes/c3/devfit32_v34"
        e3 = "IAD_SONIC_w0250"
        hc1 = "IAD_PLABELS_VSTEM_SONIC_w0250"
        labels = {e3: "E3", hc1: "H-C1"}
        points = [{"arm": arm} for arm in labels]
        fad_release = "sc203-c3-v34-e3-reference-fad32-r1"
        fad = next(r for r in self.pareto.optional_summary(source / fad_release / "fad32.csv")
                   if (r["scope"], r["arm"], r["reference"]) == ("FOCUS_union", e3, "S"))
        guards = [r for r in self.pareto.optional_summary(source / "sc203-c3-v34-operating-e3-focus-r1/operating_guards.csv")
                  if r["arm"] == e3]

        with TemporaryDirectory() as tmp:
            folder = Path(tmp) / "operating"
            folder.mkdir()
            fad_dir = Path(tmp) / fad_release
            fad_dir.mkdir()
            write_csv(folder / "operating_guards.csv", guards + [dict(r, arm=hc1) for r in guards])
            write_csv(fad_dir / "fad32.csv", [fad])
            report = "\n".join(self.pareto.operating_guard_summary(folder, points, labels))
            self.assertIn("| E3 | 8/8 | 8/8 | — | — |", report)
            self.assertIn("| H-C1 | 7/8 | 7/7 | — | FAD-CLAP (0/28 nguồn) |", report)
            self.assertIn("xband | 8 / 9 | +0.004317 [+0.000445, +0.012647] | < +0.005076 | 9998/10000", report)
            for changed in (dict(fad, seed="17"), dict(fad, target_pairs="224"), dict(fad, reference="absolute")):
                write_csv(fad_dir / "fad32.csv", [changed])
                report = "\n".join(self.pareto.operating_guard_summary(folder, points, labels))
                self.assertIn("| E3 | 7/8 | 7/7 | — | FAD-CLAP (0/28 nguồn) |", report)

    def test_shuffle_quality_preserves_sign_and_requires_the_same_draws(self):
        key = dict(scope="FOCUS_union", arm="IAD_SHUFFLE_SONIC_w0250", reference="IAD_SONIC_w0250",
                   n_sources="28", n_pairs="140", seed="20261120", draws="10000")
        scalar = dict(key, metric="visqol", mean_delta="-0.17", lo="-0.21", hi="-0.14")
        fad = dict(key, status="COMPLETE", mean="0.07", lo="0.03", hi="0.12")
        with TemporaryDirectory() as folder:
            fad_file = Path(folder) / "fad32.csv"
            scalar_file = Path(folder) / "e3_paired.csv"
            with fad_file.open("w", newline="") as stream:
                writer = csv.DictWriter(stream, fieldnames=fad)
                writer.writeheader()
                writer.writerow(fad)
            quality = self.pareto.conditioning_quality
            report = "\n".join(quality([scalar], scalar_file, fad_file, donor_swap=True))
            self.assertIn("-0.17000 [-0.21000, -0.14000] | +0.07000 [+0.03000, +0.12000]", report)
            self.assertIn("shuffle trừ E3 đúng X", report)
            self.assertEqual(quality([scalar], scalar_file, fad_file), [])
            self.assertEqual(quality([dict(scalar, seed="98")], scalar_file, fad_file, donor_swap=True), [])

    def test_frozen_candidate_stems_keep_subset_and_full_panel_draws_separate(self):
        base = ROOT / "outputs/lanes/c3/devfit32_v34"
        ref = base / "sc203-c3-v34-hc1-vocal-blend-control17-r1/frozen_vocal_controls.csv"
        arm = "IAD_PLABELS_VSTEM_SONIC_w0500"
        selection = dict(selected_arm=arm, selected_w=.5, seed=20261120, draws=10000)
        panel = dict(scope="vocal_panel", arm=arm, seed=20261120, target_sources=17, target_pairs=119,
                     coverage="PARTIAL", source_ids="a b c", n_sources=3, n_pairs=21, draws=10000,
                     target_mix_pq=6.91, point_supported=True, supported_draws=9000, missing_draws=1000,
                     all_three_closer_draws=7700, k4_status="MATCH")
        effect = dict(candidate_recovery=.12, lo_candidate_recovery=.07, hi_candidate_recovery=.18,
                      distance_gain=.02, conditional_lo_distance=-.01, conditional_hi_distance=.05,
                      recovery_gain=.03, conditional_lo_recovery=-.02, conditional_hi_recovery=.06,
                      undefined_den_on_supported_draws=0)
        # These counts exercise the four disjoint cells. The source IDs and effects are synthetic.
        counts = dict(both=6000, mix_only=400, stem_only=1700, neither=1900, mix_wins=6400, stem_wins=7700,
                      mix_supported=9000, stem_supported=9000, both_supported=9000, mix_only_supported=0,
                      stem_only_supported=0, neither_supported=1000, draw_mismatches=0)
        with TemporaryDirectory() as tmp:
            folder = Path(tmp)
            pair_path = folder / "frozen_vocal_paired.csv"
            joint_path = folder / "frozen_mix_vocal_joint.csv"
            def write_pair(meta):
                rows = [dict(meta, model=m, **effect) for m in self.pareto.SEPARATORS]
                rows[-1].update(undefined_den_on_supported_draws=1, conditional_lo_recovery="", conditional_hi_recovery="")
                write_csv(pair_path, rows)
            def render():
                return "\n".join(self.pareto.frozen_paired_vocals(folder, selection, ref))
            write_pair(panel)
            write_csv(joint_path, [dict(panel, **counts)])
            out = folder / "P1"
            subprocess.run([sys.executable, str(ROOT / "scripts/v34/update_pareto.py"),
                            str(base / "sc203-c3-v34-allarms-full32-r1/arm_summary.csv"),
                            "--output", str(out), "--vocal-pair-dir", str(folder)], cwd=ROOT, check=True)
            report = (out / "P1_PARETO.md").read_text()
            self.assertIn("3/17 bài và 21/119 cặp", report)
            self.assertIn("6.91000. Có 9000/10000", report)
            self.assertIn("| Bản phối đạt | 6000 | 400 |", report)
            self.assertIn("| Bản phối đạt | 8812 | 2 |", report)
            self.assertIn("+12.00 [+7.00, +18.00] | +0.02000 [-0.01000, +0.05000] | +3.00 [—]", report)
            self.assertIn("1 lượt có mẫu số ≤ 0", report)
            write_csv(joint_path, [dict(panel, **counts, source_ids="a b d")])
            with self.assertRaisesRegex(ValueError, "common-source panel"):
                render()

            full = dict(panel, coverage="FULL", source_ids=" ".join(str(n) for n in range(17)), n_sources=17, n_pairs=119,
                        target_mix_pq=7.165867212439785, supported_draws=9950, missing_draws=50, all_three_closer_draws=9000)
            full_counts = dict(counts, both=8500, mix_only=380, stem_only=500, neither=620, mix_wins=8880,
                               stem_wins=9000, both_supported=9950, mix_supported=9950, stem_supported=9950, neither_supported=50)
            write_pair(full)
            write_csv(joint_path, [dict(full, **full_counts)])
            self.assertIn("| Bản phối đạt | 8500 | 380 |", render())
            write_csv(joint_path, [dict(full, **dict(full_counts, both=8499, stem_only=501, mix_wins=8879, neither=620))])
            with self.assertRaisesRegex(ValueError, "frozen blend reference"):
                render()
            insufficient = dict(panel, source_ids="a", n_sources=1, n_pairs=7, draws=0, k4_status="INSUFFICIENT_COMMON_SOURCES")
            write_csv(pair_path, [dict(insufficient, model=m) for m in self.pareto.SEPARATORS])
            write_csv(joint_path, [insufficient])
            self.assertIn("ít nhất hai bài", render())
            self.assertNotIn("| Bản phối đạt |", render())

    def test_frozen_blend_stems_use_the_vocal_panel_and_conditional_intervals(self):
        base = ROOT / "outputs/lanes/c3/devfit32_v34"
        path = base / "sc203-c3-v34-hc1-vocal-blend-control17-r1/frozen_vocal_controls.csv"
        mixture = base / "sc203-c3-v34-hc1-frozen0500-k4-r1/frozen_operating_k4.csv"
        freeze = ROOT / "outputs/lanes/c2/jobs/c2-v34-r2-selection-focus-r1/collected/round2-selection/result.json"
        selection = json.loads(freeze.read_text())
        def render(control_path, mix_path=mixture):
            return "\n".join(self.pareto.frozen_vocal_reference(control_path, mix_path, selection))
        report = render(path)
        self.assertIn("7.16587", report)
        self.assertIn("α=0.24284", report)
        self.assertIn("9950 lượt khớp PQ và 50 lượt thiếu giao", report)
        self.assertIn("| HTDemucs | 0.97143 [0.89420, 1.05999] | +7.84 [+1.96, +13.70] |", report)
        self.assertIn("+9.29 [+3.37, +15.86]", report)
        self.assertIn("+9.74 [+3.79, +16.58]", report)
        self.assertIn("8880/10000", report)
        self.assertIn("+0.19013 [-0.08535, +0.54400] dB", report)

        row = self.pareto.optional_summary(path)[0]
        with TemporaryDirectory() as tmp:
            controls = Path(tmp) / "controls.csv"
            mix = Path(tmp) / "mix.csv"
            write_csv(controls, [dict(row, undefined_den_on_supported_draws="1",
                                      conditional_lo_recovery="", conditional_hi_recovery="")])
            self.assertIn("+7.84 [—] (1 lượt mẫu số ≤ 0)", render(controls))
            write_csv(controls, [dict(row, scope="FOCUS_union"), dict(row, k4_status="REVIEW")])
            self.assertEqual(render(controls), "")
            mix_row = next(r for r in self.pareto.optional_summary(mixture) if r["scope"] == "vocal_panel")
            write_csv(mix, [dict(mix_row, target_pq="7.53381")])
            with self.assertRaisesRegex(ValueError, "different PQ targets"):
                render(path, mix)

    def test_vocal_ablation_counts_use_their_own_matches_and_the_joint_control(self):
        base = ROOT / "outputs/lanes/c3/devfit32_v34"
        operating = base / "sc203-c3-v34-hc1-frozen0500-k4-r1/frozen_operating_k4.csv"
        release = base / "sc203-c3-v34-hc1-ablation-stems17-k4-r1"
        freeze = ROOT / "outputs/lanes/c2/jobs/c2-v34-r2-selection-focus-r1/collected/round2-selection/result.json"
        selected = json.loads(freeze.read_text())
        with TemporaryDirectory() as folder:
            lines = self.pareto.ablation_stem_summary(release, selected, operating, output=Path(folder))
            self.assertTrue((Path(folder) / "P1_VOCAL_ABLATIONS.png").is_file())
        self.assertTrue(any("Cùng PQ | Bỏ stem" in s and "9751/10000 | 9738/10000" in s for s in lines))
        self.assertTrue(any("Cùng PQ | Bỏ nhãn" in s and "10000/10000 | 1972/10000" in s for s in lines))
        self.assertTrue(any("Mạnh hơn trong hai ablation" in s and "9751/10000 | 1968/10000" in s for s in lines))
        self.assertEqual(self.pareto.ablation_stem_summary(release, dict(selected, checkpoint_sha256="other"), operating), [])

        songs = ROOT / "outputs/lanes/c2/jobs/c2-v34-r2-vocal-mix-sources17-r1/collected/vocal-mix-sources"
        counts = self.pareto.vocal_mix_track_counts(songs, selected, operating)
        self.assertTrue(any("Cùng PQ | Bỏ stem | 14/17 | 16/17 | 14/17 | 82.4% [58.8%, 94.1%]" in s for s in counts))
        self.assertTrue(any("Cùng PQ | Cả hai đối chứng | 4/17 | 5/17 | 2/17" in s for s in counts))
        self.assertTrue(any("Cùng w | Bỏ stem | 4/17 | 14/17 | 3/17" in s for s in counts))

        path = base / "sc203-c3-v34-ablations-matched-types-r1/ablation_matched_types.csv"
        lines = self.pareto.matched_ablation_types(path, selected)
        self.assertTrue(any("frozen_ablation_types_k4.csv" in s for s in lines))
        dark = [s for s in lines if "dark (8/8)" in s and "Bỏ nhãn" in s]
        self.assertTrue(any("Mel-SSIM | 0.84998" in s for s in dark))
        self.assertTrue(any("Multi-Mel-SNR, dB | 0.49801" in s for s in dark))

    def test_round_two_xband_uses_distinct_panel_and_subset_pq(self):
        jobs = ROOT / "outputs/lanes/c2/jobs"
        panel = jobs / "c2-v34-r2-xband-panels-r1/collected/round2-xband-panel/full_vs_e3.csv"
        subset = jobs / "c2-v34-r2-xband-fit8-r1/collected/round2-xband"
        parts = "\n".join(self.pareto.xband_contributions(panel, prompt_vocal_weight=0.5))
        self.assertIn("28 / 140 | 8 / 9 | 12.84% | +0.00027 [-0.00712, +0.00205] | 27 / 131", parts)
        self.assertIn("+0.01070 [-0.04956, +0.08646] | 9990 / 10000", parts)
        local = "\n".join(self.pareto.xband_at_own_pq(subset, 0.5))
        self.assertIn("| E3 | 7.99359 | — [-0.07918, +0.11467]", local)
        self.assertIn("| 4024/10000 | 2652/10000 |", local)
        self.assertIn("| 7395/10000 | 837/10000 |", local)

    def test_ten_test_power_is_only_a_ceiling_for_the_matching_freeze(self):
        base = ROOT / "outputs/lanes/c3/devfit32_v34"
        release = base / "sc203-c3-v34-hc1-frozen0500-scalar-power-r1/frozen_scalar_power.csv"
        rows = self.pareto.optional_summary(release)
        selection = dict(selected_arm=rows[0]["arm"], checkpoint_sha256=rows[0]["checkpoint_sha256"])
        report = "\n".join(self.pareto.scalar_power_bound(release, selection))
        self.assertIn("| 256 | 9991 | 3404 | 34.04% [33.12%, 34.97%] |", report)
        self.assertIn("C1 giữ DEV_GATE đóng", report)
        self.assertIn("frozen_design_power_k4.csv", report)
        self.assertIn("| 256 | 0 | 3404 · 34.04% [33.12%, 34.97%] | 29 · 0.29% [0.20%, 0.42%] | 0 · 0.00% [0.00%, 0.0384%]", report)
        self.assertIn("| 128 | -0.025 | 153 · 1.53%", report)
        # A missing sensitivity cell cannot silently fall back to the neutral scenario.
        with TemporaryDirectory() as folder:
            partial = Path(folder) / "partial.csv"
            with partial.open("w", newline="") as stream:
                writer = csv.DictWriter(stream, fieldnames=rows[0])
                writer.writeheader()
                writer.writerows(row for row in rows if row["guard_scenario"] != "FIT_KL")
            partial_report = "\n".join(self.pareto.scalar_power_bound(partial, selection))
            self.assertIn("3404 | 34.04%", partial_report)
            self.assertNotIn("Độ nhạy theo PQ và raw KL", partial_report)
            self.assertNotIn("frozen_design_power_k4.csv", partial_report)
        self.assertEqual(self.pareto.scalar_power_bound(release, dict(selection, checkpoint_sha256="other")), [])
        full_rule = self.pareto.design_power_summary(release, selection["selected_arm"])
        self.assertEqual("\n".join(full_rule).count("Chưa có ước lượng"), 5)

    def test_allarms_quality_uses_paired_complete_populations(self):
        folder = ROOT / "outputs/lanes/c3/devfit32_v34/sc203-c3-v34-allarms-full32-r1"
        report = "\n".join(self.pareto.baseline_quality_summary(folder))
        self.assertIn("| DEV_FIT32 | POST | 32 / 224 | +0.02107", report)
        self.assertIn("| -0.15143 [-0.18335, -0.12049] | +0.16941", report)
        self.assertIn("| FOCUS/vocal | DFT0 w=1 | 28 / 140 | -0.09842", report)
        self.assertIn("| Bản phối có giọng | POST | 17 / 119 |", report)
        self.assertIn("baseline_quality_k4.csv", report)
        with TemporaryDirectory() as empty:
            self.assertEqual(self.pareto.baseline_quality_summary(Path(empty)), [])

    def test_trained_ablations_distinguish_fixed_strength_and_missing_mean_crossings(self):
        base = ROOT / "outputs/lanes/c3/devfit32_v34"
        freeze = ROOT / "outputs/lanes/c2/jobs/c2-v34-r2-selection-focus-r1/collected/round2-selection/result.json"
        selected = json.loads(freeze.read_text())
        no_prompt, no_vocal = "IAD_PNULL_VSTEM_SONIC", "IAD_PLABELS_VNULL_SONIC"
        panel = dict(scope="FOCUS_union", arm=selected["selected_arm"], seed=selected["seed"], target_sources=28,
                     target_pairs=140, n_sources=12, n_pairs=60, draws=selected["draws"])
        # A mean outside support can coexist with matched bootstrap draws on this subset.
        matched = dict(panel, reference=no_prompt + "_AT_MATCHED_PQ", target_pq=7.2, grid_points=5,
                       mean_delta="", status="OUTSIDE_SUPPORT", supported_draws=3500, undefined_draws=6500,
                       joint_supported_draws=3500, joint_wins=2100, conditional_lo=-.05, conditional_hi=.15)
        fixed = dict(panel, reference=no_vocal + "_w0500", metric="pq", mean_delta=.04, lo=-.02, hi=.10)
        rows = [dict(matched, metric="mel_ssim"), dict(matched, metric="mmsnr"), fixed,
                dict(fixed, arm="IAD_SONIC_w0500", mean_delta=99.)]
        with TemporaryDirectory() as tmp:
            folder = Path(tmp)
            path = folder / "e3_paired.csv"
            fields = {key: "" for row in rows for key in row}
            write_csv(path, [fields | row for row in rows])
            out = folder / "P1"
            subprocess.run([sys.executable, str(ROOT / "scripts/v34/update_pareto.py"),
                            str(base / "sc203-c3-v34-allarms-full32-r1/arm_summary.csv"),
                            "--output", str(out), "--ablation-dir", str(folder)], cwd=ROOT, check=True)
            report = (out / "P1_PARETO.md").read_text()
            self.assertIn("Bỏ stem, giữ nhãn | +0.04000 [-0.02000, +0.10000] (12 / 60) | — | — |", report)
            self.assertIn("12 / 60 | Bỏ nhãn, giữ stem | 7.20000 | — [-0.05000, +0.15000]", report)
            self.assertIn("| 3500 / 10000 | 6500 | 2100 / 10000 |", report)
            self.assertNotIn("+99.00000", report)
            self.assertFalse((out / "P1_ABLATIONS.png").exists())
            complete = [fields | row | dict(n_sources=28, n_pairs=140) for row in rows]
            write_csv(path, complete)
            _, figure_rows = self.pareto.frozen_ablations(path, selected)
            self.assertEqual(set(figure_rows), {(no_prompt + "_AT_MATCHED_PQ", m) for m in ("mel_ssim", "mmsnr")})
            self.pareto.plot_frozen_ablations(figure_rows, selected, folder / "focus.png")
            self.assertTrue((folder / "focus.png").is_file())
            rows[1]["joint_wins"] = 2101
            write_csv(path, [fields | row for row in rows])
            with self.assertRaisesRegex(ValueError, "different draws"):
                self.pareto.frozen_ablations(path, selected)

    def test_spectral_comparisons_and_pq_planning_use_the_frozen_system(self):
        base = ROOT / "outputs/lanes/c3/devfit32_v34"
        profile = base / "sc203-c3-v34-hc1-frozen0500-pq-profile-r1"
        operating = base / "sc203-c3-v34-hc1-frozen0500-k4-r1/frozen_operating_k4.csv"
        freeze = ROOT / "outputs/lanes/c2/jobs/c2-v34-r2-selection-focus-r1/collected/round2-selection/result.json"
        selected = json.loads(freeze.read_text())
        spectral = profile / "matched_lsd_visqol.csv"
        power = profile / "dft0_pq_power.csv"
        lines = self.pareto.frozen_spectral_comparisons(spectral, operating, selected)
        self.assertIn("| FOCUS/vocal | 28 / 140 | Blend | -2.54535 [-3.40535, -1.54606] | 9768 / 10000 | 232 | 9768 / 10000 |", lines)
        self.assertIn("| FOCUS/vocal | 28 / 140 | E3 | -0.02332 [-0.27530, +0.65172] | 9990 / 10000 | 10 | 5977 / 10000 |", lines)
        self.assertEqual(sum(" / 10000 |" in line for line in lines), 6)
        planning = "\n".join(self.pareto.frozen_pq_profile(power, selected))
        self.assertIn("231/256", planning)
        self.assertIn("+0.12736 [+0.00244, +0.25055]", planning)
        self.assertIn("21.79% ở n=231", planning)
        other = dict(selected, checkpoint_sha256="other")
        self.assertEqual(self.pareto.frozen_spectral_comparisons(spectral, operating, other), [])
        self.assertEqual(self.pareto.frozen_pq_profile(power, other), [])

    def test_component_errors_keep_the_single_type_mask_and_partial_denominator(self):
        arm = "IAD_PLABELS_VSTEM_SONIC_w0500"
        refs = [family + "_w0500" for family in self.pareto.ABLATION_LABELS]
        selection = dict(selected_arm=arm, selected_w=.5, seed=20261120, draws=10000)
        row = dict(scope="locked_single", label="xband", metric="attr.xband.cosine_abs_error_after", arm=arm,
                   reference=refs[0], seed="20261120", draws="10000", target_sources="8", target_pairs="9",
                   n_sources="4", n_pairs="5", delta_error="0.0003", lo="-0.0001", hi="0.0007")
        with TemporaryDirectory() as tmp:
            folder = Path(tmp)
            path = folder / "e3_type_errors.csv"
            write_csv(path, [row, dict(row, scope="type"), dict(row, metric="attr.xband.euclidean_abs_error_after"),
                             dict(row, reference="S"), dict(row, arm=refs[0])])
            def render():
                return "\n".join(self.pareto.ablation_error_table(folder / "e3_paired.csv", selection, refs, {}))
            self.assertIn("xband (sai số cosin) | 8 / 9 | +0.0003000 [-0.0001000, +0.0007000] (4 / 5) | —", render())
            write_csv(path, [row, row])
            with self.assertRaisesRegex(ValueError, "Duplicate"):
                render()

    def test_matched_visqol_uses_each_measured_panel_and_keeps_missing_crossings(self):
        base = ROOT / "outputs/lanes/c3/devfit32_v34"
        freeze = ROOT / "outputs/lanes/c2/jobs/c2-v34-r2-selection-focus-r1/collected/round2-selection/result.json"
        selection = json.loads(freeze.read_text())
        operating = base / "sc203-c3-v34-hc1-frozen0500-k4-r1/frozen_operating_k4.csv"
        split = ROOT / selection["c3_output"] / "round_two_source_arm_metric.csv"
        roster = {r["source_id"]: (int(r["n_eligible"]), float(r["value"])) for r in self.pareto.optional_summary(split)
                  if r["scope"] == "FOCUS_union" and r["arm"] == selection["selected_arm"] and r["metric"] == "pq"}
        original = base / "sc203-c3-v34-ablations-paired32-r2/matched_lsd_visqol.csv"
        template = next(r for r in self.pareto.optional_summary(original) if
                        (r["scope"], r["reference"], r["metric"]) == ("FOCUS_union", "BLEND", "lsd"))
        # Synthetic quality differences, with measured source IDs and PQ from the frozen release.
        full = dict(template, metric="visqol", unit="MOS-LQO", direction="higher", delta=".10", conditional_lo=".03",
                    conditional_hi=".27", supported_draws="9000", missing_draws="1000", favorable_draws="8100")
        def subset(ids):
            return dict(full, coverage="PARTIAL", n_sources=str(len(ids)), n_pairs=str(sum(roster[s][0] for s in ids)),
                        source_ids=" ".join(ids), target_pq=str(sum(roster[s][1] for s in ids) / len(ids)),
                        status="OUTSIDE_SUPPORT", delta="", conditional_lo="-.05", supported_draws="3500",
                        missing_draws="6500", favorable_draws="1700")
        ids = list(roster)
        with TemporaryDirectory() as tmp:
            folder = Path(tmp)
            first, second, complete = (folder / name for name in ("first.csv", "second.csv", "complete.csv"))
            r = subset(ids[:2])
            write_csv(first, [r, dict(full, reference="IAD_SONIC", grid_points="5", k4_status="REVIEW")])
            write_csv(second, [subset(ids[2:4])])
            write_csv(complete, [full])
            def render(*paths):
                return "\n".join(self.pareto.frozen_matched_visqol(paths, operating, selection))
            partial = render(first, second)
            self.assertEqual(partial.count("2/28"), 2)
            self.assertIn(f"{float(r['target_pq']):.5f} | — [-0.05000, +0.27000] | 3500 / 10000 | 6500 | 1700 / 10000", partial)
            self.assertNotIn("4/28", partial)
            report = render(original, first, complete, second)
            self.assertIn("28/28 | 140/140 | 7.53381 | +0.10000 [+0.03000, +0.27000] | 9000 / 10000 | 1000 | 8100 / 10000", report)
            self.assertNotIn("2/28", report)
            write_csv(second, [dict(full, delta=".1000003")])
            with self.assertRaisesRegex(ValueError, "Conflicting verified ViSQOL"):
                render(complete, second)
            write_csv(second, [dict(full, direction="lower")])
            self.assertEqual(render(second), "")
            one = dict(subset(ids[:1]), status="SUPPORTED", delta="-.08", conditional_lo="", conditional_hi="",
                       draws="0", supported_draws="0", missing_draws="0", favorable_draws="")
            write_csv(second, [one])
            self.assertIn("-0.08000 [—] | — | — | —", render(second))
            out = folder / "P1"
            cmd = [sys.executable, str(ROOT / "scripts/v34/update_pareto.py"),
                   str(base / "sc203-c3-v34-allarms-full32-r1/arm_summary.csv"), "--output", str(out), "--matched-quality"]
            decoder_label_ablation = dict(r, reference="IAD_PNULL_VSTEM_SONIC", parameter="w", grid_points="5")
            write_csv(first, [r, decoder_label_ablation])
            subprocess.run(cmd + [str(first)], cwd=ROOT, check=True)
            text = (out / "P1_PARETO.md").read_text()
            quality = text.split("### ViSQOL của bản phối ở cùng PQ với ứng viên đã khóa", 1)[1].split("\n### ", 1)[0]
            self.assertEqual(quality.count("3500 / 10000 | 6500 | 1700 / 10000"), 2)
            self.assertIn("| Bỏ nhãn, giữ stem | 2/28 |", quality)
            self.assertIn("| Blend | 28/28 | 140/140 | 7.53381 | +0.09088", quality)
            self.assertIn("| E3 | 28/28 | 140/140 | 7.53381 | -0.00178", quality)
            self.assertIn("| Bản phối có giọng | Blend | 17/17 |", quality)
            self.assertIn("| Bản phối đạt | 8880 | 0 |", text)
            write_csv(first, [dict(r, source_ids="unknown " + ids[1])])
            with self.assertRaisesRegex(ValueError, "frozen source roster"):
                render(first)
            write_csv(first, [dict(r, freeze_commit="other")])
            self.assertEqual(render(first), "")
            self.assertNotEqual(subprocess.run(cmd + [str(first)], cwd=ROOT, capture_output=True).returncode, 0)
            self.assertEqual((out / "P1_PARETO.md").read_text(), text)

    def test_separate_ablation_release_supplies_fixed_visqol_without_replacing_fidelities(self):
        base = ROOT / "outputs/lanes/c3/devfit32_v34"
        fast = base / "sc203-c3-v34-ablations-paired32-r2/e3_paired.csv"
        freeze = ROOT / "outputs/lanes/c2/jobs/c2-v34-r2-selection-focus-r1/collected/round2-selection/result.json"
        selection = json.loads(freeze.read_text())
        family = "IAD_PNULL_VSTEM_SONIC"
        row = next(r for r in self.pareto.optional_summary(fast) if
                   (r["scope"], r["arm"], r["reference"], r["metric"]) ==
                   ("FOCUS_union", selection["selected_arm"], family + "_w0500", "visqol"))
        # Format-only fixture for an early release on two of the eligible tracks.
        partial = dict(row, status="PARTIAL", coverage="PARTIAL", n_sources="2", n_pairs="8",
                       draws="10000", mean_delta=".12345", lo=".095", hi=".187")
        with TemporaryDirectory() as tmp:
            folder = Path(tmp)
            path = folder / "e3_paired.csv"
            write_csv(path, [partial, dict(partial, metric="mel_ssim", mean_delta="99"),
                             dict(partial, reference=family + "_AT_MATCHED_PQ", mean_delta="99")])
            standard, figure_rows = self.pareto.frozen_ablations(fast, selection)
            supplemented, after = self.pareto.frozen_ablations(fast, selection, quality_folder=folder)
            self.assertEqual(figure_rows, after)
            self.assertNotIn("ΔViSQOL |", "\n".join(standard))
            self.assertIn("+0.12345 [+0.09500, +0.18700] (2 / 8)", "\n".join(supplemented))
            out = folder / "P1"
            cmd = [sys.executable, str(ROOT / "scripts/v34/update_pareto.py"),
                   str(base / "sc203-c3-v34-allarms-full32-r1/arm_summary.csv"), "--output", str(out),
                   "--ablation-dir", str(fast.parent), "--ablation-scalars", str(path)]
            subprocess.run(cmd, cwd=ROOT, check=True)
            published = (out / "P1_PARETO.md").read_text()
            section = published.split("### Đóng góp của nhãn lỗi và nhánh giọng ở điểm đã khóa", 1)[1].split("#### ", 1)[0]
            self.assertIn("+0.12345 [+0.09500, +0.18700] (2 / 8)", section)
            self.assertNotIn("+99.00000", section)
            self.assertIn("Hiệu ViSQOL ghép ở cùng w của C3", section)
            complete = folder / "complete.csv"
            write_csv(complete, [dict(partial, status="FULL", coverage="FULL", n_sources="28", n_pairs="140",
                                      mean_delta=".15")])
            kept, _ = self.pareto.frozen_ablations(complete, selection, scalar_path=path)
            self.assertIn("+0.15000 [+0.09500, +0.18700]", "\n".join(kept))
            self.assertNotIn("+0.12345", "\n".join(kept))
            write_csv(path, [dict(partial, n_sources="1", n_pairs="7", lo="", hi="", draws="0")])
            single, _ = self.pareto.frozen_ablations(fast, selection, scalar_path=path)
            self.assertIn("+0.12345 [—] (1 / 7)", "\n".join(single))
            write_csv(path, [dict(partial, lo="nan")])
            with self.assertRaisesRegex(ValueError, "Invalid fixed-strength ViSQOL interval"):
                self.pareto.frozen_ablations(fast, selection, scalar_path=path)
            write_csv(path, [row])
            self.assertNotEqual(subprocess.run(cmd, cwd=ROOT, capture_output=True).returncode, 0)
            self.assertEqual((out / "P1_PARETO.md").read_text(), published)

    def test_ablation_fad_uses_the_paired_distribution_contrast(self):
        selection = dict(selected_arm="IAD_PLABELS_VSTEM_SONIC_w0500", selected_w=.5, seed=20261120,
                         draws=10000, n_sources=28, n_pairs=140)
        refs = [family + "_w0500" for family in self.pareto.ABLATION_LABELS]
        full = dict(scope="FOCUS_union", arm=selection["selected_arm"], reference=refs[1], design="paired_variants_equal_source",
                    seed="20261120", n_sources="28", n_pairs="140", target_sources="28", target_pairs="140",
                    draws="10000", status="COMPLETE", mean="-.014", lo="-.026", hi=".002")
        pending = dict(full, reference=refs[0], n_sources="14", n_pairs="68", draws="0",
                       status="INSUFFICIENT_COMPLETE_SOURCES", mean="", lo="", hi="")
        with TemporaryDirectory() as tmp:
            folder = Path(tmp)
            fad, paired = folder / "fad32.csv", folder / "e3_paired.csv"
            write_csv(fad, [full, pending, dict(full, reference="absolute", mean=".8"),
                            dict(full, reference="S", mean=".9"), dict(full, design="unpaired", mean=".7")])
            lines, _ = self.pareto.frozen_ablations(paired, selection)
            report = "\n".join(lines)
            self.assertIn("ΔFAD-CLAP", report)
            self.assertIn("— [—] (14 / 68)", report)
            self.assertIn("-0.01400 [-0.02600, +0.00200]", report)
            self.assertNotIn("+0.80000", report)
            self.assertNotIn("e3_paired.csv", report)
            quality = folder / "quality"
            quality.mkdir()
            write_csv(quality / "fad32.csv", [dict(full, mean="-.010"), pending])
            lines, _ = self.pareto.frozen_ablations(paired, selection, quality_folder=quality)
            self.assertIn("-0.01000 [-0.02600, +0.00200]", "\n".join(lines))
            self.assertNotIn("frozen_ablation_fad_k4.csv", "\n".join(lines))
            verified = dict(full, checkpoint_sha256="pinned", weight="0.5", metric="fad_clap",
                            comparison="same_w", k4_status="MATCH", mean="-.012")
            write_csv(quality / "frozen_ablation_fad_k4.csv", [verified, dict(verified, reference=refs[0], k4_status="REVIEW")])
            chosen = dict(selection, checkpoint_sha256="pinned")
            lines, _ = self.pareto.frozen_ablations(paired, chosen, quality_folder=quality)
            self.assertIn("-0.01200 [-0.02600, +0.00200]", "\n".join(lines))
            self.assertIn("frozen_ablation_fad_k4.csv", "\n".join(lines))
            lines, _ = self.pareto.frozen_ablations(paired, dict(chosen, checkpoint_sha256="other"), quality_folder=quality)
            self.assertNotIn("-0.01200", "\n".join(lines))
            write_csv(fad, [dict(full, n_pairs="139")])
            with self.assertRaisesRegex(ValueError, "marked COMPLETE"):
                self.pareto.frozen_ablations(paired, selection)

    def test_adjustment_verification_is_specific_to_the_reported_metric_and_contrasts(self):
        base = ROOT / "outputs/lanes/c3/devfit32_v34"
        folder = ROOT / "outputs/lanes/c2/jobs/c2-v34-r2-ablations-quality32-r1/collected/round2-quality"
        freeze = ROOT / "outputs/lanes/c2/jobs/c2-v34-r2-selection-focus-r1/collected/round2-selection/result.json"
        selection = json.loads(freeze.read_text())
        operating = base / "sc203-c3-v34-hc1-frozen0500-k4-r1/frozen_operating_k4.csv"
        spectral = base / "sc203-c3-v34-spectral-pq-adjust-focus-k4-r1/frozen_spectral_pq_adjust_k4.csv"
        visqol = base / "sc203-c3-v34-visqol-pq-adjust-focus-k4-r1/frozen_visqol_pq_adjust_k4.csv"

        def render(spectral_path, visqol_path):
            return "\n".join(self.pareto.matched_ablation_spectra(
                folder, selection, operating, verification=spectral_path, visqol_verification=visqol_path))

        lines = render(spectral, spectral)
        self.assertIn("Bốn hàng FOCUS do C3 tính lại độc lập ở C1-158", lines)
        self.assertNotIn("ở C1-160", lines)
        rows = self.pareto.optional_summary(visqol)
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "check.csv"
            write_csv(path, rows[:1])
            self.assertNotIn("ở C1-160", render(spectral, path))
            write_csv(path, [dict(rows[0], fixed_hi=""), *rows[1:]])
            self.assertNotIn("ở C1-160", render(spectral, path))
            write_csv(path, [dict(rows[0], match_minus_fixed_lo=rows[0]["matched_lo"]), *rows[1:]])
            with self.assertRaisesRegex(ValueError, "Different FOCUS effect or interval"):
                render(spectral, path)

    def test_published_round_two_panel_uses_the_verified_counts_for_each_model(self):
        base = ROOT / "outputs/lanes/c3/devfit32_v34/sc203-c3-v34-allarms-full32-r1"
        with TemporaryDirectory() as tmp:
            out = Path(tmp)
            subprocess.run([sys.executable, str(ROOT / "scripts/v34/update_pareto.py"), str(base / "arm_summary.csv"),
                            "--output", str(out)], cwd=ROOT, check=True)
            report = (out / "P1_PARETO.md").read_text()
            self.assertTrue((out / "P1_ABLATIONS.png").is_file())
            self.assertTrue((out / "P1_FOCUS_VOCAL_PARETO.png").is_file())
        self.assertIn("| FOCUS (28/140) | 0.5 | 7.53381 [7.26398, 7.77427]", report)
        bypass = report.split("### Chất lượng khi bật adapter trên cùng bộ giải mã", 1)[1].split("off_quality_sources.csv)", 1)[0]
        self.assertIn("| FOCUS (28/140) | -0.04714 [-0.10573, +0.01462] | +0.13161 [+0.09404, +0.16925] | +0.01490 [-0.01995, +0.04045] |", bypass)
        self.assertIn("26/28 · 92.9% [82.1, 100.0] | 19/28 · 67.9% [50.0, 85.7] | 7/28 · 25.0% [10.7, 42.9] | 0 |", bypass)
        self.assertIn("| FAD-CLAP | 28/28 · 140/140 | -0.03703 [-0.08114, +0.00178]", report)
        self.assertIn("w=0 trừ S đạt -0.05193 [-0.07717, -0.02179]", bypass)
        self.assertIn("| FOCUS (28/140) | 7.53381 | 0.52448 | 0.39662 | 9537 | 463 | 0 | 0 |", report)
        self.assertIn("| Xband đơn (8/9) | 7.99359 | 0.49824, 0.50045 | 0.28439, 0.58365 | 5946 | 177 | 3381 | 496 |", report)
        self.assertIn("| Bỏ stem | 9327/10000 | 7875 | [0.02712, 0.65634] | [0.19498, 0.94128] |", report)
        self.assertIn("| FOCUS/vocal | Bỏ stem, giữ nhãn | 28/28 | 140/140 | 7.53381 | +0.03635 [+0.02380, +0.06000] | 9537 / 10000", report)
        self.assertIn("| FOCUS/vocal | Bỏ nhãn, giữ stem | 28/28 | 140/140 | 7.53381 | +0.00349 [+0.00114, +0.00673] | 10000 / 10000", report)
        self.assertIn("| +0.02020 [+0.01338, +0.02828] |", report)
        self.assertIn("| FOCUS (28/140) | 7.53381 | +0.00349 [+0.00134, +0.00604] | 9537/10000 | 9498/10000 |", report)
        self.assertIn("| Xband đơn (8/9) | 7.99359 | +0.00088 [-0.03746, +0.01848] | 5946/10000 | 2736/10000 |", report)
        self.assertIn("| Bản phối có giọng (17/119) | 0.5 | 7.16587 [6.82973, 7.45405] | 0.71375 [0.69036, 0.73561] | 5.94887 [5.01605, 6.83171]", report)
        main_panel = report.split("## DEV_FIT32\n", 1)[1].split("## Bốn nguồn E2 ban đầu", 1)[0]
        self.assertEqual(main_panel.count("| H-C1 w="), 5)
        self.assertIn("| H-C1 w=0.5 | 32 | 7.566", main_panel)
        pilot = report.split("## Bốn nguồn E2 ban đầu", 1)[1].split("## ", 1)[0]
        self.assertNotIn("| H-C1 w=", pilot)
        self.assertIn("| Toàn FOCUS | Bỏ stem | 7.53381 | 0.39662 | +82.97 [+39.24, +199.37] | +34.62 [+3.82, +94.01] | +48.35 [+17.68, +125.28] | +13.73 [-38.64, +79.63]", report)
        self.assertIn("| Riêng xband | Bỏ stem | 7.99359 | 0.28439 | +592.48 [-529.37, +1008.90] | — | — | — |", report)
        self.assertIn("Bốn hàng FOCUS do C3 tính lại độc lập ở C1-158", report)
        self.assertIn("frozen_spectral_pq_adjust_k4.csv", report)
        visqol_changes = report.split("#### Ghép PQ làm thay đổi hiệu ViSQOL bao nhiêu?", 1)[1].split("####", 1)[0]
        self.assertIn("frozen_visqol_pq_adjust_k4.csv", visqol_changes)
        self.assertIn("số bài ở cột cuối là kết quả thăm dò của C2", visqol_changes)
        self.assertIn("| FOCUS/vocal (28/140) | Bỏ stem | Raw KL (10⁻⁶) | 0.39662 | +7.24 | +82.97 | +75.73 [+38.59, +191.82] | 9537/10000 |", report)
        self.assertIn("| FOCUS/vocal (28/140) | Bỏ stem | LSD (dB) | 0.39662 | -0.02505 | -0.58431 | -0.55926 [-1.20783, -0.32324] | 9537/10000 |", report)
        self.assertIn("| FOCUS/vocal (28/140) | Bỏ nhãn | LSD (dB) | 0.52448 | -0.01578 | +0.04986 | +0.06563 [+0.00830, +0.43911] | 10000/10000 |", report)
        self.assertIn("| FOCUS/vocal (28/140) | Bỏ stem | 0.39662 | +0.02020 | +0.03635 | +0.01615 [+0.00711, +0.03668] | 9537/10000 | 25/28 → 25/28 |", report)
        self.assertIn("| FOCUS/vocal (28/140) | Bỏ nhãn | 0.52448 | +0.00319 | +0.00349 | +0.00031 [-0.00234, +0.00384] | 10000/10000 | 19/28 → 22/28 |", report)
        self.assertIn("| +0.02020 [+0.01338, +0.02828] | +0.00592 [-0.00025, +0.01178] |", report)
        self.assertIn("| +0.00319 [+0.00064, +0.00570] | -0.00195 [-0.00551, +0.00058] |", report)
        self.assertIn("frozen_ablation_fad_k4.csv", report)
        self.assertIn("| FOCUS | Trung bình năm tầng | 28/140 | +0.265 [+0.186, +0.332] | +0.787 [+0.742, +0.831]", report)
        self.assertIn("0.393 [0.371, 0.415] điểm phần trăm", report)
        self.assertIn("frozen_vocal_mix_source_counts_k4.csv", report)
        self.assertIn("| Bỏ stem | Multi-Mel-SNR (dB) | 7.13271 | 0.40423 | -0.03102 | +0.06424 | +0.09526 [+0.05194, +0.17029]", report)
        self.assertIn("| FOCUS/vocal (28/140) | Bỏ stem | 7.53381 | 0.39662 | +82.97 [+39.24, +199.37] | 5/28 | 9537/10000 |", report)
        self.assertIn("thêm stem khi giữ nhãn", report.splitlines()[0])
        self.assertIn("| Bản phối đạt | 8880 | 0 |", report)
        self.assertIn("| Bản phối chưa đạt | 1070 | 50 |", report)
        self.assertIn("| Bản phối đạt | 8812 | 2 |", report)
        self.assertIn("+19.51 [+13.94, +27.11]", report)
        self.assertIn("+11.67 [+8.79, +16.25]", report)
        self.assertIn("| 9537 / 10000 | 463 | 9515 / 10000 |", report)
        self.assertIn("Kiểm độc lập C1-149", report)
        self.assertIn("Kiểm độc lập C1-150", report)
        self.assertIn("Kiểm độc lập C1-151", report)
        self.assertIn("| 256 | 9991 | 3404 | 2291 | 0 | 22.91% [22.10%, 23.74%] |", report)
        self.assertIn("0.48858 | +3.41 [+1.01, +5.75] | +2.78 [+1.36, +4.18] | +2.50 [-0.79, +3.93]", report)
        self.assertIn("9993/10000 | 7 | 9621/10000", report)
        self.assertIn("| FOCUS/vocal (28/140) | Bỏ nhãn, giữ stem | 16 / 28 | 19 / 28 | 8 / 28 | 1 / 28 |", report)
        self.assertIn("| FOCUS/vocal (28/140) | Bỏ stem, giữ nhãn | 12 / 28 | 20 / 28 | 22 / 28 | 28 / 28 |", report)
        self.assertIn("| Bỏ stem, giữ nhãn | mmsnr | 7.53381 | +0.00601 [-0.01064, +0.02381]", report)
        self.assertIn("| Bỏ stem, giữ nhãn | 7.99359 | -0.01273 [-0.06874, +0.09582]", report)
        self.assertIn("| Bỏ stem, giữ nhãn | mel_ssim | Có giọng (17/119) | +0.01664 [+0.00893, +0.03339] | +0.02740", report)
        self.assertIn("P1_ABLATION_SOURCES.png", report)

    def test_paper_blend_figure_requires_three_verified_panels(self):
        base = ROOT / "outputs/lanes/c3/devfit32_v34"
        path = base / "sc203-c3-v34-hc1-frozen0500-k4-r1/frozen_operating_k4.csv"
        freeze = ROOT / "outputs/lanes/c2/jobs/c2-v34-r2-selection-focus-r1/collected/round2-selection/result.json"
        selected = json.loads(freeze.read_text())
        rows = self.pareto.optional_summary(path)
        points = self.pareto.frozen_panel_points(path, selected)
        scores = {m: {"metric": m} for m in self.pareto.METRICS}
        candidate = selected["selected_arm"]
        release = base / "sc203-c3-v34-hc1-operating-quality32-k4-r1/arm_summary.csv"
        with self.assertRaisesRegex(ValueError, "different PQ"):
            self.pareto.add_prompt_vocal_curve(scores, release, dict(points["DEV_FIT32"], target_pq=1))
        self.assertNotIn(candidate + "_mean", scores["pq"])
        self.assertTrue(self.pareto.add_prompt_vocal_curve(scores, release, points["DEV_FIT32"]))
        self.assertTrue(all(self.pareto.complete(scores, arm, 32) for arm in self.pareto.PROMPT_VOCAL))
        self.assertEqual(scores["visqol"][candidate + "_pairs"], "224")
        self.assertNotIn("S_mean", scores["pq"])

        with TemporaryDirectory() as tmp:
            figure = Path(tmp) / "frozen.pdf"
            partial = Path(tmp) / "operating.csv"
            write_csv(partial, [dict(r, k4_status="REVIEW") if r["scope"] == "vocal_panel" else r for r in rows])
            with self.assertRaisesRegex(ValueError, "vocal_panel"):
                self.pareto.plot_paper_frozen_blend(partial, selected, figure)
            self.assertFalse(figure.exists())
            inconsistent = [dict(r, missing_crossings="0") if r["scope"] == "FOCUS_union" else r for r in rows]
            write_csv(partial, inconsistent)
            with self.assertRaisesRegex(ValueError, "draw counts"):
                self.pareto.plot_paper_frozen_blend(partial, selected, figure)
            self.pareto.plot_paper_frozen_blend(path, selected, figure)
            self.assertTrue(figure.read_bytes().startswith(b"%PDF"))

    def test_candidate_e0_preserves_e3_and_checks_the_frozen_point_before_writing(self):
        base = ROOT / "outputs/lanes/c3/devfit32_v34"
        scalar = base / "sc203-c3-v34-hc1-frozen0500-scalar-power-r1/frozen_scalar_power.csv"
        selected = json.loads((ROOT / "outputs/lanes/c2/jobs/c2-v34-r2-selection-focus-r1/collected/round2-selection/result.json").read_text())
        arm = selected["selected_arm"]
        observed = next(row for row in self.pareto.optional_summary(scalar)
                        if (row["total"], row["fidelity_scenario"], row["guard_scenario"]) == ("256", "ASSUMED_LARGE", "ZERO")
                        and float(row["assumed_pq_vs_dft"]) == 0)
        # This test supplies a synthetic full-rule count. Experimental outputs are never modified.
        simulated = dict(observed, status="EMPIRICAL_FULL_RULE_SCENARIO", excluded_tests="",
                         assumed_visqol_minus_s=0, assumed_fad_minus_s=0, joint_power=.17, mc_lo=.16, mc_hi=.18)
        with TemporaryDirectory() as tmp:
            path, out = Path(tmp) / "joint_power.csv", Path(tmp) / "report"
            profile = Path(tmp) / "operating"
            profile.mkdir()
            original = base / "sc203-c3-v34-hc1-operating-focus-r1"
            (profile / "operating_points.csv").write_bytes((original / "operating_points.csv").read_bytes())
            guards = self.pareto.optional_summary(original / "operating_guards.csv")
            k4 = []
            for row in guards:
                if row["arm"] == arm and row["metric"] in ("visqol", "fad_clap"):
                    row.update(delta=0, lo=-.01, hi=.01, n_sources=28, n_pairs=140,
                               status="COMPLETE", point_pass=True, supported_draws=10000)
                    k4.append(dict(row, weight=selected["selected_w"], checkpoint_sha256=selected["checkpoint_sha256"],
                                   k4_status="MATCH"))
            write_csv(profile / "operating_guards.csv", guards)
            write_csv(profile / "frozen_quality_k4.csv", k4)
            command = [sys.executable, str(ROOT / "scripts/v34/update_pareto.py"),
                       str(base / "sc203-c3-v34-allarms-full32-r1/arm_summary.csv"), "--output", str(out),
                       "--operating-dir", str(profile), "--candidate-e0", str(path), arm]
            write_csv(path, [dict(simulated, checkpoint_sha256="different")])
            failed = subprocess.run(command, cwd=ROOT, capture_output=True, text=True)
            self.assertNotEqual(failed.returncode, 0)
            self.assertIn("frozen checkpoint", failed.stderr)
            self.assertFalse(out.exists())
            with self.assertRaisesRegex(ValueError, "full-rule joint_power"):
                self.pareto.design_power_summary(scalar, arm, selection=selected)
            write_csv(path, [dict(simulated, joint_power=.35, mc_lo=.34, mc_hi=.36)])
            with self.assertRaisesRegex(ValueError, "ten-test and full-rule"):
                self.pareto.design_power_summary(path, arm, selection=selected)
            write_csv(path, [simulated])
            subprocess.run(command, cwd=ROOT, check=True)
            report = (out / "P1_PARETO.md").read_text()
            self.assertIn("| 256 | 28 | 10000 | 0 | 48.05%", report)
            self.assertIn("| 256 | 9991 | 3404 | 1700 | 0 | 17.00% [16.00%, 18.00%]", report)
            self.assertIn("Power toàn luật của prompt-vocal ở điểm đã khóa", report)
            self.assertIn("| H-C1 prompt-vocal w=0.5 | 8/8 | 6/8 |", report)
            self.assertIn("| FAD-CLAP | 28/28 · 140/140 | +0.00000 [-0.01000, +0.01000] | < +0.02 | Khớp |", report)

    def test_frozen_quality_distinguishes_partial_reviewed_and_matched_metrics(self):
        selection = dict(selected_arm="IAD_PLABELS_VSTEM_SONIC_w0500", selected_w=.5,
                         checkpoint_sha256="fixture", n_sources=28, n_pairs=140, seed=20261120, draws=10000)
        vi = dict(scope="FOCUS_union", reference="S", arm=selection["selected_arm"], checkpoint_sha256="fixture",
                  weight=.5, seed=20261120, planned_draws=10000, target_sources=28, target_pairs=140,
                  n_sources=28, n_pairs=140, status="COMPLETE", metric="visqol", direction="lower",
                  point_margin=-.02, delta=.01, lo=-.03, hi=.04, k4_status="MATCH", supported_draws=10000)
        fad = dict(vi, metric="fad_clap", direction="upper", point_margin=.02, status="MISSING",
                   n_sources=8, n_pairs=40, k4_status="PENDING_QUALITY", supported_draws=0)
        with TemporaryDirectory() as tmp:
            folder = Path(tmp)
            path = folder / "frozen_quality_k4.csv"
            write_csv(path, [vi, fad])
            report = "\n".join(self.pareto.frozen_quality_summary(folder, selection))
            self.assertIn("| ViSQOL | 28/28 · 140/140 | +0.01000 [-0.03000, +0.04000] | > -0.02 | Khớp |", report)
            self.assertIn("| FAD-CLAP | 8/28 · 40/140 | — | < +0.02 | Chưa đủ điểm |", report)
            self.assertEqual(self.pareto.frozen_quality_summary(folder, dict(selection, checkpoint_sha256="other")), [])
            write_csv(path, [dict(vi, k4_status="REVIEW")])
            self.assertIn("— | > -0.02 | Cần đối chiếu", "\n".join(self.pareto.frozen_quality_summary(folder, selection)))
            write_csv(path, [dict(vi, n_sources=27)])
            with self.assertRaisesRegex(ValueError, "Incomplete matched quality"):
                self.pareto.frozen_quality_summary(folder, selection)

    def test_e0_uses_the_exact_declared_arm_and_prespecified_design(self):
        path = ROOT / "outputs/lanes/c3/devfit32_v34/sc203-c3-v34-joint-power16-r1/joint_power.csv"
        report = "\n".join(self.pareto.design_power_summary(path, "IAD_SONIC_w0250"))
        self.assertIn("128 | 28 | 10000 | 0 | 12.81% [12.17%, 13.48%]", report)
        self.assertIn("256 | 28 | 10000 | 0 | 48.05% [47.07%, 49.03%]", report)
        self.assertIn("Cả năm cỡ mẫu đều dưới mục tiêu", report)
        candidate = "\n".join(self.pareto.design_power_summary(path, "IAD_PLABELS_VSTEM_SONIC_w0250"))
        self.assertEqual(candidate.count("Chưa có ước lượng"), 5)
        self.assertNotIn("48.05%", candidate)
        with path.open(newline="") as stream:
            template = next(csv.DictReader(stream))
        template.update(arm="H-C1_w0250", joint_power="0.84", mc_lo="0.83", mc_hi="0.85")
        with TemporaryDirectory() as folder:
            synthetic = Path(folder) / "joint_power.csv"
            rows = [dict(template, total=n) for n in (64, 90, 128, 192, 256)]
            def report_rows(data):
                with synthetic.open("w", newline="") as stream:
                    writer = csv.DictWriter(stream, fieldnames=template)
                    writer.writeheader()
                    writer.writerows(data)
                return "\n".join(self.pareto.design_power_summary(synthetic, "H-C1_w0250"))
            self.assertIn("đạt mục tiêu 80% theo mô hình FIT là 64 nguồn", report_rows(rows))
            partial = [dict(rows[0], n_fit="5"), dict(rows[1], guard_scenario="FIT_ALL"), *rows[2:]]
            self.assertEqual(report_rows(partial).count("Chưa có ước lượng"), 2)
            outside = dict(rows[0], status="ASSUMED_PQ_OUTSIDE_FOCUS_BLEND_SUPPORT", fidelity_scenario="ASSUMED")
            self.assertIn("PQ giả định ngoài miền blend", report_rows([outside, *rows[1:]]))
