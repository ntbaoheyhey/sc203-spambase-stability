"""Evidence-linked report and figures; no fabricated or paper-derived scores."""

import argparse
import csv
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
from sonic_refine.common import read_json, read_jsonl, write_json, sha
from sonic_refine.analysis import hypothesis_decisions


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("root")
    args = parser.parse_args()
    root = Path(args.root)
    out = root / "report"
    out.mkdir(parents=True, exist_ok=True)
    sources = {}
    lines = [
        "# SC203 · Báo cáo từ phiên chạy",
        "",
        "Số liệu chỉ lấy từ output hiện có. Thiếu dữ liệu thì giữ trạng thái chưa chạy; không điền số của paper hoặc fixture.",
        "",
    ]

    def read(name):
        path = root / name
        if not path.exists():
            return None
        sources[name] = sha(path)
        return read_json(path)

    def table(filename, fields, rows):
        with (out / filename).open("w", newline="") as f:
            w = csv.writer(f)
            w.writerow(fields)
            w.writerows(rows)

    summaries = {}
    for label, stage in [
        ("Validation starter", "validation"),
        ("Validation campaign", "campaign/validation"),
        ("Test đã khóa", "final"),
    ]:
        data = read(stage + "/summary.json")
        if data is None:
            continue
        summaries[stage] = data
        lines += [
            f"## {label}",
            "",
            f"Manifest SHA256: `{data['manifest_sha256']}`",
            "",
            "| Phương pháp | Mel-SSIM | Đạt ràng buộc | Số bài | Head RTF |",
            "|---|---:|:---:|---:|---:|",
        ]
        rows = []
        attrs = []
        for method, v in data["methods"].items():
            rtf = v.get("mean_head_rtf")
            rtf_text = "—" if rtf is None else f"{rtf:.5f}"
            lines.append(
                f"| {method} | {v['mean_source_ssim']:.6f} | {v['constraint_met']} | {v['n_sources']} | {rtf_text} |"
            )
            rows.append(
                [
                    method,
                    v["mean_source_ssim"],
                    v["constraint_met"],
                    v["n_sources"],
                    rtf,
                    v.get("parameters"),
                ]
            )
            for attr, value in v.get("attributes", {}).items():
                attrs.append(
                    [method, attr]
                    + [
                        value[k]
                        for k in [
                            "input_error",
                            "baseline_error",
                            "candidate_error",
                            "benefit",
                            "retained",
                            "n",
                        ]
                    ]
                )
        key = stage.replace("/", "-")
        table(
            key + "-metrics.csv",
            [
                "method",
                "mel_ssim",
                "constraint_met",
                "n_sources",
                "head_rtf",
                "parameters",
            ],
            rows,
        )
        table(
            key + "-attributes.csv",
            [
                "method",
                "attribute",
                "input_error",
                "baseline_error",
                "candidate_error",
                "benefit",
                "retained",
                "n",
            ],
            attrs,
        )
        lines += [
            "",
            f"Scalar control từ validation: `{data['selected_scalar_blend']}`; nguồn lựa chọn: `{data.get('selection_source', 'not recorded')}`.",
            "Ràng buộc trong bảng là kiểm tra ở split này; control đã khóa vẫn giữ nguyên dù không đạt trên test. RTF chỉ đo head gồm copy CPU/GPU, không gồm backbone hoặc metric.",
            "",
        ]
        diag = read(stage + "/diagnostics.json")
        if diag:
            lines += [
                "| Group | Method | SSIM | MAE | Số bài |",
                "|---|---|---:|---:|---:|",
            ]
            for group, methods in diag["by_group"].items():
                for method in [
                    "input",
                    "baseline",
                    "refiner",
                    "no_preservation",
                    "no_prompt",
                ]:
                    if method in methods:
                        v = methods[method]
                        lines.append(
                            f"| {group} | {method} | {v['mean_source_ssim']:.6f} | {v['mean_source_mae']:.6f} | {v['n_sources']} |"
                        )
            lines += [
                "",
                "Clean/no-op: đối chiếu MAE với tín hiệu sạch; số bài bị làm thay đổi nhiều hơn frozen:",
                "",
                "| Method | No-op MAE | Số bài tệ hơn frozen | Số bài |",
                "|---|---:|---:|---:|",
            ]
            for method, v in diag["clean_noop"].items():
                lines.append(
                    f"| {method} | {v['mean_source_mae']:.6f} | {v['sources_worse_mae_than_frozen']} | {v['n_sources']} |"
                )
            lines += [
                "",
                f"Chẩn đoán theo group/no-op là thăm dò; bảng group hiển thị seed 203. Các seed khác và p chưa hiệu chỉnh: `../{stage}/diagnostics.json`.",
                "",
            ]
        score_path = root / stage / "scores.jsonl"
        if score_path.exists():
            sources[stage + "/scores.jsonl"] = sha(score_path)
            records = read_jsonl(score_path)
            if records and "refiner" in records[0]["methods"]:
                worst = sorted(
                    records,
                    key=lambda r: r["methods"]["refiner"]["mel_ssim"]
                    - r["methods"]["baseline"]["mel_ssim"],
                )[:10]
                table(
                    key + "-worst10.csv",
                    [
                        "id",
                        "source_id",
                        "group",
                        "attributes",
                        "refiner_minus_baseline_ssim",
                    ],
                    [
                        [
                            r["id"],
                            r["source_id"],
                            r["group"],
                            ";".join(r["specifics"]),
                            r["methods"]["refiner"]["mel_ssim"]
                            - r["methods"]["baseline"]["mel_ssim"],
                        ]
                        for r in worst
                    ],
                )
                lines += [
                    f"Danh sách 10 ca có delta thấp nhất: `{key}-worst10.csv` (seed 203, chưa phải giải thích nguyên nhân).",
                    "",
                ]
    lock = read("final-lock.json")
    single = read("final/statistics.json")
    multi = read("final/multiseed-statistics.json")
    primary = single if lock and lock["single_seed_scope"] else multi
    if not primary or primary.get("status") == "incomplete" or not lock:
        lines += [
            "**Chưa đủ kết quả test và lock đúng phạm vi để kết luận giả thuyết.**",
            "",
        ]
    else:
        lines += [
            "## So sánh chính",
            "",
            "Phạm vi: "
            + (
                "một seed, exploratory"
                if lock["single_seed_scope"]
                else "trung bình metric 3 seed theo từng nguồn; CI bootstrap theo nguồn"
            )
            + ".",
            "",
            "| Đối chứng | Δ SSIM | 95% CI | p Holm | Rank-biserial | N nguồn |",
            "|---|---:|---|---:|---:|---:|",
        ]
        rows = []
        for control, v in primary["comparisons"].items():
            effect = v.get("rank_biserial")
            lines.append(
                f"| {control} | {v['mean_delta']:.6f} | [{v['ci95'][0]:.6f}, {v['ci95'][1]:.6f}] | {v['p_holm']:.6g} | {effect} | {v['n_sources']} |"
            )
            rows.append(
                [
                    control,
                    v["mean_delta"],
                    *v["ci95"],
                    v["p_holm"],
                    effect,
                    v["n_sources"],
                ]
            )
        table(
            "primary-comparisons.csv",
            [
                "control",
                "mean_delta",
                "ci_low",
                "ci_high",
                "p_holm",
                "rank_biserial",
                "n_sources",
            ],
            rows,
        )
        decisions = hypothesis_decisions(primary, lock["scalar_blend"])
        write_json(out / "hypotheses.json", decisions)
        lines += [
            "",
            "Các ngưỡng H1/H2 là 0,03/0,02; còn cần CI dương, p Holm <0,05 và đạt restoration constraint.",
            "",
        ]
        for h, value in decisions.items():
            lines.append(
                f"- {h}: "
                + (
                    "đạt quy tắc đã khai báo trong tập con này."
                    if value["supported_under_prespecified_rule"]
                    else "chưa đủ bằng chứng theo quy tắc đã khai báo; không đồng nghĩa tương đương."
                )
            )
        if primary.get("seed_sensitivity"):
            lines += ["", "Độ nhạy seed (SD mẫu của mean SSIM theo 3 seed):", ""]
            for kind, v in primary["seed_sensitivity"].items():
                lines.append(
                    f"- {kind}: SD={v['sample_sd']:.6f}, range={v['range']}; chỉ 3 seed."
                )
    for name in [
        "calibration.json",
        "campaign/search-status.json",
        "campaign/confirm-status.json",
        "campaign/selection.json",
        "campaign/importance.json",
        "campaign/importance-by-group.json",
        "campaign/pairwise-surrogate.json",
    ]:
        data = read(name)
        if data is not None:
            lines += [
                "",
                f"Chi tiết: [{name}](../{name}) · trạng thái diễn giải: `{data.get('interpretation', data.get('complete', 'xem file'))}`.",
            ]
    if summaries:
        import matplotlib

        matplotlib.use("Agg")
        import matplotlib.pyplot as plt

        stage = next(reversed(summaries))
        data = summaries[stage]
        methods = [m for m in data["methods"] if "_s" not in m]
        fig, ax = plt.subplots(figsize=(10, 5))
        vals = [data["methods"][m]["mean_source_ssim"] for m in methods]
        colors = [
            "#167d8d" if data["methods"][m]["constraint_met"] else "#b9c3c7"
            for m in methods
        ]
        ax.barh(methods, vals, color=colors)
        ax.set_xlabel("Mean source mel-SSIM")
        ax.set_title(stage + " · teal: restoration constraint met")
        fig.tight_layout()
        fig.savefig(out / "method-scores.png", dpi=160)
        plt.close(fig)
        lines += ["", "![Mean source mel-SSIM](method-scores.png)", ""]
    lines += [
        "",
        "## Giới hạn diễn giải",
        "",
        "Tập con EQ/Dynamics, mỗi source một variant; không phải toàn benchmark. Không so trực tiếp số paper. Chưa có FAD-CLAP/Audiobox PQ hoặc đánh giá nghe. Clean/no-op là prompt quy ước. CI đa seed chỉ resample nguồn, có điều kiện trên ba seed, không nhân cỡ mẫu lên ba lần. Ràng buộc restoration kiểm theo từng attribute, chưa có power analysis đảm bảo cỡ mẫu. Pairwise surrogate là xấp xỉ partial dependence, không phải exact tree fANOVA; chỉ diễn giải exploratory khi surrogate đủ chất lượng.",
        "",
        "## Nguồn kiểm chứng",
        "",
    ]
    lines += [
        f"- `{name}` · SHA256 `{value}`" for name, value in sorted(sources.items())
    ]
    if not sources:
        lines += ["Chưa có output thực nghiệm để tổng hợp."]
    (out / "REPORT.md").write_text("\n".join(lines) + "\n")
    write_json(
        out / "report-receipt.json",
        {
            "inputs": sources,
            "generator_sha256": sha(__file__),
            "outputs": {
                p.name: sha(p)
                for p in out.iterdir()
                if p.is_file() and p.name != "report-receipt.json"
            },
        },
    )
    print(out / "REPORT.md")


if __name__ == "__main__":
    main()
