"""Render C1's DEV_FIT dashboard from the source-level intervals delivered by C3."""

import argparse
import csv
import os
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

METRICS = ("pq", "mel_ssim", "mmsnr")
BLEND = ["S", *(f"BLEND_{i:02d}" for i in range(1, 10)), "X"]
ORACLE = [
    "C_ORACLE_ROUNDTRIP",
    *(f"IAD_ORACLE_w{i:04d}" for i in (250, 500, 750, 1000)),
]
WEIGHTS = (0, 250, 500, 750, 1000)
PRACTICAL = [f"IAD_SONIC_w{w:04d}" for w in WEIGHTS]
IAD_S = [f"IAD_S_SONIC_w{w:04d}" for w in WEIGHTS]
SHUFFLE = [f"IAD_SHUFFLE_SONIC_w{w:04d}" for w in WEIGHTS]
LABELS = {
    "S": "S",
    "X": "X",
    "M1": "M1",
    "Cv_FLOAT": "Cv(X)",
    "DFT0_ORACLE": "DFT0 oracle",
    "POST": "POST",
    "C_ORACLE_ROUNDTRIP": "IAD oracle w=0 · Cv sạch",
}
LABELS["DFT0_SONIC"] = "DFT0 thực dụng"
for family, name in [
    (PRACTICAL, "IAD thực dụng"),
    (IAD_S, "IAD-S"),
    (SHUFFLE, "IAD-shuffle"),
]:
    for w, arm in zip(WEIGHTS, family):
        LABELS[arm] = f"{name} w={w/1000:g}"
for i, arm in enumerate(BLEND[1:-1], 1):
    LABELS[arm] = f"Blend α={i / 10:g}"
for i, arm in enumerate(ORACLE[1:], 1):
    LABELS[arm] = f"IAD oracle w={i / 4:g}"


def report_link(path):
    report_dir = Path(__file__).resolve().parents[2] / "docs" / "v34"
    return os.path.relpath(path.resolve(), report_dir)


def value(row, arm):
    cells = [row.get(arm + suffix) for suffix in ("_mean", "_lo", "_hi")]
    if not all(cells):
        return None
    return tuple(float(cell) for cell in cells)


def complete(rows, arm, n):
    return all(
        value(rows[k], arm) is not None
        and int(rows[k][arm + "_n"]) == n
        and int(rows[k][arm + "_pairs"]) == 7 * n
        for k in METRICS
    )


def interpolate(rows, q, curve=BLEND):
    matches = []
    for a, b in zip(curve, curve[1:]):
        qa, qb = (value(rows["pq"], x)[0] for x in (a, b))
        if min(qa, qb) <= q <= max(qa, qb):
            if qa == qb:
                matches.extend(
                    tuple(value(rows[k], x)[0] for k in METRICS[1:]) for x in (a, b)
                )
            else:
                t = (q - qa) / (qb - qa)
                matches.append(
                    tuple(
                        (1 - t) * value(rows[k], a)[0] + t * value(rows[k], b)[0]
                        for k in METRICS[1:]
                    )
                )
    if matches:
        return tuple(max(pair[i] for pair in matches) for i in range(2))
    return None


def format_cell(row, arm, n):
    v = value(row, arm)
    if v is None or int(row[arm + "_n"]) != n:
        return "—"
    return f"{v[0]:.3f} [{v[1]:.3f}, {v[2]:.3f}]"


def controls(rows):
    arms = [key[:-5] for key in rows["pq"] if key.endswith("_mean")]
    return sorted(
        a
        for a in arms
        if a.startswith("IAD")
        and a not in ORACLE + PRACTICAL + IAD_S + SHUFFLE
        and a != "IAD_ORACLE_w0000"
    )


def draw_panel(axes, rows, n, title):
    families = [
        (BLEND, "#16726c", "o"),
        (ORACLE, "#b64c21", "D"),
        (["M1"], "#2a5391", "^"),
        (["Cv_FLOAT"], "#6e558b", "s"),
        (["DFT0_ORACLE"], "#454952", "P"),
        (["POST"], "#926d27", "v"),
        (PRACTICAL, "#0659a0", "D"),
        (IAD_S, "#664499", "v"),
        (SHUFFLE, "#a13064", "X"),
        (["DFT0_SONIC"], "#6c5c50", "X"),
    ]
    family_labels = [
        "S, X và blend theo α",
        "IAD oracle, w = 0…1",
        "M1",
        "Cv(X)",
        "DFT0 oracle",
        "POST",
        "IAD thực dụng",
        "IAD-S",
        "IAD-shuffle",
        "DFT0 thực dụng",
    ]
    for arm in controls(rows):
        families.append(([arm], "#984687", "*"))
        family_labels.append(arm)
    for ax, metric, ylabel in zip(
        axes, METRICS[1:], ["Mel-SSIM", "Multi-Mel-SNR (dB)"]
    ):
        for arms, color, marker in families:
            coords = []
            for arm in arms:
                if not complete(rows, arm, n):
                    coords.append((float("nan"), float("nan")))
                    continue
                x, xlo, xhi = value(rows["pq"], arm)
                y, ylo, yhi = value(rows[metric], arm)
                coords.append((x, y))
                ax.hlines(y, xlo, xhi, color=color, alpha=0.28, linewidth=1)
                ax.vlines(x, ylo, yhi, color=color, alpha=0.28, linewidth=1)
                if arm in {"S", "X"}:
                    ax.annotate(
                        arm,
                        (x, y),
                        xytext=(5, -13 if arm == "S" else 6),
                        textcoords="offset points",
                        color=color,
                        weight="bold",
                    )
            ax.plot(
                [p[0] for p in coords],
                [p[1] for p in coords],
                color=color,
                lw=1.7,
                marker=marker,
                ms=5,
                markeredgecolor="white",
                markeredgewidth=0.55,
            )
        ax.set_xlabel("Audiobox PQ")
        ax.set_ylabel(ylabel)
        ax.set_title(
            f"{title} · {ylabel}", loc="left", fontsize=12, weight="bold", pad=8
        )
        ax.tick_params(labelbottom=True)
        ax.spines[["top", "right"]].set_visible(False)
        ax.grid(axis="both", alpha=0.16)
    handles = [
        Line2D(
            [],
            [],
            color=color,
            marker=marker,
            linestyle="-" if len(arms) > 1 else "",
            label=label,
        )
        for (arms, color, marker), label in zip(families, family_labels)
        if any(complete(rows, a, n) for a in arms)
    ]
    return handles


def plot(rows, n, full_rows, path):
    panels = [(rows, n, f"{'E2 oracle' if n == 4 else 'DEV_FIT32'} · {n} nguồn")]
    if n != 32 and all(complete(full_rows, arm, 32) for arm in ("S", "X")):
        panels.insert(0, (full_rows, 32, "DEV_FIT32 · 32 nguồn"))

    two_cohorts = len(panels) == 2
    fig, axes = plt.subplots(
        len(panels),
        2,
        squeeze=False,
        figsize=(12, 8.4 if two_cohorts else 5.1),
        sharex=True,
        sharey="col",
    )
    handles = {}
    for axis_row, (data, size, title) in zip(axes, panels):
        for handle in draw_panel(axis_row, data, size, title):
            handles[handle.get_label()] = handle

    fig.subplots_adjust(
        left=0.075,
        right=0.98,
        top=0.865 if two_cohorts else 0.79,
        bottom=0.17 if two_cohorts else 0.25,
        wspace=0.25,
        hspace=0.53,
    )
    fig.suptitle(
        "Chất lượng dự đoán và độ trung thực",
        x=0.072,
        y=0.985,
        ha="left",
        fontsize=18,
        weight="bold",
    )
    fig.text(
        0.073,
        0.923 if two_cohorts else 0.895,
        "Mỗi điểm dùng cùng nguồn cho cả hai tọa độ. Các đoạn ngang và dọc là CI95 theo nguồn.",
        fontsize=10,
    )
    fig.legend(
        handles=handles.values(),
        loc="lower center",
        bbox_to_anchor=(0.5, 0.055),
        ncol=min(6, len(handles)),
        frameon=False,
    )
    fig.text(
        0.073,
        0.023,
        "Đường nối theo thứ tự hệ số đã chấm. C là mốc sạch tự tham chiếu, các giá trị được ghi trong bảng.",
        fontsize=9,
    )
    fig.savefig(path, dpi=165, facecolor="white")
    plt.close(fig)


def plot_paper_oracle(rows, output):
    """Draw the verified pilot from its four-source cohort regardless of later releases."""
    if not all(complete(rows, arm, 4) for arm in BLEND + ORACLE):
        raise ValueError("Incomplete E2 pilot")
    style = {"font.size": 7, "font.family": "DejaVu Sans", "pdf.fonttype": 42}
    with plt.rc_context(style):
        fig, axes = plt.subplots(1, 2, figsize=(3.45, 1.68), sharex=True)
        for ax, metric, title in zip(
            axes, METRICS[1:], ["Mel-SSIM", "Multi-Mel-SNR (dB)"]
        ):
            for arms, name, color, marker in [
                (BLEND, "Blend", "#17736c", "o"),
                (ORACLE, "IAD oracle", "#ae4b24", "D"),
            ]:
                xs = [value(rows["pq"], arm)[0] for arm in arms]
                ys = [value(rows[metric], arm)[0] for arm in arms]
                ax.plot(xs, ys, color=color, marker=marker, ms=2.3, lw=0.85, label=name)
            ax.set_title(title, size=7)
            ax.set_xlabel("Audiobox PQ", fontsize=6.5)
            ax.tick_params(labelsize=6, width=0.5, length=2)
            ax.spines[["top", "right"]].set_visible(False)
            for side in ("left", "bottom"):
                ax.spines[side].set_linewidth(0.5)
            ax.grid(alpha=0.16, linewidth=0.45)
        handles, labels = axes[0].get_legend_handles_labels()
        fig.legend(
            handles, labels, ncol=2, loc="lower center", frameon=False, fontsize=6
        )
        fig.subplots_adjust(left=0.11, right=0.98, bottom=0.33, top=0.85, wspace=0.35)
        fig.savefig(output)
        plt.close(fig)


def donor_diagnostic(path):
    """Report the fixed-donor intervention using C3's paired source intervals."""
    with path.open(newline="") as src:
        stats = {(r["scope"], r["arm"], r["metric"]): r for r in csv.DictReader(src)}
    lines = [
        "",
        "## IAD-shuffle trên latent dự đoán",
        "",
        "Giữ latent và checkpoint của E3. Tại mỗi w, thay X đích bằng X của một bài khác. Hệ số chiếu đo thay đổi đầu ra theo hướng X nguồn cho trừ X đích. Hiệu MSE lấy output shuffle trừ output đúng X ở cùng w, với cùng một tín hiệu tham chiếu. Hệ số chiếu có thể lớn hơn 1.",
        "",
        "| Tập | w | n nguồn / cặp | Hệ số chiếu [CI95] | ΔMSE đến X nguồn cho [CI95] | ΔMSE đến C đích [CI95] |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    metrics = [
        ("donor_projection", 3),
        ("delta_mse_to_donor", 5),
        ("delta_mse_to_clean", 5),
    ]
    panels = [
        ("DEV_FIT32", "DEV_FIT32", WEIGHTS),
        ("FOCUS_union", "FOCUS/vocal", (1000,)),
        ("vocal_panel", "Bản phối có giọng", (1000,)),
    ]
    for scope, name, weights in panels:
        for w in weights:
            arm = f"IAD_SHUFFLE_SONIC_w{w:04d}"
            cells = []
            counts = []
            for metric, digits in metrics:
                row = stats.get((scope, arm, metric))
                if not row or not row["mean"]:
                    cells.append("—")
                    continue
                n = f"{row['n_sources']} / {row['n_pairs']}"
                counts.append(n)
                interval = "—"
                if row["lo"] and row["hi"]:
                    interval = (
                        f"{float(row['lo']):.{digits}f}, {float(row['hi']):.{digits}f}"
                    )
                cells.append(f"{float(row['mean']):.{digits}f} [{interval}]")
            if not counts:
                continue
            if len(set(counts)) == 1:
                n = counts[0]
            else:
                n = "theo từng ô"
                measured = iter(counts)
                cells = [
                    f"{cell} (n={next(measured)})" if cell != "—" else cell
                    for cell in cells
                ]
            lines.append(f"| {name} | {w/1000:g} | {n} | " + " | ".join(cells) + " |")
    lines.extend(
        (
            "",
            "C3 cân đều nguồn đích, dùng 10.000 draw (seed 20261120) và giữ cố định hoán vị nguồn cho (seed 20333). "
            "Các hàng FOCUS/vocal và bản phối có giọng chồng lấn với tập đầy đủ. "
            "Đây là phép đo trên waveform cả bản phối. So IAD với IAD-S tại PQ khớp và endpoint theo separator là hai phép đo riêng. "
            f"[Bảng donor của C3]({report_link(path)})",
        )
    )
    k4 = path.parent.parent / "sc203-c3-v34-donor-k4-r1" / "donor_k4.csv"
    if path.parent.name == "sc203-c3-v34-shuffle-donor-r1" and k4.is_file():
        lines.extend((
            "",
            "C3 đã tính lại từ đầu ra gốc cả 15 ước lượng của năm hàng DEV_FIT32, gồm số nguồn, trung bình và hai cận CI95. "
            "Bản thảo sử dụng năm hàng này. Hai hàng FOCUS/vocal và bản phối có giọng là kết quả thăm dò ngoài phạm vi lần tính lại. "
            f"[Bảng K4 của toàn bộ 32 nguồn]({report_link(k4)})",
        ))
    return lines


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    parser.add_argument("--output", type=Path, default=Path("docs/v34"))
    parser.add_argument(
        "--paper-figure",
        type=Path,
        help="Export the verified four-source E2 curves in English.",
    )
    parser.add_argument(
        "--donor-summary",
        type=Path,
        default=Path(__file__).resolve().parents[2]
        / "outputs/lanes/c3/devfit32_v34/sc203-c3-v34-shuffle-donor-r1/donor_summary.csv",
        help="C3 donor-projection and paired MSE summary",
    )
    args = parser.parse_args()
    panels = {}
    with args.csv.open(newline="") as src:
        for row in csv.DictReader(src):
            panels.setdefault(row["cohort"], {})[row["metric"]] = row
    if args.paper_figure:
        plot_paper_oracle(panels["DEV_FIT_E2_4"], args.paper_figure)
    # E2 and the full cohort are distinct. Never draw a point with PQ from a subset.
    full = panels["DEV_FIT32"]
    if all(complete(full, a, 32) for a in BLEND) and any(
        complete(full, a, 32) for a in PRACTICAL[1:] + ORACLE[1:]
    ):
        n, cohort = 32, "DEV_FIT32"
    else:
        n, cohort = 4, "DEV_FIT_E2_4"
    rows = panels[cohort]
    available = all(complete(rows, a, n) for a in BLEND)
    contrasts = []
    curve = PRACTICAL if any(complete(rows, arm, n) for arm in PRACTICAL) else ORACLE
    method = "IAD thực dụng" if curve == PRACTICAL else "IAD oracle"
    for arm in curve:
        if available and complete(rows, arm, n):
            q = value(rows["pq"], arm)[0]
            ref = interpolate(rows, q)
            if ref is not None:
                contrasts.append(
                    (
                        arm,
                        q,
                        *(
                            value(rows[k], arm)[0] - score
                            for k, score in zip(METRICS[1:], ref)
                        ),
                    )
                )
    fig_name = "P1_PARETO.png"
    out = args.output
    out.mkdir(exist_ok=True, parents=True)
    plot(rows, n, full, out / fig_name)
    positive = sum(ms > 0 and snr > 0 for _, _, ms, snr in contrasts)
    panel_name = "E2" if cohort == "DEV_FIT_E2_4" else "DEV_FIT32"
    conclusion = (
        (
            f"Trên {n} nguồn {panel_name}, {positive}/{len(contrasts)} điểm {method} nằm trong miền PQ của blend "
            "có trung bình cao hơn ở cả Mel-SSIM và Multi-Mel-SNR."
        )
        if contrasts
        else (
            f"Trên {n} nguồn {panel_name}, chưa có điểm IAD đủ dữ liệu để so ở PQ khớp với blend."
        )
    )
    reference_coverage = all(complete(full, a, 32) for a in ("C", "X", "Cv_FLOAT", "S"))
    lead = conclusion
    if reference_coverage and n != 32:
        q_s = value(full["pq"], "S")[0]
        q_x = value(full["pq"], "X")[0]
        mel_gap = value(full["mel_ssim"], "S")[0] - value(full["mel_ssim"], "X")[0]
        lead = (
            f"Trên 32 nguồn, hiệu S − X là {q_s-q_x:+.3f} PQ và {mel_gap:+.3f} Mel-SSIM, "
            "còn phép so IAD với đường blend tại cùng PQ mới có trên bốn nguồn E2."
        )
    lines = [
        lead,
        "",
        "# P1 · Đường biên fidelity–quality",
        "",
        "Kết luận trên dùng nội suy các trung bình thăm dò. CSV của C3 cung cấp CI95 pointwise của từng tọa độ. CI cho **hiệu ở PQ khớp** cần dựng lại đường blend trong cùng lượt bootstrap theo nguồn. Độ phủ của phép ghép được trình bày riêng bên dưới. G1 chưa mở. DEV_FIT32 thuộc tập nhạc SonicMaster đã thấy trong huấn luyện.",
        "",
        f"![PQ và hai thước đo fidelity, mỗi hàng ghi số nguồn đủ cả hai tọa độ]({fig_name})",
        "",
        "## Các điểm có cùng quần thể",
        "",
        "| Arm | n nguồn | PQ [CI95] | Mel-SSIM [CI95] | Multi-Mel-SNR, dB [CI95] |",
        "|---|---:|---:|---:|---:|",
    ]
    arms = [
        *BLEND,
        "Cv_FLOAT",
        "M1",
        "POST",
        "DFT0_ORACLE",
        *ORACLE,
        "DFT0_SONIC",
        *PRACTICAL,
        *IAD_S,
        *SHUFFLE,
        *controls(rows),
    ]
    for arm in arms:
        cols = [format_cell(rows[k], arm, n) for k in METRICS]
        if any(col != "—" for col in cols):
            lines.append(f"| {LABELS.get(arm,arm)} | {n} | " + " | ".join(cols) + " |")
    lines += [
        "",
        "Điểm w=0 của E2 là D(E(C)). Cv(X) là D(E(X)). Mỗi hàng dùng cùng panel. Dấu gạch biểu thị metric chưa đủ số nguồn. Đối chứng IAD-S và IAD-shuffle, POST, IAD và DFT0 thực dụng được đưa lên hình khi có đủ cả ba tọa độ trên cùng panel.",
        "",
        "## Khoảng cách với blend tại PQ khớp",
        "",
        *([conclusion, ""] if lead != conclusion else []),
        f"| Điểm {panel_name} (n={n}) | PQ mục tiêu | Δ Mel-SSIM | Δ Multi-Mel-SNR (dB) |",
        "|---|---:|---:|---:|",
    ]
    for arm, q, ms, snr in contrasts:
        lines.append(f"| {LABELS[arm]} | {q:.3f} | {ms:+.4f} | {snr:+.3f} |")
    lines += [
        "",
        "Các điểm ngoài miền blend không được ngoại suy. Bảng trình bày toàn bộ các mức w có thể ghép. Đường nội suy nối các cấu hình đã chấm; nó không tạo waveform ở alpha trung gian. M1 và DFT0 trên hình là các điểm đo trực tiếp.",
        "",
        "## Kết quả đủ 32 nguồn DEV_FIT",
        "",
        "| Arm | n nguồn | PQ [CI95] | Mel-SSIM [CI95] | Multi-Mel-SNR, dB [CI95] |",
        "|---|---:|---:|---:|---:|",
    ]
    full = panels["DEV_FIT32"]
    for arm in ["C", *arms]:
        if int(full["mel_ssim"].get(arm + "_n") or 0) == 32:
            lines.append(
                f"| {LABELS.get(arm,arm)} | 32 | {format_cell(full['pq'],arm,32)} | {format_cell(full['mel_ssim'],arm,32)} | {format_cell(full['mmsnr'],arm,32)} |"
            )
    lines += [
        "",
        "Mỗi nguồn có cùng trọng số. Dấu gạch biểu thị metric chưa đủ 32 nguồn trên cùng arm. Multi-Mel-SNR của C so với chính nó được giữ trong bảng để đọc cùng thang đo của scorer.",
        "",
        f"Nguồn là CSV tổng hợp C3. Hình dùng nguyên mean và CI95 đã giao. [Bảng điểm và độ phủ]({report_link(args.csv)}) · [Bản giải thích của C3](../lanes/c3/DEV_FIT32_v34.md)",
    ]
    spread_file = args.csv.with_name("e0_baseline_spread.csv")
    if reference_coverage and spread_file.is_file():
        with spread_file.open(newline="") as src:
            deltas = {
                r["metric"]: r
                for r in csv.DictReader(src)
                if r["stratum"] == "all"
                and r["arm"] == "X"
                and r["reference"] == "S"
                and r["n"] == "32"
                and r["pairs"] == "224"
                and r["metric"] in METRICS
            }
        if all(k in deltas for k in METRICS):
            lines.extend(
                (
                    "",
                    "**S so với X trên 32 nguồn.** Các hiệu dưới đây dùng cùng 224 cặp. "
                    "C3 đã tính CI95 theo nguồn cho X trừ S. Bảng đảo dấu cả hiệu lẫn hai đầu mút để đọc theo chiều phục hồi.",
                    "",
                    "| Metric | Hiệu S − X [CI95] |",
                    "|---|---:|",
                )
            )
            for key, label in zip(
                METRICS, ("Audiobox PQ", "Mel-SSIM", "Multi-Mel-SNR (dB)")
            ):
                d = deltas[key]
                lines.append(
                    f"| {label} | {-float(d['mean']):+.4f} [{-float(d['hi']):+.4f}, {-float(d['lo']):+.4f}] |"
                )
            lines.extend(
                ("", f"[Hiệu ghép theo nguồn do C3 tính]({report_link(spread_file)})")
            )
    if all(complete(rows, a, n) for a in curve) and complete(rows, "M1", n):
        q_m1 = value(rows["pq"], "M1")[0]
        iad_at_m1 = interpolate(rows, q_m1, curve)
        if iad_at_m1 is not None:
            delta_mel = iad_at_m1[0] - value(rows["mel_ssim"], "M1")[0]
            delta_snr = iad_at_m1[1] - value(rows["mmsnr"], "M1")[0]
            lines.extend(
                (
                    "",
                    "## Đối chiếu M1 và DFT0",
                    "",
                    f"Tại PQ trung bình của M1 ({q_m1:.3f}, n={n}), nội suy các trung bình trên đường "
                    f"{method} cho hiệu so với M1 là {delta_mel:+.4f} Mel-SSIM và {delta_snr:+.3f} dB "
                    "Multi-Mel-SNR. CI cho hai hiệu này chưa có.",
                )
            )
        dft = "DFT0_SONIC" if curve == PRACTICAL else "DFT0_ORACLE"
        if complete(rows, dft, n):
            q_dft = value(rows["pq"], dft)[0]
            if interpolate(rows, q_dft, curve) is None:
                measured_q = [value(rows["pq"], arm)[0] for arm in curve]
                closest_gap = min(abs(q - q_dft) for q in measured_q)
                lines.extend(
                    (
                        "",
                        f"{LABELS[dft]} có PQ {q_dft:.3f}, miền PQ đo được của {method} là [{min(measured_q):.3f}, {max(measured_q):.3f}]. Khoảng cách nhỏ nhất giữa hai trung bình PQ là {closest_gap:.3f}. "
                        "Có thể báo các điểm đo và contrast ghép từng w, nhưng chưa có phép so "
                        "hai hệ ở đúng cùng PQ trên lưới này.",
                    )
                )
    k4_file = args.csv.with_name("e2_matched_pq_k4.csv")
    if not k4_file.is_file():
        k4_file = args.csv.parent.parent / "e2_matched_pq_k4.csv"
    if k4_file.is_file():
        with k4_file.open(newline="") as src:
            verified = list(csv.DictReader(src))
        lines.extend(
            (
                "",
                "## Kiểm lại từ output gốc của E2",
                "",
                "C3 tái lập đường blend qua mọi cặp alpha kề trong từng draw trên bốn nguồn và 28 cặp. Khi nhiều đoạn giao, lấy fidelity cao nhất cho từng metric. CI95 ở đây là khoảng pointwise của hiệu ghép PQ. Khoảng chỉ tính trên draw có giao không thay thế CI95 đầy đủ.",
                "",
                "| Arm E2 | Metric | n nguồn | Hiệu [CI95 đầy đủ] | Draw thiếu giao / 10.000 |",
                "|---|---|---:|---:|---:|",
            )
        )
        for row in verified:
            name = LABELS.get(row["arm"], row["arm"])
            gap = f"{float(row['point']):+.4f}" if row["point"] else "—"
            ci = (
                f"[{float(row['ci95_lo']):+.4f}, {float(row['ci95_hi']):+.4f}]"
                if row["ci95_lo"] and row["ci95_hi"]
                else "[—]"
            )
            lines.append(
                f"| {name} | {row['metric']} | {row['n_sources']} | {gap} {ci} | "
                f"{row['no_intersection_draws']} |"
            )
        lines.extend(
            (
                "",
                "Kết quả n=4 dùng latent sạch, tất cả bảy biến thể mỗi nguồn. "
                f"[Kết quả C3 từ output gốc]({report_link(k4_file)})",
            )
        )
    focus_file = args.csv.with_name("matched_pq.csv")
    if focus_file.is_file():
        with focus_file.open(newline="") as src:
            focus = list(csv.DictReader(src))
        lines.extend(
            (
                "",
                "## Phép ghép trên đúng mask FOCUS/vocal",
                "",
                "Bảng riêng này dùng hợp các biến thể FOCUS và panel vocal. C3 khóa một đoạn blend trong mỗi phép ước lượng dưới đây. Mỗi CI được chép nguyên từ kết quả, ô trống nghĩa là phép ghép mất support.",
                "",
                "| Điểm | n nguồn | Metric | Hiệu trung bình | CI95 | Draw thiếu giao |",
                "|---|---:|---|---:|---|---:|",
            )
        )
        for result in focus:
            if not result["mean_gap"]:
                continue
            ci = (
                f"[{float(result['lo']):.4f}, {float(result['hi']):.4f}]"
                if result["lo"] and result["hi"]
                else "—"
            )
            arm = LABELS.get(result["arm"], result["arm"])
            lines.append(
                f"| {arm} | {result['n_sources']} | {result['metric']} | "
                f"{float(result['mean_gap']):+.4f} | {ci} | {result['undefined_draws']} |"
            )
        lines += [
            "",
            f"Số draw thiếu giao được báo trên 10.000 draw theo nguồn. Giữ nguyên tất cả draw khi xét độ tin cậy. [Kết quả C3 trên mask FOCUS]({report_link(focus_file)})",
        ]
    if args.donor_summary.is_file():
        lines.extend(donor_diagnostic(args.donor_summary))
    (out / "P1_PARETO.md").write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
