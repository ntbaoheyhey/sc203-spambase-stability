"""Package v33 synthetic controls from committed lane sources."""
import argparse
import json
from pathlib import Path
from package_c4 import package


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--account", required=True)
    parser.add_argument("--attempt", type=int, default=1)
    args = parser.parse_args()
    paths = [Path("src/lanes/c4/baselines")/name for name in
             ("v33_transforms.py", "v33_contract.py", "v33_precision.py", "dft0_command.py",
              "m1_v33_pin.json", "vendor/sc203/m1.py", "vendor/sonicmaster/SM5/infer_single.py")]
    paths += [Path("tests/lanes/c4/test_v33_baselines.py"), Path("scripts/lanes/c4/v33_controls_worker.py"),
              Path("scripts/lanes/c4/guards.py")]
    folder = package(f"c4-v33-controls-r{args.attempt}", args.account,
                     {str(p): p.read_text() for p in paths}, {},
                     [*paths, Path("docs/lanes/c4/BASELINE_PLAN_v33.md"),
                      Path("scripts/lanes/c4/prepare_v33_controls.py"), Path("scripts/lanes/c4/package_c4.py")],
                     phase="guard-test", result_root="c4-v33-controls", entrypoint="v33_controls_worker")
    path = folder/"manifest.json"; manifest = json.loads(path.read_text())
    manifest["collect_paths"] = ["c4-v33-controls/result.json", "c4-v33-controls/tests.log"]
    path.write_text(json.dumps(manifest, indent=2)+"\n")
