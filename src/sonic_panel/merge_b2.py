"""Export a cumulative carry, preserving every completed attempt's provenance."""

import argparse
import json
from pathlib import Path

from sonic_panel.b2 import append_registry, read_carry, record_key, validate_record
from sonic_refine.common import digest, now, read_json, sha, write_json


def main(out):
    spec_path = Path("run-input/spec.json")
    spec, spec_sha = read_json(spec_path), sha(spec_path)
    previous_path = out / "previous-carry.json"
    records = read_carry(previous_path, spec_sha)
    rows = {row["id"]: row for row in spec["rows"]}
    points = {point["run_id"]: point for point in spec["runs"]}
    for worker in range(2):
        folder = out / f"worker-{worker}"
        folder.mkdir(parents=True, exist_ok=True)
        registry = folder / "registry.jsonl"
        registered = {}
        if registry.exists():
            for line in registry.read_text().splitlines():
                record = json.loads(line)
                if record_key(record) in registered:
                    raise ValueError("Duplicate registry key")
                registered[record_key(record)] = digest(record)
        for path in sorted(folder.glob("clips/*/*/receipt.json")):
            record = read_json(path)
            validate_record(record, rows[record["id"]], points[record["run_id"]], spec_sha)
            for name, expected in record["artifacts"].items():
                if sha(out / name) != expected:
                    raise ValueError("Incomplete or changed output artifact")
            key = record_key(record)
            if key in records and records[key] != record:
                raise ValueError("Carry would overwrite a previous completed clip")
            records[key] = record
            append_registry(registry, record, registered)
    for record in records.values():
        validate_record(record, rows[record["id"]], points[record["run_id"]], spec_sha)
    write_json(out / "b2-carry.json", {"utc": now(), "spec_sha256": spec_sha,
               "attempt_id": out.name, "parent_carry_sha256": sha(previous_path) if previous_path.exists() else None,
               "completed": len(records), "expected": len(rows) * len(points),
               "records": [records[key] for key in sorted(records)]})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    main(parser.parse_args().out)
