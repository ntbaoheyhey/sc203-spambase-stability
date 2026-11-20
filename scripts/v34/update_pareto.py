"""Render C1's DEV_FIT dashboard from the source-level intervals delivered by C3."""

import argparse
import csv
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
for w, arm in zip(WEIGHTS, PRACTICAL):
    LABELS[arm] = f"IAD thực dụng w={w/1000:g}"
for i, arm in enumerate(BLEND[1:-1], 1):
    LABELS[arm] = f"Blend α={i / 10:g}"
for i, arm in enumerate(ORACLE[1:], 1):
    LABELS[arm] = f"IAD oracle w={i / 4:g}"


def value(row, arm):
    if not row.get(arm + "_mean"):
        return None
    return tuple(float(row[arm + suffix]) for suffix in ("_mean", "_lo", "_hi"))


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
        and a not in ORACLE + PRACTICAL
        and a != "IAD_ORACLE_w0000"
    )


def plot(rows, n, path):
    fig, axes = plt.subplots(1, 2, figsize=(12.8, 5.7), sharex=True)
    families = [
        (BLEND, "#16726c", "o"),
        (ORACLE, "#b64c21", "D"),
        (["M1"], "#2a5391", "^"),
        (["Cv_FLOAT"], "#6e558b", "s"),
        (["DFT0_ORACLE"], "#454952", "P"),
        (["POST"], "#926d27", "v"),
        (PRACTICAL, "#0659a0", "D"),
        (["DFT0_SONIC"], "#6c5c50", "X"),
    ]
    family_labels = [
        "Blend X/S, α = 0…1",
        "IAD oracle, w = 0…1",
        "M1",
        "Cv(X)",
        "DFT0 oracle",
        "POST",
        "IAD thực dụng",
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
        ax.set_title(ylabel, loc="left", fontsize=13, weight="bold", pad=12)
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
    fig.subplots_adjust(left=0.074, right=0.98, top=0.80, bottom=0.25, wspace=0.27)
    fig.suptitle(
        f"Đường fidelity–quality trên cùng {n} nguồn",
        x=0.07,
        y=0.98,
        ha="left",
        fontsize=18,
        weight="bold",
    )
    fig.text(
        0.07,
        0.90,
        "Khoảng ngang và dọc là CI95 theo nguồn của từng tọa độ. Điểm oracle dùng latent sạch.",
        fontsize=10,
    )
    fig.legend(
        handles=handles,
        loc="lower center",
        bbox_to_anchor=(0.5, 0.066),
        ncol=min(6, len(handles)),
        frameon=False,
    )
    fig.text(
        0.07,
        0.026,
        "Điểm nằm cao hơn ở cùng PQ có fidelity lớn hơn. Các đường nối theo thứ tự hệ số đã chạy.",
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


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    parser.add_argument("--output", type=Path, default=Path("docs/v34"))
    parser.add_argument(
        "--paper-figure",
        type=Path,
        help="Export the verified four-source E2 curves in English.",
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
    plot(rows, n, out / fig_name)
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
    lines = [
        conclusion,
        "",
        "# P1 · Đường biên fidelity–quality",
        "",
        "Kết luận trên dùng nội suy các trung bình thăm dò. CSV của C3 cung cấp CI95 pointwise của từng tọa độ. CI cho **hiệu ở PQ khớp** cần dựng lại đường blend trong cùng lượt bootstrap theo nguồn. Độ phủ của phép ghép được trình bày riêng bên dưới. G1 chưa mở. DEV_FIT32 thuộc tập nhạc SonicMaster đã thấy trong huấn luyện.",
        "",
        f"![Hai đường fidelity tại cùng PQ, trên {n} nguồn]({fig_name})",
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
    for arm in arms:
        if int(full["mel_ssim"].get(arm + "_n") or 0) == 32:
            lines.append(
                f"| {LABELS.get(arm,arm)} | 32 | {format_cell(full['pq'],arm,32)} | {format_cell(full['mel_ssim'],arm,32)} | {format_cell(full['mmsnr'],arm,32)} |"
            )
    lines += [
        "",
        "Mỗi nguồn có cùng trọng số. Chỉ ghép tọa độ khi arm và nguồn trùng nhau. Ở lần giao đầu, hàng fidelity đủ 32 nguồn và hàng PQ của blend đủ bốn nguồn.",
        "",
        "Nguồn là CSV tổng hợp C3. Hình dùng nguyên mean và CI95 đã giao, không chạy lại bootstrap. [Bảng điểm và độ phủ](../../outputs/lanes/c3/devfit32_v34/arm_summary.csv) · [Bản giải thích của C3](../lanes/c3/DEV_FIT32_v34.md)",
    ]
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
                "[Kết quả C3 từ output gốc](../../outputs/lanes/c3/devfit32_v34/e2_matched_pq_k4.csv)",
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
            "Số draw thiếu giao được báo trên 10.000 draw theo nguồn. Giữ nguyên tất cả draw khi xét độ tin cậy. [Kết quả C3 trên mask FOCUS](../../outputs/lanes/c3/devfit32_v34/matched_pq.csv)",
        ]
    (out / "P1_PARETO.md").write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
