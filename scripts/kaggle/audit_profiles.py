"""Reproducible metadata audit. Does not open audio, weights, or model scores."""

import argparse
from collections import Counter
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
from sonic_refine.common import (
    ROOT,
    read_json,
    read_jsonl,
    write_json,
    sha,
    DATASET,
    DATA_REV,
)
from sonic_refine.data import catalog, select_manifest


def describe(rows):
    roles = {}
    for role in ["train", "validation", "test"]:
        selected = [r for r in rows if r["split"] == role]
        roles[role] = {
            "rows": len(selected),
            "sources": len({r["source_id"] for r in selected}),
            "groups": dict(sorted(Counter(r["group"] for r in selected).items())),
            "attributes": dict(
                sorted(Counter(s for r in selected for s in r["specifics"]).items())
            ),
            "genres": dict(sorted(Counter(r["genre"] for r in selected).items())),
            "duration_seconds": sum(r["clip_end"] - r["clip_start"] for r in selected),
        }
    sets = {s: {r["source_id"] for r in rows if r["split"] == s} for s in roles}
    overlaps = {
        a + " vs " + b: len(sets[a] & sets[b])
        for a, b in [("train", "validation"), ("train", "test"), ("validation", "test")]
    }
    if any(overlaps.values()) or len({r["source_id"] for r in rows}) != len(rows):
        raise ValueError("Expected one row/source with no split overlap")
    return {
        "roles": roles,
        "source_overlap": overlaps,
        "validation_attributes_fewer_than_3": {
            k: v for k, v in roles["validation"]["attributes"].items() if v < 3
        },
        "test_attributes_absent_in_validation": sorted(
            set(roles["test"]["attributes"]) - set(roles["validation"]["attributes"])
        ),
        "test_attributes_absent_in_train": sorted(
            set(roles["test"]["attributes"]) - set(roles["train"]["attributes"])
        ),
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--metadata", required=True)
    parser.add_argument("--out", default=str(ROOT / "docs/kaggle/data_audit"))
    args = parser.parse_args()
    metadata = Path(args.metadata)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    receipt = read_json(metadata / "receipt.json")
    for item in receipt["files"]:
        if sha(metadata / item["path"]) != item["sha256"]:
            raise ValueError("Metadata file hash changed")
    rows, overview = catalog(metadata)
    eligible = [
        r
        for r in rows
        if r["group"] in ["EQ", "Dynamics"]
        and len(r["specifics"]) == 1
        and not r["hidden_clipping"]
        and r["clip_end"] - r["clip_start"] == 30
        and r["input_sr"] == r["gt_sr"] == 44100
    ]
    profiles = {}
    for name, suffix in [("starter", ""), ("research", "_research")]:
        path = ROOT / f"configs/kaggle/manifest{suffix}.jsonl"
        chosen = read_jsonl(path)
        plan = read_json(ROOT / f"configs/kaggle/data_plan{suffix}.json")
        if select_manifest(rows, plan["sizes"], plan["seed"])[0] != chosen:
            raise ValueError("Manifest is not reproducible from metadata")
        profiles[name] = dict(describe(chosen), manifest_sha256=sha(path))
    cross = {
        s: len(
            {
                r["source_id"]
                for r in read_jsonl(ROOT / "configs/kaggle/manifest.jsonl")
                if r["split"] == s
            }
            & {
                r["source_id"]
                for r in read_jsonl(ROOT / "configs/kaggle/manifest_research.jsonl")
                if r["split"] == s
            }
        )
        for s in ["train", "validation", "test"]
    }
    result = {
        "dataset": DATASET,
        "revision": DATA_REV,
        "metadata_receipt_sha256": sha(metadata / "receipt.json"),
        "audio_or_scores_opened": False,
        "catalog": overview,
        "eligible_rows": len(eligible),
        "eligible_unique_sources": len({r["source_id"] for r in eligible}),
        "eligible_rows_by_official_split": dict(
            Counter(r["official_split"] for r in eligible)
        ),
        "profiles": profiles,
        "profile_overlap_by_role": cross,
    }
    write_json(out / "audit.json", result)
    lines = [
        "# Kiểm kê metadata SonicMasterDataset",
        "",
        "Sinh bằng `scripts/kaggle/audit_profiles.py`; không đọc audio hoặc điểm mô hình.",
        "",
        f"Dataset: `{DATASET}` · revision `{DATA_REV}`.",
        "",
        f"Toàn bộ: {overview['rows']:,} hàng / {overview['sources']:,} nguồn; {overview['cross_split_sources']} nguồn trùng split chính thức.",
        f"Đủ điều kiện subset: {len(eligible):,} hàng / {len({r['source_id'] for r in eligible}):,} nguồn. Một nguồn có thể có nhiều variant đủ điều kiện; manifest chỉ chọn một.",
        "",
        "| Profile | Split | Số bài | EQ | Dynamics | Phút audio mỗi bản |",
        "|---|---|---:|---:|---:|---:|",
    ]
    for name, profile in profiles.items():
        for split, d in profile["roles"].items():
            lines.append(
                f"| {name} | {split} | {d['sources']} | {d['groups'].get('EQ', 0)} | {d['groups'].get('Dynamics', 0)} | {d['duration_seconds'] / 60:g} |"
            )
    for name, profile in profiles.items():
        lines += [
            "",
            f"## {name}",
            "",
            "| Attribute | Train | Validation | Test |",
            "|---|---:|---:|---:|",
        ]
        attrs = sorted(
            set.union(*(set(v["attributes"]) for v in profile["roles"].values()))
        )
        for attr in attrs:
            counts = [
                str(profile["roles"][s]["attributes"].get(attr, 0))
                for s in ["train", "validation", "test"]
            ]
            lines.append("| " + attr + " | " + " | ".join(counts) + " |")
        lines += [
            "",
            "Attribute có trong test nhưng vắng ở validation: `"
            + str(profile["test_attributes_absent_in_validation"])
            + "`.",
            "Attribute validation có dưới 3 bài: `"
            + str(profile["validation_attributes_fewer_than_3"])
            + "`. Không đủ để kết luận chắc chắn theo từng attribute.",
            "Phân bố genre và SHA256 manifest: xem `audit.json`.",
        ]
    lines += [
        "",
        "## Giới hạn",
        "",
        f"Hai profile trùng nguồn theo split: `{cross}`. Không coi profile research là test mới nếu đã xem test starter.",
        "Official source IDs bảo đảm disjoint theo metadata, không chứng minh không trùng nhạc qua phiên bản/artist hoặc không nằm trong pretraining của VAE. Chưa làm audio fingerprint toàn tập.",
        "Kiểm kê test ở đây chỉ đọc metadata để kiểm thiết kế. Chưa mở audio test hoặc xem score. Không thay manifest để có điểm tốt hơn.",
        "",
    ]
    (out / "DATA_AUDIT.md").write_text("\n".join(lines))
    print(out / "DATA_AUDIT.md")


if __name__ == "__main__":
    main()
