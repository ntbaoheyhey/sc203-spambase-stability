import csv
import json
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess
import sys
import unittest

from scripts.v34 import plan_ext_focus as plan


class ExternalRecipes(unittest.TestCase):
    def test_registered_table_replays_training_parameters_and_prompts_for_all_40_mixtures(self):
        with TemporaryDirectory() as tmp:
            copy = Path(tmp) / "recipes.csv"
            subprocess.run([sys.executable, str(Path(plan.__file__)), "--output", str(copy)], check=True)
            self.assertEqual(copy.read_bytes(), plan.DESTINATION.read_bytes())
        with plan.DESTINATION.open(newline="") as stream:
            rows = list(csv.DictReader(stream))
        donors = {r["row_id"]: r for r in map(json.loads, plan.pinned_text(*plan.TRAIN).splitlines())}
        self.assertEqual(len({r["row_id"] for r in rows}), 160)
        self.assertEqual(Counter(r["effect"] for r in rows), dict.fromkeys(plan.GROUPS, 40))
        self.assertEqual(set(Counter(r["source_id"] for r in rows).values()), {4})
        self.assertEqual(len({r["train_recipe_row_id"] for r in rows}), 160)
        for row in rows:
            donor = donors[row["train_recipe_row_id"]]
            self.assertEqual((donor["split"], donor["types"], donor["hidden_clipping"]),
                             ("POOL_TRAIN", [row["effect"]], [False, 0]))
            self.assertEqual(json.loads(row["degradation_tracking"]), donor["degradation_tracking"])
            self.assertEqual(row["prompt"], donor["prompt"])
            if row["effect"] == "volume":
                self.assertEqual(row["peak_percent_if_over_one"], "")
            else:
                self.assertIn(int(row["peak_percent_if_over_one"]), range(80, 101))

    def test_row_order_and_excluded_recipes_cannot_change_an_assignment(self):
        training = []
        for effect, group in plan.GROUPS.items():
            for index in range(3):
                training.append(dict(split="POOL_TRAIN", types=[effect], groups=[group], hidden_clipping=[False, 0],
                                     row_id=f"{effect}-{index}", source_id=str(index),
                                     degradation_tracking={group: [effect, [index]]}, prompt=f"{effect}-{index}"))
        catalog = ["ext-b", "ext-a"]
        expected = plan.assign_recipes(catalog, training)
        for change in (dict(split="DEV_GATE"), dict(types=["comp", "dark"]), dict(hidden_clipping=[True, 3])):
            extra = dict(training[0], **change)
            self.assertEqual(plan.assign_recipes(reversed(catalog), [extra, *reversed(training)]), expected)
        with self.assertRaisesRegex(ValueError, "Insufficient"):
            plan.assign_recipes(catalog, [r for r in training if r["types"] != ["dark"]])
