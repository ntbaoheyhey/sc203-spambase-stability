"""Generate an evidence-linked Markdown report from real run files only."""

import argparse
from pathlib import Path
import json
import csv

p = argparse.ArgumentParser()
p.add_argument("root")
args = p.parse_args()
root = Path(args.root)
out = root / "report"
out.mkdir(parents=True, exist_ok=True)
lines = [
    "# SC203 · Báo cáo kết quả chạy",
    "",
    "Bảng dưới sinh từ output của phiên chạy; ô thiếu không được điền bằng kết quả giả.",
    "",
]
files = []
for name, path in [
    ("Validation starter", root / "validation/summary.json"),
    ("Validation campaign", root / "campaign/validation/summary.json"),
    ("Test đã khóa", root / "final/summary.json"),
]:
    if not path.exists():
        continue
    data = json.loads(path.read_text())
    files.append(str(path.relative_to(root)))
    lines += [
        f"## {name}",
        "",
        f"Manifest SHA256: `{data['manifest_sha256']}`",
        "",
        "| Phương pháp | Mel-SSIM | Đạt ràng buộc | Số bài |",
        "|---|---:|:---:|---:|",
    ]
    for method, value in data["methods"].items():
        lines.append(
            f"| {method} | {value['mean_source_ssim']:.6f} | {value['constraint_met']} | {value['n_sources']} |"
        )
    lines += [
        "",
        f"Scalar blend chọn bằng validation: `{data['selected_scalar_blend']}`",
        "",
    ]
    with (out / (path.parent.name + "-" + path.parent.parent.name + ".csv")).open(
        "w", newline=""
    ) as f:
        w = csv.writer(f)
        w.writerow(["method", "mean_source_ssim", "constraint_met", "n_sources"])
        for k, v in data["methods"].items():
            w.writerow([k, v["mean_source_ssim"], v["constraint_met"], v["n_sources"]])
for name in [
    "calibration.json",
    "campaign/search-status.json",
    "campaign/confirm-status.json",
    "campaign/importance.json",
    "final/statistics.json",
    "final/multiseed-statistics.json",
]:
    path = root / name
    if path.exists():
        files.append(name)
        lines += [
            f"## {name}",
            "",
            "```json",
            json.dumps(json.loads(path.read_text()), ensure_ascii=False, indent=2),
            "```",
            "",
        ]
if not (root / "final/statistics.json").exists():
    lines += [
        "**Chưa có kết quả test đã khóa. Không kết luận giả thuyết nghiên cứu từ validation.**",
        "",
    ]
lines += [
    "## Giới hạn diễn giải",
    "",
    "Đây là tập con EQ/Dynamics của dataset chính thức. Không so trực tiếp với điểm toàn benchmark trong paper. Clean/no-op dùng prompt quy ước; không phải nhãn identity do tác giả cung cấp. CI đa seed ở đây bootstrap theo bài sau khi lấy trung bình metric qua seed; không ước lượng riêng bất định giữa seed.",
    "",
    "Nguồn: " + ", ".join(f"`{x}`" for x in files),
]
(out / "REPORT.md").write_text("\n".join(lines) + "\n")
print(out / "REPORT.md")
