"""Read-only inventory of explicitly allowed SC203 Kaggle identities."""
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "v24"))
from kaggle_access import ALLOWED, authenticate, quota

account = sys.argv[1]
assert account in ALLOWED
api = authenticate(account)
# Broad inference/batch keywords also match other projects on group identities.
# Keep only explicit SC203/SonicMaster names or already identified SpeedUp aliases.
pattern = re.compile(r"sc203|sonicmaster|sonicboost|sonic[- ]boost", re.I)
speedup_aliases = {
    "lquangnhtt/boost-speed-evaluation", "lquangnhtt/audio-triplet-chunk",
    "tietietie/triplet-chunk", "tietietie/evaluation-boost", "tietietie/boost-v4",
}
result = {"account": account, "observed_utc": datetime.now(timezone.utc).isoformat(),
          "quota": quota(api), "kernels": [], "datasets": [], "new_submissions": 0}
for kind in ("kernels", "datasets"):
    for page in range(1, 101):
        rows = (api.kernels_list(mine=True, page=page, page_size=100) if kind == "kernels"
                else api.dataset_list(mine=True, page=page)) or []
        for row in rows:
            ref = getattr(row, "ref", "") or ""
            title = getattr(row, "title", "") or ""
            in_scope = pattern.search(ref + " " + title) or ref in speedup_aliases
            if ref.split("/")[0] in ALLOWED and in_scope and "zaic" not in (ref + " " + title).lower():
                result[kind].append({"ref": ref, "title": title,
                    "private": getattr(row, "is_private", None),
                    "version": getattr(row, "current_version_number", None)})
        if not rows:
            break
    else:
        raise RuntimeError("Inventory pagination exceeded safety limit")
    print(account, kind, len(result[kind]), "matching records", flush=True)
target = Path("outputs/v25/provenance") / (account + "_inventory.json")
target.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n")
print(json.dumps({"account": account, "quota": result["quota"],
                  "kernels": len(result["kernels"]), "datasets": len(result["datasets"])}), flush=True)
