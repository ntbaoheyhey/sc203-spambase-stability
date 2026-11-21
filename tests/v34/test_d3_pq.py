import csv
import importlib.util
import shutil
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest


ROOT = Path(__file__).resolve().parents[2]
RELEASE = ROOT / "outputs/lanes/c3/devfit32_v34/sc203-c3-v34-d3-mix15-r1"


@unittest.skipUnless(importlib.util.find_spec("matplotlib"), "D3 figure uses Matplotlib")
class D3SourcePairs(unittest.TestCase):
    def test_source_alignment_and_omission_sensitivity(self):
        from scripts.v34.plot_d3_pq import load_panel, source_sensitivity

        with (RELEASE / "d3_mix_sources.csv").open(newline="") as stream:
            rows = [row for row in csv.DictReader(stream) if row["metric"] == "pq"]
        # Two independent exports may order the same tracks differently.
        rows = [row for row in rows if row["arm"] == "SEP_SM"] + [
            row for row in reversed(rows) if row["arm"] == "SEP_SM_V"]
        with TemporaryDirectory() as tmp:
            folder = Path(tmp)
            shutil.copyfile(RELEASE / "d3_mix_paired.csv", folder / "d3_mix_paired.csv")
            with (folder / "d3_mix_sources.csv").open("w", newline="") as stream:
                writer = csv.DictWriter(stream, fieldnames=rows[0])
                writer.writeheader()
                writer.writerows(rows)
            sources, intervals = load_panel(folder)
            both, vocal = sources["SEP_SM"], sources["SEP_SM_V"]
            self.assertEqual(sum(vocal[k] > both[k] for k in both), 8)
            self.assertAlmostEqual(intervals["SEP_SM"][0], -.05906571434)
            self.assertAlmostEqual(intervals["SEP_SM_V"][0], -.02857784998)
            self.assertEqual(sum(x >= -.05 for x in source_sensitivity(both.values())), 3)
            self.assertEqual(sum(x >= -.05 for x in source_sensitivity(vocal.values())), 15)
            with (folder / "d3_mix_sources.csv").open("a", newline="") as stream:
                csv.DictWriter(stream, fieldnames=rows[0]).writerow(rows[0])
            with self.assertRaisesRegex(ValueError, "source mean"):
                load_panel(folder)
