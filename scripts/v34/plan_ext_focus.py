"""Reproduce the C1-163 assignment of POOL_TRAIN recipes to external mixtures."""

import argparse
import csv
import hashlib
import io
import json
import random
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory


ROOT = Path(__file__).resolve().parents[2]
CATALOG = ("b166f4fa825e2927cddd031bde4f81ba15a78e85",
           "outputs/lanes/c3/ext_v34/sc203-c3-v34-ext-medley40-inputs-r1/ext_sources.csv")
TRAIN = ("6a6e3847683fc79997ffba6d55fc38b2d407f97d",
         "outputs/lanes/c3/splits_v33/POOL_TRAIN_20000.jsonl")
GROUPS = {"dark": "EQ", "xband": "EQ", "comp": "Dynamics", "volume": "Amplitude"}
DESTINATION = ROOT / "docs/v34/EXT_FOCUS_RECIPES.csv"


def pinned_text(pin, path):
    return subprocess.check_output(["git", "show", f"{pin}:{path}"], cwd=ROOT, encoding="utf-8")


def draw_key(effect, purpose, identifier):
    label = f"C1-163|20261120|{effect}|{purpose}|{identifier}"
    return hashlib.sha256(label.encode("utf-8")).digest()


def assign_recipes(source_ids, training):
    sources = sorted(source_ids)
    if not sources or not all(sources) or len(sources) != len(set(sources)):
        raise ValueError("Expected distinct external track IDs")
    pools = {effect: [] for effect in GROUPS}
    for row in training:
        types = row["types"]
        if (row["split"] == "POOL_TRAIN" and len(types) == 1 and types[0] in pools
                and row["hidden_clipping"] == [False, 0]):
            pools[types[0]].append(row)

    assigned = []
    for slot, (effect, group) in enumerate(GROUPS.items(), 1):
        donors = sorted(pools[effect], key=lambda r: (draw_key(effect, "recipe", r["row_id"]), r["row_id"]))
        if len(donors) < len(sources) or len({r["row_id"] for r in donors}) != len(donors):
            raise ValueError(f"Insufficient or duplicate training recipes for {effect}")
        targets = sorted(sources, key=lambda sid: (draw_key(effect, "track", sid), sid))
        for sid, donor in zip(targets, donors):
            tracking = donor["degradation_tracking"]
            active_groups = [name for name, parameters in tracking.items() if parameters]
            if (donor["groups"] != [group] or active_groups != [group] or tracking[group][0] != effect
                    or not donor["prompt"].strip()):
                raise ValueError(f"Inconsistent single-effect recipe {donor['row_id']}")
            headroom = ""
            if effect != "volume":
                headroom = random.Random(draw_key(effect, "headroom", sid)).randint(80, 100)
            assigned.append(dict(
                row_id=f"{sid}_deg{slot}", source_id=sid, split="EXT", effect=effect,
                train_recipe_row_id=donor["row_id"], train_recipe_source_id=donor["source_id"],
                degradation_tracking=json.dumps(tracking, sort_keys=True, separators=(",", ":")),
                prompt=donor["prompt"], peak_percent_if_over_one=headroom,
            ))
    return sorted(assigned, key=lambda row: row["row_id"])


def registered_rows():
    catalog = list(csv.DictReader(io.StringIO(pinned_text(*CATALOG))))
    if len(catalog) != 40 or any(r["split"] != "EXT" or r["catalog_source"] != "MedleyDB"
                                 or r["usage"] != "evaluation_only_after_system_freeze" for r in catalog):
        raise ValueError("Expected the registered 40-track external catalog")
    training = (json.loads(line) for line in pinned_text(*TRAIN).splitlines())
    return assign_recipes([r["source_id"] for r in catalog], training)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=DESTINATION)
    output = parser.parse_args().output
    rows = registered_rows()
    with TemporaryDirectory(dir=output.parent) as folder:
        temporary = Path(folder) / output.name
        with temporary.open("w", encoding="utf-8", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=rows[0], lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)
        temporary.replace(output)


if __name__ == "__main__":
    main()
