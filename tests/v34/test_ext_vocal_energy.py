import csv
import importlib.util
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest


@unittest.skipUnless(importlib.util.find_spec("matplotlib"), "The EXT figure uses matplotlib")
class VocalEnergyFigure(unittest.TestCase):
    def test_silence_missing_measurement_and_cutoff_equality_are_distinct(self):
        from scripts.v34.plot_ext_vocal_energy import plot_energy, read_energy

        rows = [("a", "One", "0", "False"), ("b", "One", "1e-12", "False"),
                ("c", "Two", "1e-10", "True"), ("d", "Three", "", "")]
        summary = dict(split="EXT", threshold=1e-10, n_requested=4, n_measured=3,
                       n_active=1, n_silent=2, n_active_artists=1)
        with TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder / "result.json").write_text(json.dumps(summary))
            with (folder / "energy.csv").open("w", newline="") as stream:
                writer = csv.writer(stream)
                writer.writerow(("source_id", "credited_artist", "mean_v_squared", "active"))
                writer.writerows(rows)
            _, measured = read_energy(folder)
            self.assertEqual(measured, [0.0, 1e-12, 1e-10])
            figure = folder / "energy.png"
            plot_energy(folder, figure)
            self.assertTrue(figure.is_file())
