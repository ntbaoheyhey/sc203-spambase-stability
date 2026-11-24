"""Render C1's DEV_FIT dashboard from the source-level intervals delivered by C3."""

import argparse
import csv
import json
import math
import os
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

METRICS = ("pq", "mel_ssim", "mmsnr")
BLEND = ["S", *(f"BLEND_{i:02d}" for i in range(1, 10)), "X"]
MIDPOINTS = {f"BLEND_A{i:03d}": i / 100 for i in (5, 15, 25, 35, 45)}
BLEND_ALPHA = {arm: i / 10 for i, arm in enumerate(BLEND)} | MIDPOINTS
GATE_BLEND = sorted(BLEND_ALPHA, key=BLEND_ALPHA.__getitem__)
ORACLE = [
    "C_ORACLE_ROUNDTRIP",
    *(f"IAD_ORACLE_w{i:04d}" for i in (250, 500, 750, 1000)),
]
WEIGHTS = (0, 250, 500, 750, 1000)
PRACTICAL = [f"IAD_SONIC_w{w:04d}" for w in WEIGHTS]
IAD_S = [f"IAD_S_SONIC_w{w:04d}" for w in WEIGHTS]
PROMPT_VOCAL = [f"IAD_PLABELS_VSTEM_SONIC_w{w:04d}" for w in WEIGHTS]
SHUFFLE = [f"IAD_SHUFFLE_SONIC_w{w:04d}" for w in WEIGHTS]
XBAND_MATCHED = Path("v34_xband_source_sensitivity/cosine_at_matched_pq.csv")
STEMS_MATCHED = Path("v34_vocal_matched_controls/blend_grids_iads.csv")
STEMS_FULL = STEMS_MATCHED.with_name("blend_grids_iads_full17.csv")
SEPARATORS = {"htdemucs": "HTDemucs", "scnet_small": "SCNet-small", "melband_kj": "Mel-Band RoFormer"}
ABLATION_LABELS = {"IAD_PNULL_VSTEM_SONIC": "Bỏ nhãn, giữ stem", "IAD_PLABELS_VNULL_SONIC": "Bỏ stem, giữ nhãn"}
ABLATION_SLUGS = {"IAD_PNULL_VSTEM_SONIC": "no-prompt", "IAD_PLABELS_VNULL_SONIC": "no-vocal"}
FOCUS_TYPE_ERRORS = {"attr.dark.abs_error_after": "dark", "attr.xband.cosine_abs_error_after": "xband",
                     "attr.comp.abs_error_after": "comp", "attr.volume.abs_error_after": "volume"}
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
    (PROMPT_VOCAL, "H-C1"),
    (IAD_S, "IAD-S"),
    (SHUFFLE, "IAD-shuffle"),
]:
    for w, arm in zip(WEIGHTS, family):
        LABELS[arm] = f"{name} w={w/1000:g}"
for arm in GATE_BLEND[1:-1]:
    LABELS[arm] = f"Blend α={BLEND_ALPHA[arm]:g}"
for i, arm in enumerate(ORACLE[1:], 1):
    LABELS[arm] = f"IAD oracle w={i / 4:g}"


def report_link(path):
    report_dir = Path(__file__).resolve().parents[2] / "docs" / "v34"
    return os.path.relpath(path.resolve(), report_dir)


def optional_summary(path):
    if path is None or not path.is_file():
        return []
    with path.open(newline="") as stream:
        return list(csv.DictReader(stream))


def value(row, arm):
    cells = [row.get(arm + suffix) for suffix in ("_mean", "_lo", "_hi")]
    if not all(cells):
        return None
    return tuple(float(cell) for cell in cells)


def complete(rows, arm, n, pairs=None):
    expected_pairs = 7 * n if pairs is None else pairs
    return all(
        value(rows[k], arm) is not None
        and int(rows[k][arm + "_n"]) == n
        and int(rows[k][arm + "_pairs"]) == expected_pairs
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
    cell = f"{v[0]:.3f} [{v[1]:.3f}, {v[2]:.3f}]"
    pairs = int(row[arm + "_pairs"])
    if pairs != 7 * n:
        cell += f" ({pairs} cặp)"
    return cell


def controls(rows):
    arms = [key[:-5] for key in rows["pq"] if key.endswith("_mean")]
    return sorted(
        a
        for a in arms
        if a.startswith("IAD")
        and a not in ORACLE + PRACTICAL + IAD_S + SHUFFLE + PROMPT_VOCAL
        and a != "IAD_ORACLE_w0000"
    )


def add_prompt_vocal_curve(rows, release, point):
    """Add complete 32-track H-C1 scores from C3's round-two release to the original all-arms table."""
    if not point or not release.is_file():
        return False
    source = {r["metric"]: r for r in optional_summary(release) if r["cohort"] == "DEV_FIT32"}
    n, pairs, arm = int(point["n_sources"]), int(point["n_pairs"]), point["arm"]
    if (n, pairs) != (32, 224) or arm not in PROMPT_VOCAL or not all(m in source for m in METRICS):
        return False
    if not complete(source, arm, n):
        return False
    if not math.isclose(value(source["pq"], arm)[0], float(point["target_pq"]), rel_tol=0, abs_tol=1e-8):
        raise ValueError("The round-two curve and the frozen 32-track point have different PQ")
    for candidate in PROMPT_VOCAL:
        if not complete(source, candidate, n):
            continue
        for metric in (*METRICS, "visqol"):
            source_row = source.get(metric, {})
            if value(source_row, candidate) is None:
                continue
            if (int(source_row[candidate + "_n"]), int(source_row[candidate + "_pairs"])) != (n, pairs):
                continue
            target = rows.setdefault(metric, {"metric": metric, "cohort": "DEV_FIT32"})
            if (value(target, candidate) is not None and target.get(candidate + "_n") == str(n)
                    and target.get(candidate + "_pairs") == str(pairs)):
                continue
            for suffix in ("_mean", "_lo", "_hi", "_n", "_pairs"):
                target[candidate + suffix] = source_row[candidate + suffix]
    return True


def draw_panel(axes, rows, n, title, frozen_arm=None, *, pairs=None):
    blend = GATE_BLEND if any(complete(rows, arm, n, pairs) for arm in MIDPOINTS) else BLEND
    families = [
        (blend, "#16726c", "o"),
        (ORACLE, "#b64c21", "D"),
        (["M1"], "#2a5391", "^"),
        (["Cv_FLOAT"], "#6e558b", "s"),
        (["DFT0_ORACLE"], "#454952", "P"),
        (["POST"], "#926d27", "v"),
        (PRACTICAL, "#0659a0", "D"),
        (IAD_S, "#664499", "v"),
        (SHUFFLE, "#a13064", "X"),
        (["DFT0_SONIC"], "#6c5c50", "X"),
        (PROMPT_VOCAL, "#be441f", "s"),
    ]
    family_labels = [
        "S, X và blend theo α",
        "IAD oracle, w = 0…1",
        "M1",
        "Cv(X)",
        "DFT0 oracle",
        "POST",
        "E3 đúng X, w = 0…1",
        "IAD-S",
        "IAD-shuffle",
        "DFT0 thực dụng",
        "H-C1 theo w",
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
                if not complete(rows, arm, n, pairs):
                    coords.append((float("nan"), float("nan")))
                    continue
                x, xlo, xhi = value(rows["pq"], arm)
                y, ylo, yhi = value(rows[metric], arm)
                coords.append((x, y))
                ax.hlines(y, xlo, xhi, color=color, alpha=0.28, linewidth=1)
                ax.vlines(x, ylo, yhi, color=color, alpha=0.28, linewidth=1)
                if arm == frozen_arm:
                    ax.plot(x, y, "*", ms=12, mfc=color, mec="white", mew=.7, zorder=6)
                if n == 32 and arm == PRACTICAL[-1]:
                    ax.annotate("w=1", (x, y), xytext=(-12, 12), textcoords="offset points",
                                ha="right", color=color, fontsize=8)
                if n == 32 and arm == "DFT0_SONIC":
                    ax.annotate("DFT0", (x, y), xytext=(-9, -15), textcoords="offset points",
                                ha="right", color=color, fontsize=8)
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
                ls="--" if arms == PROMPT_VOCAL else "-",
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
            linestyle="--" if arms == PROMPT_VOCAL else ("-" if len(arms) > 1 else ""),
            label=label,
        )
        for (arms, color, marker), label in zip(families, family_labels)
        if any(complete(rows, a, n, pairs) for a in arms)
    ]
    return handles


def draw_blend_effects(axes, points, iads_range=None):
    for ax, metric, label in zip(axes, METRICS[1:], ("Mel-SSIM", "Multi-Mel-SNR (dB)")):
        ax.axhline(0, color="#555b60", lw=0.9, ls="--")
        for scope, name, color, marker in [
            ("DEV_FIT32", "DEV_FIT", "#165987", "o"),
            ("FOCUS_union", "FOCUS/vocal", "#a14622", "^"),
        ]:
            group = sorted((r for r in points if r["scope"] == scope and r["metric"] == metric),
                           key=lambda r: r["arm"])
            if not group:
                continue
            coverage = {(r["n_sources"], r["n_pairs"]) for r in group}
            population = "độ phủ theo w"
            if len(coverage) == 1:
                sources, pairs = coverage.pop()
                population = f"{sources} nguồn/{pairs} cặp"
            for i, row in enumerate(group):
                x, y = float(row["target_pq"]), float(row["mean_delta"])
                lo, hi = row["lo"] or row.get("conditional_lo"), row["hi"] or row.get("conditional_hi")
                if lo and hi:
                    ax.vlines(x, float(lo), float(hi), color=color, lw=1.25, alpha=0.8)
                    ax.plot([x, x], [float(lo), float(hi)], ls="none", marker="_", color=color)
                ax.plot(x, y, ls="none", marker=marker, color=color,
                        markerfacecolor="white" if int(row.get("undefined_draws") or 0) else color,
                        label=f"{name} · {population}" if i == 0 else None)
                if scope == "DEV_FIT32" and row["arm"] in (PRACTICAL[1], PRACTICAL[-1]):
                    ax.annotate(f"w={int(row['arm'][-4:])/1000:g}", (x, y), xytext=(5, 7),
                                textcoords="offset points", fontsize=8, color=color)
        if iads_range:
            domain = [float(iads_range[k]) for k in ("iads_min_pq", "iads_max_pq")]
            ax.plot(domain, [0.94, 0.94], transform=ax.get_xaxis_transform(), scaley=False,
                    color="#664499", lw=2.5, marker="|", ms=8,
                    label=f"Miền PQ trung bình IAD-S · {iads_range['n_sources']} nguồn/{iads_range['n_pairs']} cặp")
        ax.set_title(f"E3 trừ blend tại cùng PQ · {label}", loc="left", fontsize=11, weight="bold")
        ax.set_xlabel("Audiobox PQ của E3 trên các nguồn đủ lưới")
        ax.set_ylabel(f"Δ {label}")
        ax.spines[["top", "right"]].set_visible(False)
        ax.grid(axis="both", alpha=0.16)
    axes[0].legend(loc="lower left", bbox_to_anchor=(0, 0.09), fontsize=8,
                   facecolor="white", edgecolor="none", framealpha=0.96)


def draw_eq_effects(axes, comparisons):
    colors = {"S": "#165987", "X": "#b65324", "M1": "#674b93"}
    for ax, metric, label in zip(axes, METRICS[1:], ("Mel-SSIM", "Multi-Mel-SNR (dB)")):
        ax.axhline(0, color="#555b60", lw=0.8, ls="--")
        ax.axvline(0, color="#555b60", lw=0.8, ls="--")
        for ref, data in comparisons.items():
            pq, fidelity = data["pq"], data[metric]
            x, y = float(pq["mean"]), float(fidelity["mean"])
            color = colors[ref]
            ax.hlines(y, float(pq["lo"]), float(pq["hi"]), color=color, lw=1.4)
            ax.vlines(x, float(fidelity["lo"]), float(fidelity["hi"]), color=color, lw=1.4)
            ax.scatter(x, y, color=color, s=38, edgecolor="white", zorder=3,
                       label=f"EQ trừ {ref} · {pq['n_sources']} nguồn/{pq['n_pairs']} cặp")
        ax.set_title(f"DeepAFx-ST trên dark/xband · Δ {label}", loc="left", fontsize=11, weight="bold")
        ax.set_xlabel("Δ Audiobox PQ")
        ax.set_ylabel(f"Δ {label}")
        ax.grid(alpha=0.16)
        ax.spines[["top", "right"]].set_visible(False)
    axes[0].legend(loc="center right", fontsize=8, framealpha=0.95)


def draw_matched_subsets(axes, xband, stem_panels):
    error, recovery = axes
    r = xband[0]
    error.set_title(f"Xband · {r['n_sources']} nguồn, {r['n_pairs']} biến thể\nE3 trừ sai số IAD-S lớn nhất ở cùng PQ",
                    loc="left", fontsize=11, weight="bold")
    for r in xband:
        w = float(r["target_w"])
        if r["cosine_vs_max_control_conditional_lo"]:
            error.vlines(w, float(r["cosine_vs_max_control_conditional_lo"]),
                         float(r["cosine_vs_max_control_conditional_hi"]), color="#ad5136", lw=2)
        if r["delta_cosine_vs_max_control"]:
            error.scatter(w, float(r["delta_cosine_vs_max_control"]), color="#ad5136", zorder=3)
    error.set_xticks([float(r["target_w"]) for r in xband],
                     [f"{float(r['target_w']):g}\n{r['supported_draws']}/{r['draws']}" for r in xband])
    error.set_xlabel("w của E3 · lượt có giao / lượt lấy mẫu")
    error.set_ylabel("Δ sai số cosin (dương = xấu hơn)")
    error.text(0.02, 0.98, "Điểm = giao trên mẫu gốc\nĐoạn = CI95 trên các lượt có giao",
               transform=error.transAxes, va="top", fontsize=8)

    recovery.set_title("Stem giọng · E3 trừ blend 16 mức\nTại PQ bản phối của E3 w=0,25",
                       loc="left", fontsize=11, weight="bold")
    for path, stems in stem_panels.items():
        blend = [row for row in stems if row["blend_nodes"] == "16" and row["reference"] == "blend"
                 and row["recovery_gain"] and row["conditional_lo_recovery"] and row["conditional_hi_recovery"]]
        if not blend:
            continue
        offset, color, marker = (0.09, "#117c76", "o") if path == STEMS_FULL else (-0.09, "#617489", "s")
        positions = [list(SEPARATORS).index(row["model"]) + offset for row in blend]
        recovery.vlines(positions, [100 * float(row["conditional_lo_recovery"]) for row in blend],
                        [100 * float(row["conditional_hi_recovery"]) for row in blend], color=color, lw=2)
        panel = blend[0]
        recovery.scatter(positions, [100 * float(row["recovery_gain"]) for row in blend],
                         color=color, marker=marker, zorder=3,
                         label=f"{panel['n_sources']} nguồn/{panel['n_pairs']} cặp · PQ {float(panel['target_mix_pq']):.3f}")
    recovery.set_xticks(range(len(SEPARATORS)), [s.replace(" ", "\n") for s in SEPARATORS.values()])
    recovery.set_xlim(-0.45, len(SEPARATORS) - 0.55)
    recovery.set_ylabel("ΔR (điểm phần trăm)")
    recovery.legend(fontsize=8, loc="upper left", ncol=2, columnspacing=0.7, handletextpad=0.35)
    for ax in axes:
        ax.axhline(0, lw=0.8, color="#525252")
        ax.grid(axis="y", alpha=0.16)
        ax.spines[["top", "right"]].set_visible(False)


def plot(rows, n, full_rows, path, blend_points=(), focus_support=None, grid_name="lưới blend",
         iads_range=None, eq_comparisons=None, conditioning=None, e2_rows=None, *, xband=(), stems=(), frozen_arm=None):
    panels = [(rows, n, f"{'Panel ban đầu' if n == 4 else 'DEV_FIT32'} · {n} nguồn")]
    if n != 32 and all(complete(full_rows, arm, 32) for arm in ("S", "X")):
        panels.insert(0, (full_rows, 32, "DEV_FIT32 · 32 nguồn"))
    if n == 32 and e2_rows and all(complete(e2_rows, arm, 4) for arm in ("S", "X")):
        panels.append((e2_rows, 4, "Panel ban đầu · 4 nguồn"))

    two_cohorts = len(panels) == 2
    show_subsets = bool(xband and stems)
    extra_rows = int(bool(blend_points)) + int(bool(eq_comparisons)) + int(show_subsets)
    header_gap = 0.21 if conditioning else 0
    height = (8.4 if two_cohorts else 5.1) + 3.4 * extra_rows + header_gap
    fig, axes = plt.subplots(len(panels) + extra_rows, 2, squeeze=False, figsize=(12, height))
    handles = {}
    for i, (axis_row, (data, size, title)) in enumerate(zip(axes, panels)):
        for j, ax in enumerate(axis_row):
            if i or j:
                ax.sharex(axes[0, 0])
            if i:
                ax.sharey(axes[0, j])
        for handle in draw_panel(axis_row, data, size, title, frozen_arm):
            handles[handle.get_label()] = handle
        if size == 32 and conditioning:
            q = value(data["pq"], PRACTICAL[1])[0]
            for ax, metric in zip(axis_row, METRICS[1:]):
                e3 = value(data[metric], PRACTICAL[1])[0]
                control = e3 - float(conditioning[metric]["smaller_gap"])
                ax.plot([q, q], [control, e3], color="#252525", lw=1.2, zorder=5)
                ax.scatter(q, control, s=35, facecolor="white", edgecolor="#252525", zorder=6)
    if eq_comparisons:
        draw_eq_effects(axes[len(panels)], eq_comparisons)
    if show_subsets:
        draw_matched_subsets(axes[len(panels) + int(bool(eq_comparisons))], xband, stems)
    if blend_points:
        axes[-1, 1].sharex(axes[-1, 0])
        draw_blend_effects(axes[-1], blend_points, iads_range)

    fig.subplots_adjust(
        left=0.075,
        right=0.98,
        top=1 - (1.14 + header_gap) / height,
        bottom=1.58 / height if blend_points else 1.43 / height,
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
        0.985 - 0.52 / height,
        "Hai trục dùng cùng nguồn cho mỗi điểm tuyệt đối. Thanh sai số biểu thị CI95 theo nguồn.",
        fontsize=10,
    )
    if conditioning:
        fig.text(0.073, 0.985 - 0.73 / height,
                 "Trên 32 nguồn, đoạn đen nối E3 w=0,25 với đối chứng có fidelity cao hơn ở cùng PQ (IAD-S hoặc shuffle, vòng tròn rỗng).",
                 fontsize=9)
    fig.legend(
        handles=handles.values(),
        loc="lower center",
        bbox_to_anchor=(0.5, 0.46 / height),
        ncol=min(6, len(handles)),
        frameon=False,
    )
    note = ("Hàng cuối dùng hiệu E3 trừ blend. Điểm rỗng có lượt thiếu giao. CI95 tại đó chỉ dùng các lượt ghép được."
            if blend_points else "Đường nối theo thứ tự hệ số đã chấm. Tọa độ của bản sạch C có trong bảng.")
    if iads_range:
        note = ("Hàng cuối vẽ hiệu E3 trừ blend. Điểm rỗng có CI95 theo các lượt ghép được. "
                "Đoạn tím ở phía trên biểu thị miền PQ trung bình của IAD-S.")
    if focus_support:
        draws = f"{int(focus_support['grid_subset_draws']):,}".replace(",", ".")
        bracketed = f"{int(focus_support['grid_subset_endpoint_supported']):,}".replace(",", ".")
        note += (f"\nFOCUS/vocal, {grid_name}, w=0,25 ({focus_support['n_full_grid_sources']} nguồn, "
                 f"{focus_support['n_full_grid_pairs']} cặp). Trong {draws} lượt, "
                 f"{bracketed} lượt có PQ giữa S và X, {focus_support['grid_subset_interior_only']} lượt chỉ giao nhờ nội điểm.")
    fig.text(0.073, (0.08 if focus_support else 0.19) / height, note, fontsize=9, va="bottom")
    fig.savefig(path, dpi=165, facecolor="white")
    plt.close(fig)


def frozen_panel_frontiers(baseline_path, candidate_path, selection, operating_path, output):
    """Plot absolute summary coordinates on the original FOCUS and vocal mixture masks."""
    if not candidate_path.is_file():
        return []
    points = frozen_panel_points(operating_path, selection)
    labels = {"FOCUS_union": "FOCUS", "vocal_panel": "Bản phối có giọng"}
    panels = {scope: {metric: {} for metric in METRICS} for scope in labels}
    baseline_arms = set(GATE_BLEND + PRACTICAL + ["DFT0_SONIC"])
    for path, arms in ((baseline_path, baseline_arms), (candidate_path, set(PROMPT_VOCAL))):
        for r in optional_summary(path):
            scope, arm, metric = r["label"], r["arm"], r["metric"]
            if (scope not in panels or scope not in points or arm not in arms or metric not in METRICS
                    or r["stratum"] != "population" or r["reference"] != "ABSOLUTE"):
                continue
            ref = points[scope]
            if (r["n"], r["n_pairs"], r["eligible_sources"], r["eligible_pairs"]) != (
                    ref["n_sources"], ref["n_pairs"], ref["n_sources"], ref["n_pairs"]):
                continue
            row = panels[scope][metric]
            if arm + "_mean" in row:
                raise ValueError(f"Duplicate absolute coordinate for {scope}, {arm}, {metric}")
            if all(r.get(k) for k in ("mean", "lo", "hi")):
                mean, low, high = (float(r[k]) for k in ("mean", "lo", "hi"))
                if not all(math.isfinite(v) for v in (mean, low, high)) or low > high:
                    raise ValueError(f"Invalid absolute interval for {scope}, {arm}, {metric}")
                row.update({arm + "_" + k: r[k] for k in ("mean", "lo", "hi", "n")})
                row[arm + "_pairs"] = r["n_pairs"]

    frozen = selection["selected_arm"]
    available, table = [], []
    for scope, rows in panels.items():
        point = points.get(scope)
        if not point:
            continue
        n, pairs = int(point["n_sources"]), int(point["n_pairs"])
        if not all(complete(rows, arm, n, pairs) for arm in PROMPT_VOCAL + GATE_BLEND):
            continue
        if not math.isclose(value(rows["pq"], frozen)[0], float(point["target_pq"]), rel_tol=0, abs_tol=1e-8):
            raise ValueError(f"The absolute and matched H-C1 panel PQ disagree on {scope}")
        available.append(scope)
        for w, arm in zip(WEIGHTS, PROMPT_VOCAL):
            cells = [f"{m:.5f} [{lo:.5f}, {hi:.5f}]" for m, lo, hi in (value(rows[k], arm) for k in METRICS)]
            table.append(f"| {labels[scope]} ({n}/{pairs}) | {w / 1000:g} | " + " | ".join(cells) + " |")
    if not available:
        return []

    figure = "P1_FOCUS_VOCAL_PARETO.png"
    fig, axes = plt.subplots(len(available), 2, figsize=(10, 3.35 * len(available) + .8), squeeze=False, sharex="row")
    legend = {}
    for axis_row, scope in zip(axes, available):
        point, rows = points[scope], panels[scope]
        n, pairs = int(point["n_sources"]), int(point["n_pairs"])
        title = f"{labels[scope]} ({n}/{pairs})"
        for handle in draw_panel(axis_row, rows, n, title, frozen, pairs=pairs):
            legend[handle.get_label()] = handle
        pq = float(point["target_pq"])
        for ax, metric in zip(axis_row, METRICS[1:]):
            score = value(rows[metric], frozen)[0]
            matched = score - float(point["blend_" + metric])
            ax.plot([pq, pq], [score, matched], color="#283342", lw=1.25, zorder=5)
            ax.plot(pq, matched, "o", mfc="white", mec="#16726c", ms=7, zorder=6)
    fig.subplots_adjust(left=.09, right=.98, bottom=.13, top=.90, wspace=.24, hspace=.48)
    fig.suptitle("Đường PQ–fidelity của H-C1 trên hai panel phát triển", x=.09, y=.98, ha="left", fontsize=15, weight="bold")
    fig.legend(handles=legend.values(), loc="lower center", ncol=len(legend), frameon=False)
    fig.savefig(output / figure, dpi=155)
    plt.close(fig)
    return ["", "### Đường PQ–fidelity của H-C1 trên FOCUS và bản phối có giọng", "",
            "Mỗi đường nối các mức theo thứ tự hệ số đã chấm. Ngôi sao là H-C1 ở w đã khóa, vòng tròn rỗng là "
            "blend tại cùng PQ trên chính panel đó. Các thanh ngang và dọc là CI95 riêng của tọa độ tuyệt đối. "
            "CI95 của hiệu ghép lấy trực tiếp từ các lượt có giao ở bảng so sánh điểm khóa.", "",
            f"![PQ và hai fidelity của H-C1, E3, blend và DFT0 trên các panel cùng nguồn và biến thể]({figure})", "",
            "| Panel (bài/cặp) | w H-C1 | Audiobox PQ [CI95] | Mel-SSIM [CI95] | Multi-Mel-SNR, dB [CI95] |",
            "|---|---:|---:|---:|---:|", *table, "",
            f"[Tọa độ của C3 cho C1-156]({report_link(candidate_path)}) · "
            f"[Các đối chứng trên cùng mask]({report_link(baseline_path)}) · [Hiệu ghép của điểm khóa]({report_link(operating_path)})"]


def plot_paper_frozen_blend(path, selection, output):
    """Plot paired, PQ-matched whole-mix effects from the independent frozen-point analysis."""
    if not selection:
        raise ValueError("A frozen candidate is required for the manuscript figure")
    points = frozen_panel_points(path, selection)
    panels = (("FOCUS_union", "FOCUS", selection["n_sources"], selection["n_pairs"]),
              ("DEV_FIT32", "All", 32, 224), ("vocal_panel", "Vocal mixes", 17, 119))
    ticks, effects = [], []
    for scope, label, n, pairs in panels:
        row = points.get(scope)
        if (not row or row["status"] != "SUPPORTED" or row["seed"] != str(selection["seed"])
                or (int(row["n_sources"]), int(row["n_pairs"])) != (n, pairs)
                or float(row["weight"]) != selection["selected_w"]):
            raise ValueError(f"Missing verified matched-blend result for the frozen point on {scope}")
        matches, missing, draws = (int(row[k]) for k in ("supported_draws", "missing_crossings", "draws"))
        if matches <= 0 or missing < 0 or matches + missing != draws or draws != selection["draws"]:
            raise ValueError(f"Invalid matched-blend draw counts on {scope}")
        ticks.append(f"{label} ({n})\n{matches:,} matches")
        measurements = []
        for metric in ("blend_mel_ssim", "blend_mmsnr"):
            mean, low, high = (float(row[metric + suffix]) for suffix in ("", "_conditional_lo", "_conditional_hi"))
            if not all(math.isfinite(x) for x in (mean, low, high)) or low > high:
                raise ValueError(f"Invalid conditional interval for {metric} on {scope}")
            measurements.append((mean, low, high))
        effects.append(measurements)

    with plt.rc_context({"font.family": "DejaVu Sans", "font.size": 7, "pdf.fonttype": 42}):
        fig, axes = plt.subplots(1, 2, figsize=(3.45, 1.42), sharey=True)
        for j, (ax, title) in enumerate(zip(axes, ("ΔMel-SSIM", "ΔMulti-Mel-SNR (dB)"))):
            ax.axvline(0, ls="--", color="0.55", lw=.7, zorder=0)
            for i, measurements in enumerate(effects):
                mean, low, high = measurements[j]
                color = "#00645f" if i == 0 else "#414c58"
                ax.hlines(i, low, high, color=color, lw=1.5)
                ax.plot(mean, i, "D" if i == 0 else "o", color=color, ms=3.5)
            ax.set_xlabel(title, fontsize=7)
            ax.set_yticks(range(len(ticks)), ticks)
            ax.tick_params(axis="y", length=0, labelsize=6.3)
            ax.tick_params(axis="x", labelsize=6.2, length=2, width=.5)
            ax.locator_params(axis="x", nbins=3)
            ax.spines[["left", "top", "right"]].set_visible(False)
            ax.spines["bottom"].set_linewidth(.5)
            ax.margins(x=.08)
        axes[0].set_ylim(len(ticks) - .53, -.53)
        fig.subplots_adjust(left=.267, right=.98, top=.98, bottom=.28, wspace=.38)
        metadata = {"CreationDate": None, "ModDate": None} if output.suffix.lower() == ".pdf" else {}
        fig.savefig(output, metadata=metadata)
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


def practical_comparisons(path, paired):
    """Report C3's paired E3 estimates and the support for each quality match."""
    scopes = {"DEV_FIT32": "DEV_FIT32", "FOCUS_union": "FOCUS/vocal"}
    references = {
        "BLEND_AT_MATCHED_PQ": "Blend, PQ khớp",
        "IAD_S_AT_MATCHED_PQ": "IAD-S, PQ khớp",
        "DFT0_SONIC": "DFT0 thực dụng",
        "S": "S",
        "M1": "M1",
        **{a: f"IAD-S, w={w/1000:g}" for a, w in zip(IAD_S, WEIGHTS)},
    }
    metrics = {
        "mel_ssim": "Mel-SSIM",
        "mmsnr": "Multi-Mel-SNR (dB)",
        "pq": "Audiobox PQ",
    }
    rows = [
        r for r in paired if r.get("scope") in scopes and r.get("arm") in PRACTICAL
        and r.get("reference") in references and r.get("metric") in metrics
    ]
    if not rows:
        return []
    lines = [
        "",
        "## Hiệu ghép theo nguồn của E3 dùng đúng X",
        "",
        "Hiệu là E3 trừ hệ so sánh. C3 ghép lại PQ trong mỗi lượt bootstrap cho blend và IAD-S. "
        "S, M1, DFT0 và IAD-S ở w ghi cụ thể được so trực tiếp trên các cặp đã chấm. Độ phủ ghi số nguồn và số cặp có kết quả trên số dự kiến của từng quần thể.",
        "",
        "| Quần thể | w | Hệ so sánh | Metric | Nguồn · cặp | Hiệu [CI95] | CI95 trên lượt có giao | Lượt thiếu giao / tổng |",
        "|---|---:|---|---|---:|---|---|---:|",
    ]
    for row in rows:
        matched = row["reference"] in ("BLEND_AT_MATCHED_PQ", "IAD_S_AT_MATCHED_PQ")
        missing_cell = row.get("undefined_draws")
        missing = int(missing_cell) if missing_cell else None
        draws = int(row.get("draws") or 0)
        point = row["mean_delta"]
        ci = "[—]"
        conditional = "—"
        if row["lo"] and row["hi"] and (not matched or (point and missing == 0)):
            ci = f"[{float(row['lo']):+.4f}, {float(row['hi']):+.4f}]"
        if (
            matched
            and missing
            and row.get("conditional_lo")
            and row.get("conditional_hi")
        ):
            conditional = f"[{float(row['conditional_lo']):+.4f}, {float(row['conditional_hi']):+.4f}]"
        estimate = "Ngoài miền PQ" if row.get("status") == "OUTSIDE_SUPPORT" else "—"
        if point:
            estimate = f"{float(point):+.4f} {ci}"
        missing_label = f"{missing} / {draws}" if matched and draws and missing is not None else "—"
        strength = int(row["arm"][-4:]) / 1000
        lines.append(
            f"| {scopes[row['scope']]} | {strength:g} | {references[row['reference']]} | {metrics[row['metric']]} "
            f"| {row['n_sources']}/{row['target_sources']} · {row['n_pairs']}/{row['target_pairs']} "
            f"| {estimate} | {conditional} | {missing_label} |"
        )
    lines.extend(
        (
            "",
            "CI95 trên lượt có giao chỉ mô tả phần bootstrap còn ghép được khi thiếu giao. "
            "Số lượt thiếu giao chỉ áp dụng cho phép ghép PQ. "
            f"[Hiệu ghép, độ phủ và miền PQ của C3]({report_link(path)})",
        )
    )
    if any(r["reference"] == "IAD_S_AT_MATCHED_PQ" and r["mean_delta"] for r in rows):
        lines.extend((
            "",
            "Khi tắt adapter, E3 và IAD-S cho cùng PCM ở cùng w=0. "
            "Một đoạn khác trên đường IAD-S có thể đạt cùng PQ với fidelity cao hơn. "
            "Phép ghép chọn giá trị cao nhất cho từng metric trong các đoạn có giao.",
        ))
    return lines


def blend_design_results(directory, focus_curves=None):
    """Show C2's separated extension cohort and its full-cohort fixed-alpha diagnostic."""
    extension = directory / "extension_matched_pq.csv"
    regions = directory / "alpha_intervals.csv"
    if not extension.is_file() or not regions.is_file():
        return []
    with extension.open(newline="") as src:
        matched = [row for row in csv.DictReader(src) if float(row["e3_w"]) == 0.25 and row["delta"]]
    with regions.open(newline="") as src:
        intervals = [row for row in csv.DictReader(src) if float(row["e3_w"]) == 0.25 and row["interval"]]
    focus_regions = focus_curves / "alpha_intervals.csv" if focus_curves else None
    if focus_regions and focus_regions.is_file():
        with focus_regions.open(newline="") as src:
            updated = [r for r in csv.DictReader(src) if r["scope"] == "FOCUS_union"
                       and float(r["e3_w"]) == 0.25 and r["interval"]]
        if updated:
            intervals = [r for r in intervals if r["scope"] != "FOCUS_union"] + updated
    if not matched or not intervals:
        return []
    lines = [
        "", "## Blend ở w=0,25 trên các nguồn bổ sung và miền α trên toàn panel", "",
        "C2-117 xét riêng các nguồn đã đủ lưới trong nhóm 28 nguồn bổ sung. "
        "Bốn nguồn E2 ban đầu có kết quả riêng ở trên. Khoảng của hiệu ghép PQ có điều kiện khi thiếu lượt giao.", "",
        "| Metric | Nguồn / cặp bổ sung | PQ đích | Hiệu E3 trừ blend [CI95] | Có giao / tổng | Thiếu giao |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    names = {"mel_ssim": "Mel-SSIM", "mmsnr": "Multi-Mel-SNR (dB)"}
    for r in matched:
        if r["metric"] in names:
            lo, hi = r["lo"] or r["conditional_lo"], r["hi"] or r["conditional_hi"]
            ci = f"[{float(lo):+.5f}, {float(hi):+.5f}]" if lo and hi else "[—]"
            lines.append(f"| {names[r['metric']]} | {r['n_sources']} / {r['n_pairs']} | {float(r['target_pq']):.5f} "
                         f"| {float(r['delta']):+.5f} {ci} | {r['supported_draws']} / {r['draws']} | {r['missing_draws']} |")
    lines.extend((
        "", f"[Hiệu và độ phủ trên các nguồn bổ sung]({report_link(extension)})", "",
        "Trên đường fidelity trung bình của toàn panel, C2 tính miền α mà cả Mel-SSIM và Multi-Mel-SNR "
        "của E3 đều cao hơn blend. Để hai hiệu điểm dương ở PQ khớp, cần có giao và mọi giao điểm PQ "
        "trên cùng panel đều phải thuộc miền này.", "",
        "| Panel | Nguồn / cặp | Miền α theo fidelity | CI95 cho biên mất ưu thế đầu tiên |",
        "|---|---:|---|---|",
    ))
    for r in intervals:
        lower = "≤" if r["start_included"] == "True" else "<"
        upper = "≤" if r["end_included"] == "True" else "<"
        bounds = f"{float(r['alpha_start']):g} {lower} α {upper} {float(r['alpha_end']):.5f}"
        ci = (f"[{float(r['first_loss_lo']):.5f}, {float(r['first_loss_hi']):.5f}]"
              if r["first_loss_lo"] and r["first_loss_hi"] else "—")
        name = "FOCUS/vocal" if r["scope"] == "FOCUS_union" else r["scope"]
        lines.append(f"| {name} | {r['n_sources']} / {r['n_pairs']} | {bounds} | {ci} |")
    lines.extend(("", f"[Miền α của C2 trên từng panel]({report_link(regions)})"))
    if focus_regions and focus_regions.is_file():
        lines[-1] += f" · [Biên và CI95 từ các nguồn đã áp mask FOCUS]({report_link(focus_regions)})"
    return lines


def same_blend_sample(row, paired, blend_draws):
    return (paired is not None and bool(row.get("target_pq")) and bool(paired.get("target_pq"))
            and all(row[k] == paired[k] for k in ("n_sources", "n_pairs", "draws", "seed"))
            and math.isclose(float(row["target_pq"]), float(paired["target_pq"]), abs_tol=1e-8)
            and blend_draws == int(paired["supported_draws"]))


def common_pq_results(path, blend_points, grid_nodes):
    """Show C2's two-control diagnostic only alongside the corresponding matched-blend release."""
    if not path.is_file():
        return [], None
    comparisons = {(int(r["arm"][-4:]) / 1000, r["metric"]): r for r in blend_points
                   if r["scope"] == "DEV_FIT32" and r["arm"] in PRACTICAL}
    by_strength = {}
    with path.open(newline="") as src:
        for row in csv.DictReader(src):
            strength = float(row["e3_w"])
            metric = row["metric"]
            paired = comparisons.get((strength, metric))
            blend_draws = int(row["both_supported"]) + int(row["blend_only"])
            if int(row["blend_nodes"]) != grid_nodes or not same_blend_sample(row, paired, blend_draws):
                return [], None
            by_strength.setdefault(strength, {})[metric] = row
    if not by_strength or any(set(metrics) != set(METRICS[1:]) for metrics in by_strength.values()):
        return [], None
    lines = [
        "", "## Blend và IAD-S tại PQ của E3 trên cùng nguồn", "",
        f"C2 dùng lưới blend {grid_nodes} mức và năm mức w của IAD-S. "
        "Mỗi lượt bootstrap lấy cùng nguồn và biến thể cho E3 và hai đối chứng. "
        "Bốn cột số lượt từ “Cả hai” đến “Thiếu cả hai” cộng lại thành tổng. "
        "Cột cuối đếm các lượt E3 cao hơn cả hai đối chứng trên cả Mel-SSIM và Multi-Mel-SNR.", "",
        "| w | Nguồn / cặp | PQ E3 | Hai đường khớp ở PQ trung bình | Cả hai / tổng | Chỉ blend | Chỉ IAD-S | Thiếu cả hai | Bốn hiệu dương / số lượt khớp cả hai |",
        "|---:|---:|---:|---|---:|---:|---:|---:|---:|",
    ]
    for w, metrics in sorted(by_strength.items()):
        row = metrics["mel_ssim"]
        point = "Có" if row["point_supported_by_both"] == "True" else "Không"
        both = row["both_supported"]
        positive = f"{row['both_fidelities_positive']} / {both}" if int(both) else "—"
        lines.append(f"| {w:g} | {row['n_sources']} / {row['n_pairs']} | {float(row['target_pq']):.5f} | {point} "
                     f"| {both} / {row['draws']} | {row['blend_only']} | {row['iads_only']} | {row['neither']} | {positive} |")
    focus = by_strength.get(0.25, {})
    mel, snr = focus.get("mel_ssim"), focus.get("mmsnr")
    if mel and snr:
        lines.extend(("", f"Ở w=0,25, PQ đích là {float(mel['target_pq']):.5f}. "
                      f"Miền PQ của đường IAD-S trung bình trên cùng {mel['n_sources']} nguồn là "
                      f"[{float(mel['iads_min_pq']):.5f}, {float(mel['iads_max_pq']):.5f}]."))
        if all(r["conditional_lo"] and r["conditional_hi"] for r in (mel, snr)):
            lines.append(f"Trong {mel['both_supported']}/{mel['draws']} lượt ghép được cả hai, "
                         "với mỗi metric C2 lấy hiệu nhỏ hơn giữa E3 trừ blend và E3 trừ IAD-S. "
                         f"CI95 mô tả có điều kiện là [{float(mel['conditional_lo']):+.5f}, {float(mel['conditional_hi']):+.5f}] "
                         f"Mel-SSIM và [{float(snr['conditional_lo']):+.5f}, {float(snr['conditional_hi']):+.5f}] dB Multi-Mel-SNR.")
    lines.extend(("", f"[Miền PQ, nghiệm trên đường trung bình và số lượt của C2]({report_link(path)})"))
    return lines, mel


def matched_estimate(row, point_field, matched_count):
    point = f"{float(row[point_field]):+.5f}" if row[point_field] else "—"
    if row["lo"] and row["hi"]:
        return point, f"[{float(row['lo']):+.5f}, {float(row['hi']):+.5f}]", f"Toàn bộ · {row['draws']}"
    if row.get("conditional_lo") and row.get("conditional_hi"):
        ci = f"[{float(row['conditional_lo']):+.5f}, {float(row['conditional_hi']):+.5f}]"
        return point, ci, f"Có điều kiện · {row[matched_count]}/{row['draws']}"
    return point, "—", "—"


def focus_eq_results(folder):
    summary = folder / "focus_eq_summary.csv"
    if not summary.is_file():
        return [], {}
    with summary.open(newline="") as src:
        rows = list(csv.DictReader(src))
    fad = folder / "focus_eq_fad.csv"
    if fad.is_file():
        with fad.open(newline="") as src:
            rows.extend(csv.DictReader(src))
    labels = {"pq": "Audiobox PQ", "mel_ssim": "Mel-SSIM", "mmsnr": "Multi-Mel-SNR (dB)", "lsd": "LSD",
              "kl": "KL thô", "visqol": "ViSQOL", "FAD_CLAP": "FAD-CLAP",
              "attr.dark.abs_error_after": "Sai số dark", "attr.xband.cosine_abs_error_after": "Sai số cosin xband"}
    refs = {"absolute": "Điểm EQ", "S": "EQ trừ S", "X": "EQ trừ X", "M1": "EQ trừ M1",
            "BLEND_AT_MATCHED_PQ": "EQ trừ blend ở PQ khớp"}
    lines = ["", "## Đối chứng EQ DeepAFx-ST trên dark và xband đơn lỗi", "",
             "Mỗi nguồn có trọng số bằng nhau sau khi chọn biến thể đơn lỗi. Bảng ghi số nguồn và số cặp có "
             "điểm trên số dự kiến của từng nhóm. Hình vẽ các hiệu trực tiếp khi PQ và cả hai fidelity đều đủ "
             "trên toàn panel dark/xband. Các đoạn quanh điểm là CI95 ghép theo nguồn.", "",
             "| Nhóm | Phép đo | Metric | Nguồn · cặp | Điểm hoặc hiệu | CI95 | Lượt dùng cho CI95 |",
             "|---|---|---|---:|---:|---|---|"]
    direct = {}
    for row in rows:
        scope, ref, metric = row["scope"], row["reference"], row["metric"]
        if ref not in refs or metric not in labels:
            continue
        if scope != "dark_xband" and ref != "BLEND_AT_MATCHED_PQ" and not (ref == "S" and metric.startswith("attr.")):
            continue
        name = "dark/xband" if scope == "dark_xband" else scope
        coverage = f"{row['n_sources']}/{row['target_sources']} · {row['n_pairs']}/{row['target_pairs']}"
        measure = refs[ref] if ref != "BLEND_AT_MATCHED_PQ" else f"{refs[ref]} ({row['grid_points']} mức)"
        point, ci, basis = matched_estimate(row, "mean", "supported_draws")
        lines.append(f"| {name} | {measure} | {labels[metric]} | {coverage} | {point} | {ci} | {basis} |")
        if (scope == "dark_xband" and ref in ("S", "X", "M1") and metric in METRICS and row["mean"]
                and row["lo"] and row["hi"] and row["n_sources"] == row["target_sources"]
                and row["n_pairs"] == row["target_pairs"]):
            direct.setdefault(ref, {})[metric] = row
    lines.extend(("", f"[Điểm, hiệu ghép và miền PQ của EQ]({report_link(summary)})"))
    if fad.is_file():
        lines[-1] += f" · [FAD-CLAP trên đúng nguồn]({report_link(fad)})"
    return lines, {ref: data for ref, data in direct.items() if all(k in data for k in METRICS)}


def c3_joint_controls(path, blend_points):
    """Display C3's per-grid shared-support counts and the less favorable of the two contrasts."""
    with path.open(newline="") as src:
        rows = [r for r in csv.DictReader(src) if r["scope"] in ("DEV_FIT32", "FOCUS_union")
                and r["arm"] in PRACTICAL and r["metric"] in METRICS[1:]]
    if not rows:
        return [], None
    counts, effects = [], []
    iads_range = None
    for row in rows:
        scope = "FOCUS/vocal" if row["scope"] == "FOCUS_union" else row["scope"]
        w = int(row["arm"][-4:]) / 1000
        sample = f"{row['n_sources']}/{row['target_sources']} · {row['n_pairs']}/{row['target_pairs']}"
        prefix = f"| {scope} | {row['grid_points']} | {w:g} | {sample}"
        pq = f"{float(row['target_pq']):.5f}" if row["target_pq"] else "—"
        matched = {"SUPPORTED": "Có", "OUTSIDE_JOINT_SUPPORT": "Ngoài miền chung", "MISSING": "—"}[row["point_status"]]
        support = (f"{prefix} | {pq} | {matched} | {row['both']} / {row['draws']} | "
                   f"{row['blend_only']} | {row['iad_s_only']} | {row['neither']} |")
        if support not in counts:
            counts.append(support)
        point, ci, basis = matched_estimate(row, "mean_delta", "both")
        label = "Mel-SSIM" if row["metric"] == "mel_ssim" else "Multi-Mel-SNR (dB)"
        effects.append(f"{prefix} | {label} | {point} | {ci} | {basis} |")
        if row["scope"] == "DEV_FIT32" and w == 0.25 and row["metric"] == "mel_ssim":
            paired = next((p for p in blend_points if p["scope"] == row["scope"] and p["arm"] == row["arm"]
                           and p["metric"] == row["metric"] and p.get("grid_points") == row["grid_points"]), None)
            if (row["iad_s_pq_min"] and row["iad_s_pq_max"]
                    and same_blend_sample(row, paired, int(row["both"]) + int(row["blend_only"]))):
                iads_range = dict(n_sources=row["n_sources"], n_pairs=row["n_pairs"],
                                  iads_min_pq=row["iad_s_pq_min"], iads_max_pq=row["iad_s_pq_max"])
    lines = [
        "", "## E3 so với blend và IAD-S trên cùng lượt lấy mẫu nguồn", "",
        "C3 khớp hai đường với cùng PQ đích trên các nguồn và biến thể đủ điểm. Độ phủ ghi số nguồn và "
        "số cặp đã dùng trên số dự kiến. Bốn nhóm lượt giao cộng thành tổng số lượt của hàng.", "",
        "| Panel | Mức α | w | Nguồn · cặp | PQ E3 | Giao trên cả hai đường trung bình | Cả hai / tổng | Chỉ blend | Chỉ IAD-S | Thiếu cả hai |",
        "|---|---:|---:|---:|---:|---|---:|---:|---:|---:|", *counts, "",
        "Mỗi hiệu là E3 trừ fidelity cao nhất của hai đối chứng tại các nghiệm khớp PQ cho metric đó. "
        "Dấu gạch ở cột hiệu biểu thị thiếu ước lượng điểm. CI95 có điều kiện dùng riêng các lượt có cả hai nghiệm.", "",
        "| Panel | Mức α | w | Nguồn · cặp | Metric | Hiệu | CI95 | Lượt dùng cho CI95 |",
        "|---|---:|---:|---:|---|---:|---|---|", *effects, "",
        f"[Hiệu và số lượt từ C3]({report_link(path)})",
    ]
    roots = path.with_name("e3_joint_control_crossings.csv")
    if roots.is_file():
        lines[-1] += f" · [Nghiệm α và w trên các đường trung bình]({report_link(roots)})"
    return lines, iads_range


def joint_support_bounds(path, focus_path=None):
    """Read the full-panel bounds that use IAD-S and the two blend endpoints."""
    if not path.is_file():
        return []
    with path.open(newline="") as src:
        rows = list(csv.DictReader(src))
    paired_focus = False
    if focus_path and focus_path.is_file():
        with focus_path.open(newline="") as src:
            updated = [r for r in csv.DictReader(src) if r["scope"] == "FOCUS_union"
                       and r["bound_basis"] == "PAIRED_SOURCE_DRAWS"]
        if updated:
            fields = ("scope", "arm", "n_sources", "n_pairs", "draws", "seed")
            replacements = {tuple(r[k] for k in fields): r for r in updated}
            target_keys = {tuple(r[k] for k in fields) for r in rows if r["scope"] == "FOCUS_union"}
            paired_focus = bool(target_keys) and replacements.keys() >= target_keys
            if paired_focus:
                rows = [replacements.get(tuple(r[k] for k in fields), r) for r in rows]
    if not rows:
        return []
    statuses = {"JOINT_CROSSING_GUARANTEED": "Có", "OUTSIDE_IADS": "Ngoài IAD-S",
                "INTERIOR_PQ_NEEDED": "Cần PQ nội điểm"}
    lines = [
        "", "### Cận số lượt khớp blend và IAD-S khi chỉ dùng hai đầu S/X", "",
        "Nếu PQ đích nằm giữa S và X, đường blend liên tục theo α phải đạt PQ đó. "
        "Lập luận áp dụng cho cả lưới 11 và 16 mức. Cận trên là số lượt có giao với IAD-S. "
        "Cận dưới trên DEV_FIT32 đếm trực tiếp các lượt vừa được S/X kẹp vừa có giao IAD-S. "
        + ("C2-122 cũng đã đếm trực tiếp trên các nguồn và biến thể FOCUS/vocal trong cùng lượt. "
           if paired_focus else "Trên FOCUS/vocal, cận từ hai số biên bằng tổng hai số trừ tổng số lượt, lấy tối thiểu bằng 0. ")
        + "Hai cận mô tả số lượt có thể ghép. CI95 của hiệu fidelity cần điểm tại các nghiệm blend.", "",
        "| Panel | w | Nguồn / cặp | PQ E3 | Cả hai đạt PQ trung bình | S/X kẹp | IAD-S có giao | Cận số lượt ghép cả hai | Tổng lượt |",
        "|---|---:|---:|---:|---|---:|---:|---:|---:|",
    ]
    for row in rows:
        scope = "FOCUS/vocal" if row["scope"] == "FOCUS_union" else row["scope"]
        lines.append(f"| {scope} | {float(row['e3_w']):g} | {row['n_sources']} / {row['n_pairs']} "
                     f"| {float(row['target_pq']):.5f} | {statuses[row['point_status']]} | {row['s_x_bracketed']} "
                     f"| {row['iads_supported']} | {row['joint_lower']}–{row['joint_upper']} | {row['draws']} |")
    lines.extend(("", f"[Điểm hai đầu, miền PQ IAD-S và căn cứ của từng cận]({report_link(path)})"))
    if paired_focus:
        lines[-1] += f" · [Cận FOCUS từ các lượt chung của C2-122]({report_link(focus_path)})"
    return lines


def vocal_mix_controls(directory, grid=None):
    """Keep whole-mix fidelity on vocal sources separate from separator-based vocal endpoints."""
    tables = {}
    for name in ("iads_matched", "support_bounds", "matched_controls", "exact_support"):
        path = directory / f"{name}.csv"
        if not path.is_file():
            return []
        with path.open(newline="") as src:
            tables[name] = [r for r in csv.DictReader(src) if r["scope"] == "vocal_panel"]
    bounds = {(r["e3_w"], r["n_sources"], r["n_pairs"]): r for r in tables["support_bounds"]}
    lines = [
        "", "## Fidelity của bản phối trên các nguồn có giọng", "",
        "Các hiệu dưới đây đo trên cả bản phối của những nguồn mang nhãn có giọng. "
        "C3 đo riêng khoảng cách trên stem giọng bằng từng separator. "
        "Cột cuối dùng hai đầu S/X và miền IAD-S để giới hạn số lượt có thể khớp cả hai đường.", "",
        "| w E3 | Nguồn / cặp | PQ E3 | Metric | E3 trừ IAD-S | CI95 | Lượt dùng cho CI95 | Cận khớp cả hai / tổng |",
        "|---:|---:|---:|---|---:|---|---|---:|",
    ]
    for row in tables["iads_matched"]:
        bound = bounds.get((row["e3_w"], row["n_sources"], row["n_pairs"]))
        bound_cell = f"{bound['joint_lower']}–{bound['joint_upper']} / {bound['draws']}" if bound else "—"
        point, ci, basis = matched_estimate(row, "delta", "supported_draws")
        label = "Mel-SSIM" if row["metric"] == "mel_ssim" else "Multi-Mel-SNR (dB)"
        lines.append(f"| {float(row['e3_w']):g} | {row['n_sources']} / {row['n_pairs']} | "
                     f"{float(row['target_pq']):.5f} | {label} | {point} | {ci} | {basis} | {bound_cell} |")
    sampled = {(r["e3_w"], r["n_sources"], r["n_pairs"], r["blend_nodes"]): r
               for r in tables["matched_controls"] if r["metric"] == "mel_ssim"}
    lines.extend(("", "Trên các nguồn có đủ điểm nội bộ của blend, C2 đã đếm giao chung trong mẫu bootstrap "
                  "và duyệt mọi dãy lấy nguồn có thứ tự. Một cách phân bổ số lần xuất hiện của từng nguồn "
                  "có thể ứng với nhiều dãy. Hai cột cuối có mẫu số riêng.", "",
                  "| w E3 | Mức α | Nguồn / cặp | Khớp cả hai / lượt bootstrap | Dãy có giao / mọi dãy | Cách phân bổ có giao / tổng |",
                  "|---:|---:|---:|---:|---:|---:|"))
    for row in tables["exact_support"]:
        sample = sampled.get((row["e3_w"], row["n_sources"], row["n_pairs"], row["grid_points"]))
        count = f"{sample['both_supported']} / {sample['draws']}" if sample else "—"
        lines.append(f"| {float(row['e3_w']):g} | {row['grid_points']} | {row['n_sources']} / {row['n_pairs']} "
                     f"| {count} | {row['joint_ordered_samples']} / {row['total_ordered_samples']} "
                     f"| {row['joint_compositions']} / {row['total_compositions']} |")
    labels = {"iads_matched": "IAD-S trên panel có giọng", "support_bounds": "Cận số lượt trên toàn panel",
              "matched_controls": "Hai đối chứng trên các nguồn đủ lưới", "exact_support": "Kết quả duyệt mọi dãy nguồn"}
    links = [f"[{label}]({report_link(directory / (name + '.csv'))})" for name, label in labels.items()]
    lines.extend(("", " · ".join(links)))
    if grid not in ("11", "16"):
        return lines
    blend_tables = ((f"blend{grid}_full_panel.csv", "Blend", "delta", "supported_draws"),
                    (f"blend{grid}_iads_full_panel.csv", "Blend và IAD-S", "smaller_gap", "both_supported"))
    for name, label, field, count in blend_tables:
        path = directory / name
        if path.is_file():
            lines.extend(("", f"**{label} tại PQ của E3 w=0,25 trên lưới {grid} mức.** "
                          "Hai hiệu đo trên cả bản phối của các nguồn có giọng.", "",
                          "| Nguồn / cặp | PQ E3 | Metric | Hiệu | CI95 | Lượt dùng cho CI95 |",
                          "|---:|---:|---|---:|---|---|"))
            with path.open(newline="") as stream:
                for r in csv.DictReader(stream):
                    if r["scope"] == "vocal_panel" and float(r["e3_w"]) == 0.25 and r["metric"] in METRICS[1:]:
                        point, ci, basis = matched_estimate(r, field, count)
                        lines.append(f"| {r['n_sources']} / {r['n_pairs']} | {float(r['target_pq']):.5f} "
                                     f"| {r['metric']} | {point} | {ci} | {basis} |")
            lines.extend(("", f"[Mọi mức w và số lượt giao của C2]({report_link(path)})"))
    return lines


def matched_blend_success(path):
    rows = [r for r in optional_summary(path) if r["grid_points"] == "16" and r["group"] == "any_blend"
            and r["comparison"] == "e3_minus_blend" and r["metric"] == "mel_ssim"
            and r["scope"] in ("DEV_FIT32", "FOCUS_union")]
    if not rows:
        return []
    lines = ["", "### Lượt khớp PQ và lượt E3 thắng blend trên toàn bộ mẫu lặp", "",
             "Mỗi lượt lấy lại nguồn chỉ thành công khi blend đạt PQ của E3 và E3 cao hơn blend ở cả "
             "Mel-SSIM lẫn Multi-Mel-SNR. Lượt thiếu giao đóng góp 0 vào số thành công trên tổng số lượt. "
             "Cột cuối mô tả các lượt có giao. C2 xếp điểm H-C1 bằng phép so bổ sung với DFT0 trên chính các lượt đó.", "",
             "| Panel | w E3 | Nguồn / cặp | PQ đích | Có giao / tổng | Thiếu giao | Thắng / tổng | Thắng / có giao |",
             "|---|---:|---:|---:|---:|---:|---:|---:|"]
    for r in sorted(rows, key=lambda row: (row["scope"], float(row["e3_w"]))):
        total = int(r["draws"])
        matched = int(r["blend_supported"])
        wins = int(r["both_fidelities_positive"])
        if not total or int(r["group_draws"]) != matched or not 0 <= wins <= matched <= total:
            raise ValueError("Invalid joint success counts for " + r["scope"] + " at w=" + r["e3_w"])
        conditional = f"{wins}/{matched} ({wins / matched:.2%})" if matched else "—"
        panel = "FOCUS/vocal" if r["scope"] == "FOCUS_union" else r["scope"]
        lines.append(f"| {panel} | {float(r['e3_w']):g} | {r['n_sources']} / {r['n_pairs']} "
                     f"| {float(r['target_pq']):.5f} | {matched}/{total} ({matched / total:.2%}) "
                     f"| {total - matched} | {wins}/{total} ({wins / total:.2%}) | {conditional} |")
    lines.extend(("", f"[Số đếm ghép theo nguồn và CI95 cho hai fidelity]({report_link(path)}) "
                  "· [Số đếm trực tiếp trên FOCUS và DEV_FIT32 ở w=0,25](../v33/G1_RULE.md#cận-số-lượt-e3-vượt-cả-blend-và-dft0)"))
    return lines


def operating_effect(row, field, interval_field):
    point = f"{float(row[field]):+.5f}" if row.get(field) else "—"
    lo, hi = row.get(interval_field + "_lo"), row.get(interval_field + "_hi")
    if lo and hi:
        return f"{point} [{float(lo):+.5f}, {float(hi):+.5f}]"
    return point


def operating_counts(row):
    total, matched, missed, blend, fixed, joint = (int(row[key]) for key in (
        "draws", "supported_draws", "missing_crossings", "both_beat_blend", "both_beat_dft0", "joint_wins"))
    if (total != 10000 or missed != total - matched or not 0 <= blend <= matched <= total
            or not 0 <= fixed <= total or not max(0, blend + fixed - total) <= joint <= min(blend, fixed)):
        raise ValueError(f"Inconsistent common-draw counts for {row['arm']}")
    return total, matched, missed, blend, fixed, joint


def plot_joint_wins(groups, path, panels=None):
    sections = [("So với blend cùng PQ và DFT0 trên 28 nguồn FOCUS/vocal, 140 cặp", groups)]
    if panels:
        sections.append(("E3 ở điểm đã khóa w=0,25 trên ba panel phát triển", panels))
    heights = [len(data) for _, data in sections]
    fig, axes = plt.subplots(len(sections), 1, squeeze=False, sharex=True, height_ratios=heights,
                             figsize=(9.7, 1.7 + .53 * sum(heights) + .5 * len(sections)), layout="constrained")
    categories = (("Thắng cả bốn phép so", "#237b73"), ("Thắng blend, trượt DFT0", "#8065a4"),
                  ("Có giao, trượt blend", "#e9b24e"), ("Thiếu giao PQ", "#c8cdd1"))
    for ax, (title, data) in zip(axes[:, 0], sections):
        left = [0] * len(data)
        for i, (name, color) in enumerate(categories):
            counts = [parts[i] for parts in data.values()]
            ax.barh(list(data), counts, left=left, color=color, height=.62, label=name)
            left = [start + count for start, count in zip(left, counts)]
        ax.invert_yaxis()
        ax.set(xlim=(0, 10000), xticks=(0, 2500, 5000, 7500, 10000))
        ax.set_title(title, loc="left", fontsize=12)
        ax.spines[["right", "top"]].set_visible(False)
    axes[-1, 0].set_xlabel("Lượt lấy lại nguồn")
    handles, names = axes[0, 0].get_legend_handles_labels()
    fig.legend(handles, names, loc="outside lower center", ncol=2, frameon=False)
    fig.savefig(path, dpi=150, bbox_inches="tight", pad_inches=.12)
    plt.close(fig)


def operating_guard_summary(folder, points, labels):
    """Read the eight pointwise guards and show which intervals reach their margin."""
    metrics = {"pq": "PQ", "visqol": "ViSQOL", "kl": "KL", "fad_clap": "FAD-CLAP", **FOCUS_TYPE_ERRORS}
    arms = {r["arm"] for r in points}
    guards = {}
    for r in optional_summary(folder / "operating_guards.csv"):
        metric, arm = r["metric"], r["arm"]
        if metric not in metrics or arm not in arms:
            continue
        reference = "DFT0_SONIC" if metric == "pq" else "S"
        mask = "locked_single_" + metrics[metric] if metric.startswith("attr.") else ""
        direction = "lower" if metric in ("pq", "visqol") else "upper"
        if (r["scope"], r["seed"], r["planned_draws"], r["reference"], r.get("mask", ""), r["direction"]) != (
                "FOCUS_union", "20261120", "10000", reference, mask, direction):
            continue
        if not mask and (r["target_sources"], r["target_pairs"]) != ("28", "140"):
            continue
        if (arm, metric) in guards:
            raise ValueError(f"Duplicate FOCUS guard for {arm} {metric}")
        guards[arm, metric] = r

    # The first E3 operating-point release carried scalars only. C3 published
    # the paired E3-minus-S FAD on the same FOCUS draws in a separate release.
    fad_path = folder.parent / "sc203-c3-v34-e3-reference-fad32-r1/fad32.csv"
    used_fad = False
    for fad in optional_summary(fad_path):
        arm = fad["arm"]
        guard = guards.get((arm, "fad_clap"))
        if arm not in PRACTICAL or not guard or guard["status"] != "MISSING":
            continue
        if (fad["scope"], fad["reference"], fad["design"], fad["status"], fad["seed"], fad["draws"]) != (
                guard["scope"], guard["reference"], "paired_variants_equal_source", "COMPLETE",
                guard["seed"], guard["planned_draws"]):
            continue
        if (fad["n_sources"], fad["target_sources"], fad["n_pairs"], fad["target_pairs"]) != ("28", "28", "140", "140"):
            continue
        guards[arm, "fad_clap"] = dict(guard, status="COMPLETE", delta=fad["mean"], lo=fad["lo"], hi=fad["hi"],
                                       n_sources=fad["n_sources"], n_pairs=fad["n_pairs"], supported_draws=fad["draws"],
                                       point_pass=str(float(fad["mean"]) < float(guard["point_margin"])))
        used_fad = True

    summary, details = [], []
    for arm, name in labels.items():
        if arm not in arms:
            continue
        passed = 0
        outside, missing = [], []
        for metric, label in metrics.items():
            g = guards.get((arm, metric))
            if not g or g["status"] != "COMPLETE":
                missing.append(label if not g else f"{label} ({g['n_sources']}/{g['target_sources']} nguồn)")
                continue
            if g["n_sources"] != g["target_sources"] or g["n_pairs"] != g["target_pairs"]:
                raise ValueError(f"Incomplete coverage marked COMPLETE for {arm} {metric}")
            point_ok = {"true": True, "false": False}[g["point_pass"].lower()]
            passed += point_ok
            if not point_ok:
                outside.append(label)
            margin = float(g["point_margin"])
            lower = g["direction"] == "lower"
            reaches_margin = float(g["lo"]) <= margin if lower else float(g["hi"]) >= margin
            if not point_ok or reaches_margin:
                relation = ">" if lower else "<"
                details.append(f"| {name} | {label} | {g['n_sources']} / {g['n_pairs']} "
                               f"| {float(g['delta']):+.6f} [{float(g['lo']):+.6f}, {float(g['hi']):+.6f}] "
                               f"| {relation} {margin:+.6f} | {g['supported_draws']}/{g['planned_draws']} |")
        measured = len(metrics) - len(missing)
        within = f"{passed}/{measured}" if measured else "—"
        summary.append(f"| {name} | {measured}/{len(metrics)} | {within} | {', '.join(outside) or '—'} | {', '.join(missing) or '—'} |")
    lines = ["", "| Hệ và w | Đã đo / 8 | Điểm trong biên / đã đo | Điểm ngoài biên | Còn thiếu |",
             "|---|---:|---:|---|---|", *summary]
    if details:
        lines.extend(("", "Các dòng dưới có ước lượng điểm ngoài biên hoặc CI95 chạm hay vượt biên. "
                      "PQ dùng hiệu so với DFT0, các chỉ số còn lại dùng hiệu so với S. "
                      "C3 lấy lại cùng 28 nguồn FOCUS cho mọi chỉ số. Với mỗi thuộc tính, CI95 dùng các lượt "
                      "có ít nhất một nguồn mang lỗi đơn tương ứng.", "",
                      "| Hệ và w | Chỉ số | Nguồn / cặp | Hiệu [CI95] | Phía trong biên | Lượt dùng cho CI95 |",
                      "|---|---|---:|---:|---:|---:|", *details))
    if used_fad:
        lines.extend(("", f"[FAD-CLAP ghép E3 với S trên cùng 28 nguồn và 140 cặp]({report_link(fad_path)})"))
    return lines


def frozen_e3_panels(focus, path):
    """Compare whole-mix fidelity on the three overlapping panels at the frozen strength."""
    if not focus or not path or not path.is_file():
        return [], {}
    panels = {"DEV_FIT32": ("DEV_FIT32", "32", "224"), "FOCUS_union": ("FOCUS/vocal", "28", "140"),
              "vocal_panel": ("Bản phối có giọng", "17", "119")}
    rows = {"FOCUS_union": focus}
    for row in optional_summary(path):
        scope = row["scope"]
        if row["arm"] == PRACTICAL[1] and scope in ("DEV_FIT32", "vocal_panel"):
            if scope in rows:
                raise ValueError(f"Duplicate frozen E3 row for {scope}")
            rows[scope] = row
    lines = ["", "### E3 ở w=0,25 trên ba panel", "",
             "C3 chấm fidelity của toàn bản phối trong cả ba hàng. DEV_FIT32 bao gồm các nguồn ở hai panel còn lại. "
             "FOCUS/vocal là quần thể đã khóa để C2 xét điểm H-C1. "
             "Các CI95 trước blend dùng những lượt có giao PQ trong từng panel.", "",
             "| Panel | Nguồn / cặp | Có giao | Thiếu giao | Thắng DFT0 | Thắng cả bốn / tổng "
             "| ΔMel-SSIM trước blend [CI95] | ΔMulti-Mel-SNR trước blend, dB [CI95] |",
             "|---|---:|---:|---:|---:|---:|---:|---:|"]
    groups = {}
    for scope, (name, n, pairs) in panels.items():
        r = rows.get(scope)
        if r is None:
            lines.append(f"| {name} | {n} / {pairs} dự kiến | — | — | — | Chưa giao | — | — |")
            continue
        if (r["target_sources"], r["target_pairs"], r["seed"], r["planned_draws"]) != (n, pairs, "20261120", "10000"):
            raise ValueError(f"Incompatible frozen E3 panel definition for {scope}")
        if r["status"] in ("INCOMPLETE_PANEL", "INCOMPLETE_FOCUS"):
            lines.append(f"| {name} | {r['n_sources']} / {r['n_pairs']} | — | — | — | Chưa đủ điểm | — | — |")
            continue
        if r["status"] not in ("SUPPORTED", "OUTSIDE_MEAN_CURVE") or (r["n_sources"], r["n_pairs"]) != (n, pairs):
            raise ValueError(f"Invalid frozen E3 point or coverage for {scope}")
        total, matched, missed, blend, fixed, joint = operating_counts(r)
        mel, snr = (operating_effect(r, field, field + "_conditional") for field in ("blend_mel_ssim", "blend_mmsnr"))
        lines.append(f"| {name} | {n} / {pairs} | {matched} | {missed} | {fixed} | {joint}/{total} | {mel} | {snr} |")
        groups[f"{name} · {n}/{pairs}"] = (joint, blend - joint, matched - blend, missed)
    return [*lines, "", f"[Hai panel C3 bổ sung trên DEV_FIT32 và bản phối có giọng]({report_link(path)})"], groups


def mix_vocal_partition(row):
    """Render the four mutually exclusive draw outcomes shared by the E3 and H-C1 reports."""
    draws = int(row["draws"])
    both, mix, stem, neither = (int(row[k]) for k in ("both", "mix_only", "stem_only", "neither"))
    support = [int(row[k]) for k in ("both_supported", "mix_only_supported", "stem_only_supported", "neither_supported")]
    if (min(both, mix, stem, neither) < 0 or both + mix + stem + neither != draws
            or both + mix != int(row["mix_wins"]) or both + stem != int(row["stem_wins"])
            or sum(support) != draws or min(support) < 0 or both > support[0] or neither < support[3]
            or support[0] + support[1] != int(row["mix_supported"])
            or support[0] + support[2] != int(row["stem_supported"])
            or both + mix > int(row["mix_supported"]) or both + stem > int(row["stem_supported"])
            or int(row["draw_mismatches"]) != 0):
        raise ValueError("Inconsistent verified mixture and vocal counts")
    return ["| Trên 10.000 lượt | Giọng đạt | Giọng chưa đạt |",
            "|---|---:|---:|", f"| Bản phối đạt | {both} | {mix} |", f"| Bản phối chưa đạt | {stem} | {neither} |"]


def mix_vocal_joint_k4(path):
    rows = [r for r in optional_summary(path) if r.get("k4_status") == "MATCH" and
            (r["scope"], r["arm"], r["fixed_control"], r["dft0_w"], r["blend_nodes"], r["n_sources"],
             r["n_pairs"], r["draws"], r["seed"]) ==
            ("vocal_panel", PRACTICAL[1], "DFT0_SONIC", "1", "16", "17", "119", "10000", "20261120")]
    if not rows:
        return []
    row, = rows
    return ["", "### Bản phối và stem giọng trên cùng lượt nguồn", "",
            "E3 w=0,25 trên 17 nguồn có giọng/119 cặp. Bản phối đạt khi cả hai fidelity vượt cả blend cùng PQ "
            "và DFT0. Giọng đạt khi stem E3 gần stem tách từ bản sạch hơn blend theo cả ba bộ tách.", "",
            *mix_vocal_partition(row), "", f"Cả hai phép đo cùng có giao PQ ở {row['both_supported']} lượt và cùng thiếu giao ở "
            f"{row['neither_supported']} lượt. [Kiểm độc lập từ các điểm gốc]({report_link(path)})"]


def operating_point_summary(folders, out, frozen_panel_path=None):
    """Report C3's common-draw counts and paired intervals on the locked FOCUS panel."""
    families = {"IAD_SONIC": "E3", "IAD_PLABELS_VSTEM_SONIC": "H-C1 prompt-vocal"}
    labels = {f"{family}_w{w:04d}": f"{name} w={w/1000:g}"
              for family, name in families.items() for w in WEIGHTS[1:]}
    rows, links, guard_tables = {}, [], []
    for folder in dict.fromkeys(folder.resolve() for folder in folders):
        path = folder / "operating_points.csv"
        accepted = [r for r in optional_summary(path) if r["scope"] == "FOCUS_union" and r["arm"] in labels]
        if not accepted:
            raise ValueError(f"No FOCUS operating points for E3 or prompt-vocal in {path}")
        for r in accepted:
            arm = r["arm"]
            if arm in rows or (r["seed"], r["target_sources"], r["target_pairs"], r["planned_draws"]) != (
                    "20261120", "28", "140", "10000"):
                raise ValueError(f"Duplicate or incompatible FOCUS operating point for {arm} in {path}")
            rows[arm] = r
        guard_tables.extend(operating_guard_summary(folder, accepted, labels))
        names = ", ".join(dict.fromkeys(families[r["arm"].rsplit("_w", 1)[0]] for r in accepted))
        for filename, description in (("operating_points.csv", "Điểm và CI95"),
                                      ("operating_crossings.csv", "Nghiệm PQ"),
                                      ("operating_guards.csv", "Biên chất lượng và độ phủ")):
            source = folder / filename
            if source.is_file():
                links.append(f"[{description}, {names}]({report_link(source)})")
    if not rows:
        return []
    lines = ["", "### Số lượt thắng đồng thời trước blend và DFT0 trên FOCUS/vocal", "",
             "C3 so Mel-SSIM và Multi-Mel-SNR với nghiệm blend mạnh nhất của từng metric ở cùng PQ và với DFT0 cố định. "
             "Cả bốn hiệu phải dương trên cùng lượt nguồn. Mỗi lượt thiếu giao PQ vẫn nằm trong mẫu số và đóng góp 0 lượt thắng. "
             "C2 còn xét các biên chất lượng khi chọn điểm phát triển.", "",
             "| Hệ và w | Nguồn / cặp | PQ đích | Có giao | Thiếu giao | Thắng blend | Thắng DFT0 | Thắng cả bốn / tổng |",
             "|---|---:|---:|---:|---:|---:|---:|---:|"]
    effects, groups = [], {}
    for arm, name in labels.items():
        if arm not in rows:
            continue
        r = rows[arm]
        coverage = f"{r['n_sources']} / {r['n_pairs']}"
        if r["status"] == "INCOMPLETE_FOCUS":
            lines.append(f"| {name} | {coverage} | — | — | — | — | — | Chưa đủ 28 nguồn/140 cặp |")
            continue
        if r["status"] not in ("SUPPORTED", "OUTSIDE_MEAN_CURVE") or (
                r["n_sources"], r["n_pairs"]) != (r["target_sources"], r["target_pairs"]):
            raise ValueError(f"Invalid FOCUS coverage or status for {arm}")
        total, matched, missed, blend, fixed, joint = operating_counts(r)
        pq = f"{float(r['target_pq']):.5f}"
        if r["status"] == "OUTSIDE_MEAN_CURVE":
            pq += " (ngoài miền blend trung bình)"
        lines.append(f"| {name} | {coverage} | {pq} | {matched} | {missed} | {blend} | {fixed} "
                     f"| {joint}/{total} ({joint/total:.2%}) |")
        groups[name] = (joint, blend - joint, matched - blend, missed)
        for metric, title in (("mel_ssim", "Mel-SSIM"), ("mmsnr", "Multi-Mel-SNR (dB)")):
            field = "blend_" + metric
            blend_effect = operating_effect(r, field, field + "_conditional")
            field = "dft0_" + metric
            effects.append(f"| {name} | {title} | {blend_effect} | {operating_effect(r, field, field)} |")
    if groups:
        figure = "P1_FOCUS_JOINT.png"
        panel_lines, panel_groups = frozen_e3_panels(rows.get(PRACTICAL[1]), frozen_panel_path)
        plot_joint_wins(groups, out / figure, panel_groups)
        lines.extend(("", f"![Số lượt thắng và số lượt thiếu giao ở từng mức w]({figure})", "",
                      "Các hiệu dưới đây dùng 28 nguồn/140 cặp. CI95 trước blend dùng các lượt có giao. "
                      "CI95 trước DFT0 dùng đủ 10.000 lượt.", "",
                      "| Hệ và w | Fidelity | Hiệu trước blend [CI95 có điều kiện] | Hiệu trước DFT0 [CI95] |",
                      "|---|---|---:|---:|", *effects))
        lines.extend(panel_lines)
    lines.extend(("", "#### Các biên chất lượng trên dữ liệu phát triển", "",
                  "C2 xét ước lượng điểm khi chọn mức w. Mỗi mức có tám điều kiện gồm PQ, ViSQOL, KL, FAD-CLAP "
                  "và sai số trên bốn loại lỗi đơn. C1 dùng E0 để quyết định việc mở cổng. Verdict G1 cần điểm DEV_GATE.",
                  *guard_tables))
    return [*lines, "", " · ".join(links)]


def frozen_quality_summary(folder, selection):
    """Report the independently checked ViSQOL and FAD results for the selected checkpoint."""
    path = folder / "frozen_quality_k4.csv"
    required = {"scope": "FOCUS_union", "reference": "S", "arm": selection["selected_arm"],
                "checkpoint_sha256": selection["checkpoint_sha256"], "seed": str(selection["seed"]),
                "planned_draws": str(selection["draws"]), "target_sources": str(selection["n_sources"]),
                "target_pairs": str(selection["n_pairs"])}
    measures = {"visqol": ("ViSQOL", "lower", -.02), "fad_clap": ("FAD-CLAP", "upper", .02)}
    rows = {}
    for row in optional_summary(path):
        metric = row["metric"]
        if metric not in measures or any(row.get(k) != v for k, v in required.items()):
            continue
        if float(row.get("weight") or -1) != selection["selected_w"]:
            continue
        label, direction, margin = measures[metric]
        if row["direction"] != direction or float(row["point_margin"]) != margin:
            raise ValueError(f"Unexpected quality margin for {metric} in {path}")
        if metric in rows:
            raise ValueError(f"Duplicate frozen quality result for {metric} in {path}")
        coverage = f"{row['n_sources']}/{row['target_sources']} · {row['n_pairs']}/{row['target_pairs']}"
        effect, state = "—", {"PENDING_QUALITY": "Chưa đủ điểm", "REVIEW": "Cần đối chiếu"}.get(row["k4_status"], row["k4_status"])
        if row["k4_status"] == "MATCH":
            if (row["status"], row["n_sources"], row["n_pairs"], row["supported_draws"]) != (
                    "COMPLETE", required["target_sources"], required["target_pairs"], required["planned_draws"]):
                raise ValueError(f"Incomplete matched quality result for {metric} in {path}")
            effect = f"{float(row['delta']):+.5f} [{float(row['lo']):+.5f}, {float(row['hi']):+.5f}]"
            state = "Khớp"
        sign = ">" if direction == "lower" else "<"
        rows[metric] = f"| {label} | {coverage} | {effect} | {sign} {margin:+.2f} | {state} |"
    if not rows:
        return []
    return ["", "### ViSQOL và FAD-CLAP của điểm prompt-vocal đã khóa", "",
            "Hai hiệu lấy ứng viên trừ S trên FOCUS/vocal. CI95 dùng cùng các lượt lấy lại bài. "
            "ViSQOL cao hơn và FAD-CLAP thấp hơn là thuận lợi.", "",
            "| Chỉ số | Nguồn · cặp có điểm / đủ điều kiện | Hiệu [CI95] đã kiểm | Phía trong biên | K4 |",
            "|---|---:|---:|---:|---|", *(rows[m] for m in measures if m in rows), "",
            f"[Kết quả tính lại của C3 tại đúng checkpoint]({report_link(path)})"]


def ten_test_interval(row):
    """Check the shared draw counts and render C3's Wilson interval for the ceiling."""
    hits, four, draws = (int(row[key]) for key in ("ten_test_passes", "four_fidelity_passes", "draws"))
    upper, lo, hi = (float(row[key]) for key in ("ten_test_upper_bound", "mc_lo", "mc_hi"))
    if not (0 <= hits <= four <= draws and math.isclose(hits / draws, upper) and 0 <= lo <= upper <= hi <= 1):
        raise ValueError("Invalid ten-test power bound at n=" + row["total"])
    upper_limit = f"{hi:.4%}" if hits == 0 else f"{hi:.2%}"
    return f"{upper:.2%} [{lo:.2%}, {upper_limit}]"


def scalar_power_bound(path, selection):
    """Read C3's design and sensitivity scenarios for the frozen candidate."""
    required = {"arm": selection["selected_arm"], "checkpoint_sha256": selection["checkpoint_sha256"],
                "status": "EMPIRICAL_TEN_TEST_UPPER_BOUND", "fidelity_scenario": "ASSUMED_LARGE",
                "resampling_population": "DEV_FIT_FOCUS_union", "source_weights": "uniform",
                "n_fit": "28", "n_pairs": "140", "grid_points": "16", "dft0_arm": "DFT0_SONIC",
                "dft0_w": "1", "draws": "10000", "seed": "20261120",
                "full_gate_power_status": "PARTIAL_RULE_UPPER_BOUND", "excluded_tests": "visqol,fad_clap"}
    design = {"assumed_matched_mel": 0.03, "assumed_dft_mel": 0.03,
              "assumed_matched_mmsnr": 0.5, "assumed_dft_mmsnr": 0.5}
    scenarios = {}
    for row in optional_summary(path):
        if any(row.get(k) != v for k, v in required.items()) or any(float(row[k]) != v for k, v in design.items()):
            continue
        guard = row["guard_scenario"]
        if guard == "ZERO" and float(row["assumed_other_guard_deltas"]) != 0:
            continue
        key = (int(row["total"]), float(row["assumed_pq_vs_dft"]), guard)
        if key in scenarios:
            raise ValueError(f"Duplicate ten-test power scenario: {key}")
        scenarios[key] = row

    sizes = (64, 90, 128, 192, 256)
    rows = [scenarios[n, 0, "ZERO"] for n in sizes if (n, 0, "ZERO") in scenarios]
    if not rows:
        return []
    lines = ["", "### Cận trên power toàn luật của prompt-vocal ở điểm đã khóa", "",
             "Mô phỏng dùng phân bố 28 nguồn FOCUS/140 cặp trên DEV_FIT. Hiệu thiết kế trước mỗi đối chứng là "
             "+0,03 Mel-SSIM và +0,5 dB, với ΔPQ và các hiệu bảo vệ bằng 0. "
             "Mỗi lượt qua toàn luật phải vượt bốn kiểm fidelity sau Holm, sáu kiểm không kém hơn "
             "(PQ, KL và bốn sai số thuộc tính), cùng hai kiểm ViSQOL và FAD-CLAP. "
             "CI95 Monte Carlo mô tả sai số mô phỏng của cận trên khi cố định phân bố FIT và bộ hiệu chuẩn.", "",
             "| n giả lập | Qua bốn kiểm fidelity / 10.000 | Qua cả mười kiểm / 10.000 | Cận trên [CI95 MC] |",
             "|---:|---:|---:|---:|"]
    for row in rows:
        lines.append(f"| {row['total']} | {row['four_fidelity_passes']} | {row['ten_test_passes']} | {ten_test_interval(row)} |")
    if len(rows) == len(sizes) and all(float(row["mc_hi"]) < .80 for row in rows):
        lines.extend(("", "Cả năm cỡ mẫu đều có cận trên dưới 80% trong kịch bản thiết kế. C1 giữ DEV_GATE đóng."))

    k4_path = path.parent.parent / "sc203-c3-v34-hc1-design-power-k4-r1/frozen_design_power_k4.csv"
    verified_sizes = {int(row["total"]) for row in optional_summary(k4_path)
                      if row["arm"] == selection["selected_arm"] and row["checkpoint_sha256"] == selection["checkpoint_sha256"]
                      and row["k4_status"] == "MATCH" and row["fidelity_scenario"] == "ASSUMED_LARGE"
                      and row["guard_scenario"] == "ZERO" and float(row["assumed_pq_vs_dft"]) == 0}
    if len(rows) == len(sizes) and verified_sizes == set(sizes):
        lines.extend(("", "C3 đã tính lại độc lập năm hàng thiết kế từ điểm từng biến thể. "
                      f"[Số lượt và CI95 Monte Carlo đã kiểm]({report_link(k4_path)})"))

    guards = ("ZERO", "FIT_KL", "FIT_ALL")
    comparisons = [(n, pq) for n in (128, 256) for pq in (0, -0.025)
                   if all((n, pq, guard) in scenarios for guard in guards)]
    if comparisons:
        lines.extend(("", "#### Độ nhạy theo PQ và raw KL", "",
                      "Mỗi ô ghi số lượt qua mười kiểm trên 10.000 lượt và cận trên power [CI95 Monte Carlo]. "
                      "Trong một hàng, hiệu fidelity, đích PQ và các lượt lấy mẫu giữ cố định. "
                      "Cột giữa thay riêng hiệu raw KL trừ S bằng trung bình FIT. "
                      "Cột cuối dùng thêm trung bình FIT của bốn sai số thuộc tính.", "",
                      "| n giả lập | ΔPQ trừ DFT0 | KL và thuộc tính trung tính | Chỉ KL theo FIT | KL và thuộc tính theo FIT |",
                      "|---:|---:|---:|---:|---:|"))
        for n, pq in comparisons:
            cells = []
            for guard in guards:
                row = scenarios[n, pq, guard]
                cells.append(f"{row['ten_test_passes']} · {ten_test_interval(row)}")
            lines.append(f"| {n} | {pq:g} | " + " | ".join(cells) + " |")
    return [*lines, "", f"[Mô phỏng ứng viên đã khóa của C3]({report_link(path)})"]


def design_power_summary(path, arm, *, selection=None):
    """Read C3's full-rule design at one strength. Bind a frozen candidate to its selected weights."""
    if not path.is_file():
        return []
    sizes = (64, 90, 128, 192, 256)
    required = {"arm": arm, "grid_points": "16", "dft0_arm": "DFT0_SONIC", "dft0_w": "1",
                "resampling_population": "DEV_FIT_FOCUS_union", "source_weights": "uniform"}
    source = optional_summary(path)
    if selection is not None:
        if arm != selection["selected_arm"]:
            raise ValueError(f"Expected the frozen arm {selection['selected_arm']}, received {arm}")
        required.update(checkpoint_sha256=selection["checkpoint_sha256"], seed=str(selection["seed"]),
                        draws=str(selection["draws"]), n_pairs=str(selection["n_pairs"]))
        source = [r for r in source if all(r.get(k) == expected for k, expected in required.items())
                  and float(r.get("weight") or -1) == selection["selected_w"]]
        if not source:
            raise ValueError(f"No rows for the frozen checkpoint and strength of {arm} in {path}")
        if all(r.get("status") == "EMPIRICAL_TEN_TEST_UPPER_BOUND" for r in source):
            raise ValueError("--candidate-e0 requires C3's full-rule joint_power.csv")
    design = {}
    if selection:
        design = {"assumed_matched_mel": .03, "assumed_dft_mel": .03, "assumed_matched_mmsnr": .5,
                  "assumed_dft_mmsnr": .5, "assumed_other_guard_deltas": 0,
                  "assumed_visqol_minus_s": 0, "assumed_fad_minus_s": 0}
    by_size, outside = {}, set()
    for r in source:
        if any(r.get(key) != expected for key, expected in required.items()) or not r.get("assumed_pq_vs_dft"):
            continue
        n = int(r["total"])
        if float(r["assumed_pq_vs_dft"]) != 0 or n not in sizes:
            continue
        if r["status"] == "ASSUMED_PQ_OUTSIDE_FOCUS_BLEND_SUPPORT" and r["fidelity_scenario"] == "ASSUMED":
            outside.add(n)
            continue
        if (r["status"], r["fidelity_scenario"], r["guard_scenario"]) != ("EMPIRICAL_FULL_RULE_SCENARIO", "ASSUMED_LARGE", "ZERO"):
            continue
        if r.get("n_fit") != "28" or any(float(r.get(k) or "nan") != v for k, v in design.items()):
            continue
        if n in by_size:
            raise ValueError(f"Duplicate full-rule design scenario for {arm} at n={n}")
        by_size[n] = r

    heading = "Power toàn luật của prompt-vocal ở điểm đã khóa" if selection else "Power E0 của điểm vận hành trước DEV_GATE"
    lines = ["", f"### {heading}", "",
             f"Cấu hình `{arm}`. Mô hình dùng phân bố nguồn FOCUS/vocal của DEV_FIT, "
             "hiệu thiết kế +0,03 Mel-SSIM và +0,5 dB trước mỗi đối chứng, ΔPQ=0 và các guard trung tính. "
             "CI95 dưới đây biểu diễn sai số Monte Carlo khi mô phỏng toàn luật G1.", ""]
    if selection:
        lines.extend((f"C3 lấy lại {selection['n_sources']} nguồn/{selection['n_pairs']} cặp. Các cột đếm dùng cùng "
                      f"{selection['draws']} lượt ở mỗi cỡ mẫu. Toàn luật bổ sung ViSQOL và FAD-CLAP vào mười kiểm.", "",
                      "| n mô phỏng | Qua bốn kiểm fidelity | Qua mười kiểm | Qua toàn luật | Lượt không xác định | Power GO [CI95 Monte Carlo] |",
                      "|---:|---:|---:|---:|---:|---:|"))
    else:
        lines.extend(("| n mô phỏng | Nguồn FIT | Lượt mô phỏng | Lượt không xác định | Power GO [CI95 Monte Carlo] |",
                      "|---:|---:|---:|---:|---:|"))
    reached = []
    for n in sizes:
        r = by_size.get(n)
        if r is None:
            reason = "PQ giả định ngoài miền blend" if n in outside else "Chưa có ước lượng"
            lines.append(f"| {n} | " + ("— | " * (4 if selection else 3)) + reason + " |")
            continue
        power, lo, hi = (float(r[k]) for k in ("joint_power", "mc_lo", "mc_hi"))
        draws, undefined = int(r["draws"]), int(r["undefined_draws"])
        if not (0 <= lo <= power <= hi <= 1 and 0 <= undefined <= draws):
            raise ValueError(f"Invalid E0 power or draw counts for {arm} at n={n}")
        if power >= .80:
            reached.append(n)
        counts = f"{r['n_fit']} | {draws}"
        if selection:
            four, ten = (int(r[k]) for k in ("four_fidelity_passes", "ten_test_passes"))
            full = int(r["full_rule_passes"]) if r.get("full_rule_passes") else round(power * draws)
            if r.get("scalar_bound_check") and (r["scalar_bound_check"] != "MATCH"
                    or four != int(r["published_four_fidelity_passes"]) or ten != int(r["published_ten_test_passes"])):
                raise ValueError(f"The full-rule counts do not match the published ceiling for {arm} at n={n}")
            if not (0 <= full <= ten <= four <= draws and full <= draws - undefined and math.isclose(full, power * draws)):
                raise ValueError(f"Inconsistent four-test, ten-test and full-rule counts for {arm} at n={n}")
            counts = f"{four} | {ten} | {full}"
        lines.append(f"| {n} | {counts} | {undefined} | {power:.2%} [{lo:.2%}, {hi:.2%}] |")
    if len(by_size) != len(sizes):
        conclusion = "E0 của điểm này còn thiếu ước lượng trong lưới cỡ mẫu đã định."
    elif reached:
        conclusion = f"Cỡ mẫu nhỏ nhất đạt mục tiêu 80% theo mô hình FIT là {min(reached)} nguồn."
    else:
        conclusion = "Cả năm cỡ mẫu đều dưới mục tiêu 80% theo mô hình FIT."
    if reached:
        conclusion += " C1 còn đối chiếu cơ cấu nhãn và khả năng bố trí các panel độc lập trước khi khóa n."
    lines.extend(("", conclusion,
                  "", f"[Mô phỏng của C3 trên từng cỡ mẫu]({report_link(path)}) · [Luật chọn n](../v33/G1_RULE.md)"))
    return lines


def three_control_results(path, grid):
    if not path.is_file():
        return []
    with path.open(newline="") as stream:
        by_group = {(r["scope"], r["group"], r["metric"]): r for r in csv.DictReader(stream)
                    if r["grid_points"] == grid and float(r["e3_w"]) == 0.25}
    if not by_group:
        return []
    lines = ["", f"## Blend {grid} mức, IAD-S và shuffle tại PQ của E3 w=0,25", "",
             "Mỗi metric lấy hiệu nhỏ nhất của E3 trước ba đối chứng tại cùng PQ. "
             "CI95 có điều kiện trên các lượt đạt cả ba giao. Trong mỗi panel, các biến thể có trọng số đều trong từng nguồn.", "",
             "| Panel | Nguồn / cặp | ΔMel-SSIM [CI95] | ΔMulti-Mel-SNR, dB [CI95] | Khớp cả ba / tổng | Hai hiệu dương |",
             "|---|---:|---|---|---:|---:|"]
    for scope, label in (("DEV_FIT32", "DEV_FIT32"), ("FOCUS_union", "FOCUS/vocal"), ("vocal_panel", "Bản phối có giọng")):
        scores = [by_group.get((scope, "all_three_controls", m)) for m in METRICS[1:]]
        if all(r and r["point"] and r["p025"] and r["p975"] for r in scores):
            mel = scores[0]
            cells = [f"{float(r['point']):+.5f} [{float(r['p025']):+.5f}, {float(r['p975']):+.5f}]" for r in scores]
            lines.append(f"| {label} | {mel['n_sources']} / {mel['n_pairs']} | {cells[0]} | {cells[1]} "
                         f"| {mel['group_draws']} / {mel['draws']} | {mel['both_fidelities_positive']} |")
    lines.extend(("", "Trên FOCUS, các lượt có giao với blend được phân loại theo vị trí PQ so với hai đầu S/X "
                  "và theo việc IAD-S có đạt PQ đích. Các hiệu trong bảng này lấy E3 trừ riêng blend.", "",
                  "| Các lượt FOCUS có giao blend | Số lượt | ΔMel ≤ 0 | ΔMulti-Mel-SNR ≤ 0 | Cả hai hiệu dương |",
                  "|---|---:|---:|---:|---:|"))
    for group, label in (("endpoints_with_iads", "Giữa S/X, khớp IAD-S"),
                         ("endpoints_without_iads", "Giữa S/X, thiếu IAD-S"),
                         ("interior_only_with_iads", "Chỉ nhờ nội điểm, khớp IAD-S"),
                         ("interior_only_without_iads", "Chỉ nhờ nội điểm, thiếu IAD-S"),
                         ("any_blend", "Tất cả lượt có giao blend")):
        mel = by_group.get(("FOCUS_union", group, "mel_ssim"))
        snr = by_group.get(("FOCUS_union", group, "mmsnr"))
        if mel and snr:
            lines.append(f"| {label} | {mel['group_draws']} | {mel['nonpositive_draws']} | {snr['nonpositive_draws']} "
                         f"| {mel['both_fidelities_positive']} |")
    return [*lines, "", f"[Phân hoạch và các hiệu của C2 ở cả năm w]({report_link(path)})"]


def xband_contributions(path, *, prompt_vocal_weight=None):
    target, control, weight_field, weight = "E3", "IAD-S", "e3_w", 0.25
    required = {"scope": "FOCUS_union", "comparison": "matched_pq"}
    if prompt_vocal_weight is not None:
        target, control, weight_field, weight = "prompt-vocal", "E3", "target_w", prompt_vocal_weight
        required.update(target_family="IAD_PLABELS_VSTEM_SONIC", control_family="IAD_SONIC")
    rows = [row for row in optional_summary(path) if all(row.get(k) == v for k, v in required.items())
            and float(row[weight_field]) == weight and row["metric"] in METRICS[1:]]
    if not rows:
        return []
    w = f"{weight:g}".replace(".", ",")
    heading = "###" if prompt_vocal_weight is not None else "##"
    lines = ["", f"{heading} Đóng góp của xband vào hiệu {target} trừ {control} trên FOCUS", "",
             f"Ở PQ của {target} w={w}, cả hai phần dùng nghiệm mạnh nhất của {control} trên toàn panel cho từng "
             "metric. Các biến thể được chia thành hai nhóm và giữ nguyên trọng số trong nguồn. "
             "Tổng hai đóng góp bằng hiệu panel. Một nguồn có thể góp biến thể cho cả hai nhóm. "
             "CI95 dùng các lượt nguồn ghép được PQ đích.", "",
             "| Metric | Toàn panel, nguồn / cặp | Xband, nguồn / cặp | Trọng số xband | Đóng góp xband [CI95] "
             "| Phần còn lại, nguồn / cặp | Đóng góp còn lại [CI95] | Lượt có giao / tổng |",
             "|---|---:|---:|---:|---|---:|---|---:|"]
    for row in rows:
        xband = operating_effect(row, "xband_contribution", "xband_contribution")
        remainder = operating_effect(row, "remaining_contribution", "remaining_contribution")
        lines.append(f"| {row['metric']} | {row['n_sources']} / {row['n_pairs']} | {row['xband_sources']} / {row['xband_pairs']} "
                     f"| {100*float(row['xband_weight']):.2f}% | {xband} | {row['remaining_sources']} / {row['remaining_pairs']} "
                     f"| {remainder} | {row['supported_draws']} / {row['draws']} |")
    if prompt_vocal_weight is not None:
        lines.extend(("", "C2 báo hai đóng góp ở mức thăm dò. Hai giới hạn của CI95 toàn panel được tính sau khi cộng hai thành phần trong từng lượt."))
    return [*lines, "", f"[Phân rã ở cùng w và ở cùng PQ của C2]({report_link(path)})"]


def xband_at_own_pq(folder, weight, *, ablations=False):
    """Use the eight-source target PQ and retain missing intersections on the mean curve."""
    lines, errors, quality, links = [], [], [], []
    required = {"scope": "locked_single_xband", "n_sources": "8", "n_pairs": "9",
                "target_family": "IAD_PLABELS_VSTEM_SONIC", "comparison": "matched_pq"}
    controls = ([(f"full_vs_{slug.replace('-', '_')}.csv", family, ABLATION_LABELS[family])
                 for family, slug in ABLATION_SLUGS.items()] if ablations else
                [("full_vs_blend16.csv", "blend", "Blend 16"), ("full_vs_e3.csv", "IAD_SONIC", "E3")])
    for filename, family, label in controls:
        path = folder / filename
        for row in optional_summary(path):
            if (any(row.get(k) != v for k, v in required.items())
                    or row["control_family"] != family or float(row["target_w"]) != weight):
                continue
            mel = operating_effect(row, "delta_mel_ssim", "mel_ssim_conditional")
            snr = operating_effect(row, "delta_mmsnr", "mmsnr_conditional")
            lines.append(f"| {label} | {float(row['target_pq']):.5f} | {mel} | {snr} | {row['supported_draws']}/{row['draws']} "
                         f"| {row['both_fidelities_higher_draws']}/{row['draws']} |")
            if ablations:
                best = operating_effect(row, "delta_cosine_vs_min_control", "cosine_vs_min_control_conditional")
                worst = operating_effect(row, "delta_cosine_vs_max_control", "cosine_vs_max_control_conditional")
                errors.append(f"| {label} | {best} | {worst} | {row['higher_error_than_all_controls_draws']}/{row['draws']} | "
                              f"{row['both_fidelities_higher_and_error_higher_draws']}/{row['draws']} |")
            if "delta_visqol" in row:
                effect = operating_effect(row, "delta_visqol", "visqol_conditional")
                quality.append(f"| {label} | {effect} | {row['supported_draws']} / {row['draws']} | "
                               f"{row['all_three_fidelities_higher_draws']} / {row['draws']} |")
            links.append(f"[So với {label} trên tám nguồn]({report_link(path)})")
    if not lines:
        return []
    heading = "#### Hai ablation tại PQ riêng của xband" if ablations else "#### Khi ghép tại PQ riêng của xband"
    report = ["", heading, "",
            f"C2 dựng lại đường PQ trên tám nguồn và chín biến thể xband đơn ở prompt-vocal w={weight:g}. "
            "Dấu gạch ở cột hiệu nghĩa là đường trung bình của đối chứng thiếu giao. "
            "CI95 chỉ dùng các lượt có giao. Mẫu số của số lượt cùng thắng gồm cả các lượt thiếu giao.", "",
            "| Đối chứng | PQ đích xband | ΔMel-SSIM [CI95] | ΔMulti-Mel-SNR, dB [CI95] | Có giao / tổng | Cùng tăng / tổng |",
            "|---|---:|---:|---:|---:|---:|", *lines]
    if quality:
        report.extend(("", "C2 cũng đo ViSQOL tại PQ riêng của xband. Khoảng phân vị dùng các lượt giao, "
                       "kể cả khi đường PQ trung bình thiếu nghiệm. Cột cuối đếm lượt tăng đồng thời "
                       "Mel-SSIM, Multi-Mel-SNR và ViSQOL.", "",
                       "| Đối chứng | ΔViSQOL MOS-LQO [CI95 có điều kiện] | Có giao / tổng | Ba chỉ số tăng / tổng |",
                       "|---|---:|---:|---:|", *quality))
    if errors:
        report.extend(("", "Khi nhiều w của đối chứng cùng đạt PQ xband, C2 báo sai số cosin của bản đầy đủ "
                       "trừ cả giá trị nhỏ nhất lẫn lớn nhất trong các nghiệm. Các CI95 dùng các lượt có giao. "
                       "Cột cuối đếm lượt tăng cả hai fidelity đồng thời có sai số cosin cao hơn ở mọi nghiệm đối chứng.", "",
                       "| Đối chứng | Hiệu trước sai số nhỏ nhất [CI95] | Hiệu trước sai số lớn nhất [CI95] | "
                       "Sai số cao hơn mọi nghiệm / tổng | Cả hai fidelity tăng và sai số cao hơn / tổng |",
                       "|---|---:|---:|---:|---:|", *errors))
    return [*report, "", " · ".join(links)]


def matched_control_rows(path, focus_name):
    """Use the source-matched FOCUS estimates when that panel has been delivered."""
    rows, links = {}, []
    for table, label in ((path, "Các panel của C2"), (path.with_name(focus_name), "FOCUS theo nguồn")):
        if table.is_file():
            with table.open(newline="") as stream:
                for row in csv.DictReader(stream):
                    rows[row["scope"], float(row["e3_w"]), row["metric"]] = row
            links.append(f"[{label}]({report_link(table)})")
    return rows.values(), " · ".join(links)


def blend_grid_sensitivity(current, previous_file):
    """Compare the point estimates and match counts on the two nested blend grids."""
    if not previous_file.is_file():
        return []
    with previous_file.open(newline="") as stream:
        previous = {(r["scope"], r["metric"]): r for r in csv.DictReader(stream)
                    if r["arm"] == PRACTICAL[1] and r["reference"] == "BLEND_AT_MATCHED_PQ" and r["grid_points"] == "11"}
    rows = []
    for scope, label in (("DEV_FIT32", "DEV_FIT32"), ("FOCUS_union", "FOCUS/vocal")):
        differences = []
        sample = None
        for metric in METRICS[1:]:
            new = current.get((scope, metric))
            old = previous.get((scope, metric))
            if not new or not old or not new["mean_delta"] or not old["mean_delta"]:
                break
            if (new["grid_points"] != "16" or any(new[k] != old[k] for k in ("n_sources", "n_pairs", "seed", "draws"))
                    or not math.isclose(float(new["target_pq"]), float(old["target_pq"]), abs_tol=1e-9, rel_tol=0)):
                break
            counts = (new["n_sources"], new["n_pairs"], new["draws"], int(old["supported_draws"]), int(new["supported_draws"]))
            if sample is not None and counts != sample:
                break
            sample = counts
            differences.append(float(new["mean_delta"]) - float(old["mean_delta"]))
        if len(differences) == 2:
            sources, pairs, draws, earlier, later = sample
            rows.append(f"| {label} | {sources} / {pairs} | {earlier} → {later} / {draws} "
                        f"| {later-earlier:+d} | {differences[0]:+.6f} | {differences[1]:+.5f} |")
    if not rows:
        return []
    return ["", "### Độ nhạy khi tăng từ 11 lên 16 mức blend", "",
            "Tại w=0,25, hai lưới dùng cùng PQ đích, nguồn và lượt lấy mẫu. Hai cột cuối lấy hiệu điểm "
            "E3 trừ blend trên lưới 16 trừ hiệu điểm trên lưới 11. Bảng báo độ thay đổi của ước lượng điểm. "
            "CI95 của từng lưới dùng các lượt có giao của chính lưới đó.", "",
            "| Panel | Nguồn / cặp | Lượt có giao 11 → 16 | Lượt tăng thêm | Thay đổi ΔMel-SSIM | Thay đổi ΔMulti-Mel-SNR, dB |",
            "|---|---:|---:|---:|---:|---:|", *rows, "", f"[Hiệu và CI95 trên lưới 11]({report_link(previous_file)})"]


def effect_interval(row, point, low, high, *, percent=False, digits=5):
    factor, spec = (100, "+.2f") if percent else (1, f"+.{digits}f")
    value = format(factor * float(row[point]), spec) if row[point] else "—"
    if row[low] and row[high]:
        return f"{value} [{format(factor * float(row[low]), spec)}, {format(factor * float(row[high]), spec)}]"
    return f"{value} [—]"


def stem_recovery_interval(row, point_field="recovery_gain"):
    return effect_interval(row, point_field, "conditional_lo_recovery", "conditional_hi_recovery", percent=True)


def frozen_panel_points(operating_path, selection):
    return {r["scope"]: r for r in optional_summary(operating_path)
            if r["arm"] == selection["selected_arm"] and r["checkpoint_sha256"] == selection["checkpoint_sha256"]
            and r["k4_status"] == "MATCH"}


def matched_draw_counts(row):
    draws, matches, missing = (int(row[k]) for k in ("draws", "supported_draws", "missing_draws"))
    if draws and not row["favorable_draws"]:
        raise ValueError(f"Missing favorable draw count on {row['scope']} for {row['reference']}")
    favorable = int(row["favorable_draws"] or 0)
    if not 0 <= favorable <= matches <= draws or matches + missing != draws:
        raise ValueError(f"Inconsistent matched draw counts on {row['scope']} for {row['reference']}")
    return draws, matches, missing, favorable


def frozen_spectral_comparisons(path, operating_path, selection, *, ablations=False):
    """Read C3's matched log-spectral distances on the complete panels of the frozen system."""
    panels = {"DEV_FIT32": "DEV_FIT32", "FOCUS_union": "FOCUS/vocal", "vocal_panel": "Bản phối có giọng"}
    controls = ({family: (label, "5") for family, label in ABLATION_LABELS.items()} if ablations
                else {"BLEND": ("Blend", "16"), "IAD_SONIC": ("E3", "5")})
    frozen = frozen_panel_points(operating_path, selection)
    table = []
    for row in optional_summary(path):
        scope, reference = row["scope"], row["reference"]
        if scope not in panels or scope not in frozen or reference not in controls:
            continue
        point = frozen[scope]
        label, nodes = controls[reference]
        required = dict(arm=point["arm"], freeze_commit=point["freeze_commit"], seed=point["seed"], draws=point["draws"],
                        n_sources=point["n_sources"], n_pairs=point["n_pairs"], metric="lsd", direction="lower",
                        unit="dB", grid_points=nodes, coverage="FULL", k4_status="MATCH")
        if any(row.get(k) != v for k, v in required.items()):
            continue
        draws, matched, missing, wins = matched_draw_counts(row)
        if not math.isclose(float(row["target_pq"]), float(point["target_pq"]), rel_tol=0, abs_tol=1e-10):
            raise ValueError(f"Inconsistent frozen PQ on {scope} for {reference}")
        effect = effect_interval(row, "delta", "conditional_lo", "conditional_hi")
        table.append(f"| {panels[scope]} | {row['n_sources']} / {row['n_pairs']} | {label} | {effect} | "
                     f"{matched} / {draws} | {missing} | {wins} / {draws} |")
    if not table:
        return []
    title = "Khoảng cách phổ khi bỏ nhãn hoặc bỏ stem" if ablations else "Khoảng cách phổ ở cùng PQ bản phối"
    return ["", f"### {title}", "",
            "Hiệu lấy LSD của H-C1 trừ LSD của đối chứng. Giá trị âm nghĩa là phổ của ứng viên gần bản sạch hơn. "
            "Trên mỗi lượt, C3 chọn nghiệm có LSD thấp nhất của từng đối chứng. CI95 chỉ dùng các lượt có giao.", "",
            "| Panel | Nguồn / cặp | Đối chứng | ΔLSD, dB [CI95] | Lượt có giao | Thiếu giao | Lượt LSD thấp hơn |",
            "|---|---:|---|---:|---:|---:|---:|", *table, "",
            f"[Hiệu ghép từ điểm gốc, độ phủ và các nghiệm trung bình]({report_link(path)})"]


def frozen_matched_visqol(paths, operating_path, selection, *, published_paths=()):
    """Read verified ViSQOL at matched mixture PQ on each comparator's measured tracks."""
    requested = dict.fromkeys(paths)
    available = dict.fromkeys([*requested, *published_paths])
    candidates = [(path, row) for path in available for row in optional_summary(path)
                  if row.get("metric") == "visqol" and row.get("k4_status") == "MATCH" and row.get("arm") == selection["selected_arm"]]
    if not candidates:
        return []
    frozen = frozen_panel_points(operating_path, selection)
    panels = {"FOCUS_union": "FOCUS/vocal", "DEV_FIT32": "DEV_FIT32", "vocal_panel": "Bản phối có giọng"}
    controls = {"BLEND": ("Blend", "16"), "IAD_SONIC": ("E3", "5"),
                **{f: (label, "5") for f, label in ABLATION_LABELS.items()}}
    comparisons = {}
    source_pq = {}
    if selection.get("c3_output"):
        roster_path = operating_path.parent.parent / Path(selection["c3_output"]).name / "round_two_source_arm_metric.csv"
        for r in optional_summary(roster_path):
            if r["arm"] == selection["selected_arm"] and r["metric"] == "pq" and r["complete"] == "True":
                source_pq.setdefault(r["scope"], {})[r["source_id"]] = (int(r["n_eligible"]), float(r["value"]))
    for path, r in candidates:
        scope, ref = r.get("scope"), r.get("reference")
        if scope not in panels or scope not in frozen or ref not in controls:
            continue
        point = frozen[scope]
        required = dict(unit="MOS-LQO", direction="higher", parameter="alpha" if ref == "BLEND" else "w",
                        freeze_commit=point["freeze_commit"], seed=point["seed"], grid_points=controls[ref][1],
                        target_sources=point["n_sources"], target_pairs=point["n_pairs"])
        if any(r.get(k) != v for k, v in required.items()):
            continue
        n, pairs, eligible, total_pairs = (int(r[k]) for k in ("n_sources", "n_pairs", "target_sources", "target_pairs"))
        ids = frozenset(r["source_ids"].split())
        full = n == eligible
        if (not 0 < n <= eligible or len(ids) != n or len(r["source_ids"].split()) != n
                or not n <= pairs <= min(7 * n, total_pairs - (eligible - n))
                or (pairs == total_pairs) != full or r["coverage"] != ("FULL" if full else "PARTIAL")):
            raise ValueError(f"Invalid matched ViSQOL coverage on {scope} for {ref}")
        pq = float(r["target_pq"])
        draws, matched, missing, wins = matched_draw_counts(r)
        roster = source_pq.get(scope, {})
        if len(roster) == eligible and (not ids <= roster.keys() or sum(roster[s][0] for s in ids) != pairs
                or not math.isclose(pq, math.fsum(roster[s][1] for s in ids) / n, rel_tol=0, abs_tol=1e-10)):
            raise ValueError(f"ViSQOL tracks, pairs or PQ differ from the frozen source roster on {scope} for {ref}")
        if (not math.isfinite(pq) or (full and not math.isclose(pq, float(point["target_pq"]), rel_tol=0, abs_tol=1e-10))
                or draws != (selection["draws"] if n > 1 else 0)
                or r["status"] != ("SUPPORTED" if r["delta"] else "OUTSIDE_SUPPORT")
                or bool(r["conditional_lo"]) != bool(matched) or bool(r["conditional_hi"]) != bool(matched)):
            raise ValueError(f"Invalid PQ support for matched ViSQOL on {scope} for {ref}")
        values = tuple(float(r[k]) if r[k] else None for k in ("target_pq", "delta", "conditional_lo", "conditional_hi"))
        if any(v is not None and not math.isfinite(v) for v in values) or (matched and values[2] > values[3]):
            raise ValueError(f"Invalid matched ViSQOL estimate on {scope} for {ref}")
        effect = effect_interval(r, "delta", "conditional_lo", "conditional_hi")
        support = f"{matched} / {draws} | {missing} | {wins} / {draws}" if draws else "— | — | —"
        line = (f"| {panels[scope]} | {controls[ref][0]} | {n}/{eligible} | {pairs}/{total_pairs} | "
                f"{pq:.5f} | {effect} | {support} |")
        cohorts = comparisons.setdefault((scope, ref), {})
        counts = (pairs, draws, matched, missing, wins)
        if ids in cohorts:
            _, _, prev_counts, prev_values = cohorts[ids]
            if prev_counts != counts or any(a != b and (a is None or b is None or not math.isclose(a, b, rel_tol=0, abs_tol=1e-10))
                                            for a, b in zip(prev_values, values)):
                raise ValueError(f"Conflicting verified ViSQOL for the same tracks on {scope} for {ref}")
            continue
        cohorts[ids] = (line, path, counts, values)
    if not any(path in requested for cohorts in comparisons.values() for _, path, _, _ in cohorts.values()):
        return []
    rows, sources = [], []
    for scope in panels:
        for ref in controls:
            cohorts = comparisons.get((scope, ref), {})
            # An explicitly requested subset has its own target PQ. A larger published
            # panel can accompany it, even when they use the same comparator.
            requested_ids = {ids for ids, (_, path, _, _) in cohorts.items() if path in requested}
            maximal = [(line, path) for ids, (line, path, _, _) in cohorts.items()
                       if not any(ids < other for other in (requested_ids if ids in requested_ids else cohorts))]
            for index, (line, path) in enumerate(maximal, 1):
                if len(maximal) > 1:
                    line = line.replace(f"| {panels[scope]} |", f"| {panels[scope]} · [tập {index}]({report_link(path)}) |", 1)
                rows.append(line)
                sources.append(path)
    if not rows:
        return []
    links = [f"[Bảng C3 · {p.parent.name}]({report_link(p)})" for p in dict.fromkeys(sources)]
    return ["", "### ViSQOL của bản phối ở cùng PQ với ứng viên đã khóa", "",
            "Hiệu lấy ViSQOL của H-C1 trừ đối chứng. Mỗi lượt chọn ViSQOL cao nhất trong mọi nghiệm của "
            "đường đối chứng tại PQ đích. Mỗi hàng dùng các bài có đủ điểm cho phép so đó. Tập con có PQ "
            "đích và đường đối chứng riêng. Hiệu điểm để trống khi đường trung bình thiếu giao. "
            "CI95 dùng các lượt có giao. Mẫu số của số lượt thuận gồm cả lượt thiếu giao.", "",
            "| Panel | Đối chứng | Bài có điểm / đích | Cặp có điểm / đích | PQ đích | ΔViSQOL, MOS-LQO [CI95] | "
            "Có giao / tổng | Thiếu giao | ViSQOL cao hơn / tổng |",
            "|---|---|---:|---:|---:|---:|---:|---:|---:|", *rows, "", " · ".join(links)]


def plot_frozen_ablations(cells, selection, path):
    """Plot the measured FOCUS effects in their original units, showing conditional intervals separately."""
    suffix = selection["selected_arm"][selection["selected_arm"].rindex("_w"):]
    styles = [(suffix, "Cùng w", "#176a67", "o", .12, "lo", "hi"),
              ("_AT_MATCHED_PQ", "Cùng PQ", "#a54720", "D", -.12, "conditional_lo", "conditional_hi")]
    plotted_families = [family for family in ABLATION_LABELS if any(ref.startswith(family + "_") for ref, _ in cells)]
    fig, axes = plt.subplots(1, 2, figsize=(8, 2.8), sharey=True)
    for ax, metric, title in zip(axes, METRICS[1:], ("ΔMel-SSIM", "ΔMulti-Mel-SNR, dB")):
        ax.axvline(0, color="#92989c", lw=1, ls="--", zorder=0)
        for y, family in enumerate(plotted_families):
            for ending, _, color, marker, offset, low, high in styles:
                r = cells.get((family + ending, metric))
                if r:
                    if r[low] and r[high]:
                        ax.hlines(y + offset, float(r[low]), float(r[high]), color=color, lw=2)
                    if r["mean_delta"]:
                        ax.plot(float(r["mean_delta"]), y + offset, marker, color=color, ms=5)
        ax.set(xlabel=title, ylim=(len(plotted_families) - .55, -.45))
        ax.spines[["right", "top", "left"]].set_visible(False)
        ax.tick_params(axis="y", length=0)
        ax.margins(x=.12)
    axes[0].set_yticks(range(len(plotted_families)), [ABLATION_LABELS[f] for f in plotted_families])
    fig.suptitle(f"Hiệu của prompt-vocal trừ từng đối chứng trên {selection['n_sources']} bài FOCUS "
                 f"({selection['n_pairs']} cặp)", y=.97)
    handles = [Line2D([], [], color=color, marker=marker, label=label) for _, label, color, marker, *_ in styles]
    fig.legend(handles=handles, loc="lower center", ncol=2, frameon=False)
    fig.subplots_adjust(left=.19, right=.98, top=.83, bottom=.34, wspace=.22)
    fig.savefig(path, dpi=150, bbox_inches="tight", pad_inches=.13)
    plt.close(fig)


def fixed_source_interval(row, field="mean_delta", *, digits=5):
    if not row:
        return "—"
    effect = effect_interval(row, field, "lo", "hi", digits=digits)
    if (row["n_sources"], row["n_pairs"]) != (row["target_sources"], row["target_pairs"]):
        effect += f" ({row['n_sources']} / {row['n_pairs']})"
    return effect


def raw_kl_interval(row, estimate, low, high):
    value = f"{float(row[estimate]) * 1e6:+.2f}" if row.get(estimate) else "—"
    if not row.get(low) or not row.get(high):
        return value
    return f"{value} [{float(row[low]) * 1e6:+.2f}, {float(row[high]) * 1e6:+.2f}]"


def xband_ablation_kl(folder, selection, operating_path):
    """Distinguish an additive contribution on FOCUS from a contrast matched within xband."""
    path = folder / "xband_quality.csv"
    manifest = folder / "result.json"
    point = frozen_panel_points(operating_path, selection).get("FOCUS_union")
    if not point or not path.is_file() or not manifest.is_file():
        return []
    result = json.loads(manifest.read_text())
    if (result["status"] != "COMPLETE_XBAND_QUALITY_PROFILE" or result["freeze_commit"] != point["freeze_commit"]
            or result["selected_w"] != selection["selected_w"]):
        return []
    controls = {"no-prompt": "Bỏ nhãn", "no-vocal": "Bỏ stem"}
    scopes = {"FOCUS_union": "Toàn FOCUS", "locked_single_xband": "Riêng xband"}
    lines = []
    for r in optional_summary(path):
        if (r["metric"], r["comparison"], r["status"]) != ("kl", "matched_pq", "COMPLETE"):
            continue
        if (r["control"] not in controls or r["scope"] not in scopes or float(r["target_w"]) != selection["selected_w"]
                or any(r[k] != point[k] for k in ("draws", "seed"))):
            continue
        if r["scope"] == "FOCUS_union" and not math.isclose(float(r["target_pq"]), float(point["target_pq"]), rel_tol=0, abs_tol=1e-9):
            raise ValueError("Raw KL components use a different FOCUS target PQ")
        effects = [raw_kl_interval(r, k, k + "_lo", k + "_hi") for k in
                   ("panel_gap", "xband_contribution", "remaining_contribution", "remaining_minus_xband")]
        strength = f"{float(r['control_w']):.5f}" if r["control_w"] else "—"
        lines.append(f"| {scopes[r['scope']]} | {controls[r['control']]} | {float(r['target_pq']):.5f} "
                     f"| {strength} | " + " | ".join(effects) + f" | {r['supported_draws']}/{r['draws']} |")
    if not lines:
        return []
    return ["", "#### Đóng góp của xband vào raw KL và hiệu ở PQ riêng của xband", "",
            "Ở PQ của FOCUS (28 bài/140 cặp), chín biến thể xband của tám bài và 131 biến thể còn lại của 27 bài "
            "dùng chung nghiệm đối chứng và trọng số ban đầu. Bảy bài góp vào cả hai phần. Ở PQ riêng của xband, "
            "C2 dựng lại đường đối chứng trên tám bài/chín cặp. Đơn vị là 10⁻⁶ raw KL. CI95 dùng lượt có giao.", "",
            "| Phạm vi | Đối chứng | PQ đích | w đối chứng | Hiệu panel [CI95] | Đóng góp xband [CI95] "
            "| Đóng góp còn lại [CI95] | Còn lại trừ xband [CI95] | Có giao / tổng |",
            "|---|---|---:|---:|---:|---:|---:|---:|---:|", *lines, "",
            f"[Phân rã và hiệu ở hai đích PQ của C2]({report_link(path)})"]


def verified_focus_adjustments(path, selection, freeze, displayed, expected):
    """Identify a complete independent check for the FOCUS contrasts shown in P1."""
    identity = {"scope": "FOCUS_union", "coverage": "FULL", "comparison": "matched_panel_pq",
                "k4_status": "MATCH", "arm": selection["selected_arm"],
                "checkpoint_sha256": selection["checkpoint_sha256"], "freeze_commit": freeze}
    draw_fields = ("n_sources", "n_pairs", "seed", "draws", "supported_draws", "missing_crossings", "unit")
    checked = set()
    for row in optional_summary(path):
        key = row.get("control"), row.get("metric")
        if key not in expected or key not in displayed or any(row.get(k) != v for k, v in identity.items()):
            continue
        fixed, matched = displayed[key]
        values = {k: matched[k] for k in ("target_w", "target_panel_pq", "control_w", "match_minus_fixed",
                                          "match_minus_fixed_lo", "match_minus_fixed_hi")}
        values["fixed_w"] = fixed["control_w"]
        for label, source in (("fixed", fixed), ("matched", matched)):
            values.update({f"{label}_{k}": source[k] for k in ("delta", "lo", "hi")})
        if not all(row.get(k) for k in (*draw_fields, *values)) or not all(values.values()):
            continue
        if any(row[k] != matched[k] for k in draw_fields):
            raise ValueError(f"Different FOCUS population or draws in the independent check for {key}")
        if any(not math.isclose(float(row[k]), float(v), rel_tol=0, abs_tol=1e-10) for k, v in values.items()):
            raise ValueError(f"Different FOCUS effect or interval in the independent check for {key}")
        if key in checked:
            raise ValueError(f"Duplicate independent FOCUS check for {key}")
        checked.add(key)
    return checked == expected


def matched_ablation_spectra(folder, selection, operating_path, *, verification=None, visqol_verification=None):
    """Read the paired change in each mixture metric when a control is matched on PQ."""
    manifest = folder / "result.json"
    path = folder / "panel_quality.csv"
    if not manifest.is_file() or not path.is_file():
        return []
    result = json.loads(manifest.read_text())
    points = frozen_panel_points(operating_path, selection)
    if (result.get("status") != "COMPLETE_PAIRED_QUALITY_PROFILE" or result.get("selected_w") != selection["selected_w"]
            or result.get("seed") != selection["seed"] or result.get("draws") != selection["draws"]):
        return []
    controls = {"no-prompt": "Bỏ nhãn", "no-vocal": "Bỏ stem"}
    scopes = {"DEV_FIT32": "DEV_FIT32", "FOCUS_union": "FOCUS/vocal", "vocal_panel": "Bản phối có giọng"}
    data = optional_summary(path)
    fixed = {(r["scope"], r["control"], r["metric"]): r for r in data
             if r["comparison"] == "same_w" and r["status"] == "COMPLETE"
             and r["metric"] in ("kl", "lsd", "visqol") and r.get("target_w") and r.get("control_w")
             and float(r["target_w"]) == float(r["control_w"]) == selection["selected_w"]}
    lines, adjustments, visqol_changes = [], [], []
    displayed_focus = {}
    for r in data:
        metric = r["metric"]
        if ((metric, r["unit"]) not in (("kl", "raw_KL"), ("lsd", "dB"), ("visqol", "MOS-LQO"))
                or r["comparison"] != "matched_panel_pq" or r["status"] != "COMPLETE"):
            continue
        scope, control = r["scope"], r["control"]
        point = points.get(scope)
        if (scope not in scopes or control not in controls or not point or point["freeze_commit"] != result["freeze_commit"]
                or any(r[k] != point[k] for k in ("n_sources", "n_pairs", "draws", "seed"))
                or float(r["target_w"]) != selection["selected_w"]):
            continue
        if not math.isclose(float(r["target_panel_pq"]), float(point["target_pq"]), rel_tol=0, abs_tol=1e-9):
            raise ValueError(f"The {metric} comparison uses a different PQ on {scope}")
        prefix = f"| {scopes[scope]} ({r['n_sources']}/{r['n_pairs']}) | {controls[control]}"
        strength = f"{float(r['control_w']):.5f}" if r["control_w"] else "—"
        coverage = f"{r['supported_draws']}/{r['draws']}"
        if metric == "kl":
            interval = raw_kl_interval(r, "delta", "lo", "hi")
            lines.append(f"{prefix} | {float(r['target_panel_pq']):.5f} | {strength} | {interval} "
                         f"| {r['favorable_sources']}/{r['evaluated_sources']} | {coverage} |")
        if not r.get("match_minus_fixed_lo") or not r.get("match_minus_fixed_hi"):
            continue
        reference = fixed.get((scope, control, metric))
        if reference is None:
            continue
        shared = ("n_sources", "n_pairs", "draws", "seed", "unit")
        if (any(reference[k] != r[k] for k in shared)
                or not math.isclose(float(reference["target_panel_pq"]), float(r["target_panel_pq"]), rel_tol=0, abs_tol=1e-9)):
            raise ValueError(f"Missing compatible fixed-strength comparison for {control}, {metric} on {scope}")
        scale, digits = (1e6, 2) if metric == "kl" else (1, 5)
        at_w = f"{scale * float(reference['delta']):+.{digits}f}" if reference["delta"] else "—"
        at_pq = f"{scale * float(r['delta']):+.{digits}f}" if r["delta"] else "—"
        fields = ("match_minus_fixed", "match_minus_fixed_lo", "match_minus_fixed_hi")
        change = raw_kl_interval(r, *fields) if metric == "kl" else effect_interval(r, *fields)
        if scope == "FOCUS_union":
            displayed_focus[control, metric] = reference, r
        if metric == "visqol":
            support = int(r["supported_draws"])
            if not 0 < support <= int(r["draws"]) or int(r["missing_crossings"]) != int(r["draws"]) - support:
                raise ValueError(f"Invalid ViSQOL adjustment support on {scope} for {control}")
            counts = []
            for contrast in (reference, r):
                measured = int(contrast["evaluated_sources"] or 0)
                if not 0 <= measured <= int(contrast["n_sources"]) or (measured and
                        not 0 <= int(contrast["favorable_sources"]) <= measured):
                    raise ValueError(f"Invalid favorable track count on {scope} for {control}")
                counts.append(f"{contrast['favorable_sources']}/{measured}" if measured else "—")
            visqol_changes.append(f"{prefix} | {strength} | {at_w} | {at_pq} | {change} | {coverage} | "
                                  + " → ".join(counts) + " |")
            continue
        label = "Raw KL (10⁻⁶)" if metric == "kl" else "LSD (dB)"
        adjustments.append(f"{prefix} | {label} | {strength} | {at_w} | {at_pq} | {change} | {coverage} |")
    report = []
    if lines:
        report = ["", "### Raw KL khi thêm nhãn hoặc stem tại PQ của từng panel", "",
                "C2 đo raw KL của H-C1 trừ hệ bỏ đầu vào tại cùng PQ bản phối. Giá trị âm và số bài có KL thấp hơn "
                "cho biết lợi ích theo chỉ số này. Ước lượng và CI95 có điều kiện trong bảng dùng đơn vị 10⁻⁶ raw KL. "
                "Phép kiểm G1 dùng đối chứng S trên FOCUS. Các hàng dưới đây mô tả hai ablation trên DEV_FIT.", "",
                "| Panel (bài/cặp) | Đối chứng | PQ đích | w đối chứng | Δ raw KL, đơn vị 10⁻⁶ [CI95] "
                "| Bài có KL thấp hơn / tổng | Có giao / tổng |",
                "|---|---|---:|---:|---:|---:|---:|", *lines, "",
                f"[Hiệu ghép theo panel của C2]({report_link(path)}) · [Hiệu theo bài]({report_link(folder / 'paired_sources.csv')})"]
    if adjustments:
        report.extend(("", "#### Ghép PQ làm thay đổi hiệu LSD và raw KL bao nhiêu?", "",
                       "H-C1 giữ nguyên w đã khóa. Mỗi hiệu lấy H-C1 trừ đối chứng. C2 lấy hiệu ở cùng PQ "
                       "trừ hiệu ở cùng w trong từng lượt lấy lại bài rồi tính CI95 trên các lượt có giao. "
                       "Giá trị âm thuận lợi cho cả LSD và raw KL. Đây là so sánh thăm dò trên DEV_FIT.", "",
                       "| Panel (bài/cặp) | Đối chứng | Chỉ số | w đối chứng khớp PQ | Hiệu ở cùng w "
                       "| Hiệu ở cùng PQ | Phần thay đổi [CI95 có điều kiện] | Có giao / tổng |",
                       "|---|---|---|---:|---:|---:|---:|---:|", *adjustments, "",
                       f"[Các chênh lệch ghép trên cùng lượt nguồn]({report_link(path)})"))
        spectral_keys = {(c, m) for c in controls for m in ("kl", "lsd")}
        if verified_focus_adjustments(verification, selection, result["freeze_commit"], displayed_focus, spectral_keys):
            report[-1] += f" · [Bốn hàng FOCUS do C3 tính lại độc lập ở C1-158]({report_link(verification)})"
    if visqol_changes:
        w = f"{selection['selected_w']:.2f}".replace(".", ",")
        report.extend(("", "#### Ghép PQ làm thay đổi hiệu ViSQOL bao nhiêu?", "",
                       f"H-C1 giữ w={w}. C2 so hiệu ViSQOL bản phối khi hai hệ cùng w với hiệu khi đối chứng đạt PQ "
                       "của H-C1. Trong từng lượt lấy lại bài có giao, C2 lấy hiệu ở cùng PQ trừ hiệu ở cùng w. "
                       "CI95 của phần thay đổi lấy trên các chênh lệch ghép đó. Giá trị dương cho biết lợi thế ViSQOL "
                       "của H-C1 tăng khi ghép PQ. Cột cuối đếm các bài có ViSQOL của H-C1 cao hơn đối chứng, "
                       "lần lượt ở w chung và w khớp PQ trên đường trung bình của panel.", "",
                       "| Panel (bài/cặp) | Đối chứng | w đối chứng ở cùng PQ | Δ ở cùng w | Δ ở cùng PQ | "
                       "Thay đổi, MOS-LQO [CI95 có điều kiện] | Có giao / tổng lượt | Bài tăng, cùng w → cùng PQ |",
                       "|---|---|---:|---:|---:|---:|---:|---:|", *visqol_changes, "",
                       f"[Phần thay đổi và CI95 thăm dò của C2]({report_link(path)}) · "
                       f"[Hiệu ViSQOL theo bài]({report_link(folder / 'paired_sources.csv')})"))
        if verified_focus_adjustments(visqol_verification, selection, result["freeze_commit"], displayed_focus,
                                      {(c, "visqol") for c in controls}):
            report.extend(("", "C3 đã tính lại hai thay đổi trên FOCUS, cùng CI95 và số lượt khớp PQ. "
                           "Các thay đổi trên hai panel còn lại và số bài ở cột cuối là kết quả thăm dò của C2. "
                           f"[Hai thay đổi ViSQOL trên FOCUS do C3 tính lại ở C1-160]({report_link(visqol_verification)})"))
    return report


def matched_ablation_types(path, selection):
    """Display the separate quality match for each single-effect panel and endpoint."""
    rows = []
    references = {family + "_AT_MATCHED_PQ": label for family, label in ABLATION_LABELS.items()}
    metrics = {"mel_ssim": "Mel-SSIM", "mmsnr": "Multi-Mel-SNR, dB"}
    for r in optional_summary(path):
        if (r["arm"] != selection["selected_arm"] or r["scope"] != "locked_single" or r["coverage"] != "FULL"
                or r["label"] not in ("dark", "comp", "volume") or r["reference"] not in references
                or r["metric"] not in metrics or r["seed"] != str(selection["seed"]) or r["draws"] != str(selection["draws"])):
            continue
        roots = json.loads(r["mean_control_crossings"] or "[]")
        strongest = [f"{v['w_lo']:.5f}" if v["w_lo"] == v["w_hi"] else f"{v['w_lo']:.5f}–{v['w_hi']:.5f}"
                     for v in roots if v["attains_maximum"]]
        point, interval, _ = matched_estimate(r, "mean_delta", "supported_draws")
        rows.append(f"| {r['label']} ({r['n_sources']}/{r['n_pairs']}) | {float(r['target_pq']):.5f} "
                    f"| {references[r['reference']]} | {metrics[r['metric']]} | {', '.join(strongest) or '—'} "
                    f"| {point} {interval} | {r['supported_draws']} / {r['draws']} |")
    if not rows:
        return []
    evidence = f"[Hiệu, nghiệm và số lượt cùng tăng theo loại lỗi]({report_link(path)})"
    k4 = path.parent.parent / "sc203-c3-v34-ablations-matched-types-k4-r1/frozen_ablation_types_k4.csv"
    verified = {(r["label"], r["reference"], r["metric"]) for r in optional_summary(k4)
                if r["arm"] == selection["selected_arm"] and r["checkpoint_sha256"] == selection["checkpoint_sha256"]
                and r["k4_status"] == r["crossing_check"] == "MATCH"}
    if verified == {(label, ref, metric) for label in ("dark", "comp", "volume") for ref in references for metric in metrics}:
        evidence += f" · [C3 kiểm độc lập cả 12 hiệu và nghiệm ở C1-154]({report_link(k4)})"
    return ["", "### Hiệu của stem và nhãn ở PQ riêng của dark, comp và volume", "",
            "Mỗi nhóm chỉ gồm các biến thể đơn lỗi. C3 lấy trung bình trong bài rồi cân đều bài. "
            "Đích PQ của bản đầy đủ và đường đối chứng được ước lượng lại trong từng nhóm. "
            "Nếu có nhiều nghiệm, Mel-SSIM và Multi-Mel-SNR có thể đạt cực đại ở các w khác nhau. "
            "Các CI95 thăm dò dùng lượt có giao.", "",
            "| Loại (bài/cặp) | PQ đích | Đối chứng | Chỉ số | w mạnh nhất của đối chứng | Hiệu [CI95] | Có giao / tổng |",
            "|---|---:|---|---|---:|---:|---:|", *rows, "",
            evidence]


def ablation_xband_components(folder, selection):
    """Display additive contributions at the full FOCUS target, retaining the source weights and shared roots."""
    rows, links, rosters = [], [], set()
    for family, slug in ABLATION_SLUGS.items():
        path = folder / f"full_vs_{slug.replace('-', '_')}.csv"
        required = dict(scope="FOCUS_union", comparison="matched_pq", control_family=family,
                        target_family=selection["selected_arm"].rpartition("_w")[0], n_sources=str(selection["n_sources"]),
                        n_pairs=str(selection["n_pairs"]), draws=str(selection["draws"]), seed=str(selection["seed"]))
        for r in optional_summary(path):
            if (any(r.get(k) != v for k, v in required.items()) or float(r["target_w"]) != selection["selected_w"]
                    or r["metric"] not in METRICS[1:]):
                continue
            xband = operating_effect(r, "xband_contribution", "xband_contribution")
            rest = operating_effect(r, "remaining_contribution", "remaining_contribution")
            contrast = operating_effect(r, "remaining_minus_xband", "remaining_minus_xband")
            rosters.add((int(r["xband_sources"]), int(r["xband_pairs"]), int(r["remaining_sources"]),
                         int(r["remaining_pairs"]), float(r["xband_weight"])))
            rows.append(f"| {ABLATION_LABELS[family]} | {r['metric']} | {float(r['target_pq']):.5f} | "
                        f"{xband} | {rest} | {contrast} | {r['supported_draws']} / {r['draws']} |")
            if r["metric"] == "mel_ssim":
                links.append(f"[Phân rã của C2 trước hệ {ABLATION_LABELS[family].lower()}]({report_link(path)})")
    if not rows:
        return []
    if len(rosters) != 1:
        raise ValueError("Inconsistent xband and remaining FOCUS rosters across the ablations")
    (xn, xp, rn, rp, share), = rosters
    overlap = xn + rn - selection["n_sources"]
    if xp + rp != selection["n_pairs"] or not 0 <= overlap <= min(xn, rn) or not 0 <= share <= 1:
        raise ValueError("Invalid source or variant counts in the xband partition")
    return ["", "#### Phần đóng góp của xband tại PQ toàn FOCUS", "",
            f"C2 tách {xp} biến thể xband đơn ({xn} bài) khỏi {rp} biến thể còn lại ({rn} bài). Có {overlap} bài "
            f"góp vào cả hai phần. Xband chiếm {share:.2%} trọng số khi cân đều {selection['n_sources']} bài. Mỗi chỉ số dùng cùng "
            "nghiệm PQ toàn panel và trọng số ban đầu cho cả hai phần. C2 tính CI95 của hiệu giữa hai đóng góp "
            "trên các lượt cùng có giao.", "",
            "| Đối chứng | Chỉ số | PQ toàn FOCUS | Đóng góp xband [CI95] | Đóng góp còn lại [CI95] | "
            "Còn lại trừ xband [CI95] | Có giao / tổng |",
            "|---|---|---:|---:|---:|---:|---:|", *rows, "", " · ".join(links)]


def ablation_vocal_groups(path, selection, operating_path):
    """Read contributions to the FOCUS mean separately from estimates averaged within each song group."""
    frozen = frozen_panel_points(operating_path, selection).get("FOCUS_union")
    if not frozen:
        return []
    required = dict(arm=selection["selected_arm"], freeze_commit=frozen["freeze_commit"], seed=frozen["seed"],
                    focus_sources=frozen["n_sources"], focus_pairs=frozen["n_pairs"], draws=frozen["draws"], focus_k4="MATCH")
    groups = {"vocal": "Có giọng", "instrumental": "Nhạc cụ"}
    rows = []
    for r in optional_summary(path):
        if (r.get("control") not in ABLATION_LABELS or r.get("metric") not in METRICS[1:] or r.get("label") not in groups
                or any(r.get(k) != v for k, v in required.items())):
            continue
        if not math.isclose(float(r["target_pq"]), float(frozen["target_pq"]), rel_tol=0, abs_tol=1e-10):
            raise ValueError("Vocal and instrumental contributions use a different FOCUS PQ")
        contribution = operating_effect(r, "contribution", "contribution")
        within = operating_effect(r, "within_delta", "within")
        rows.append(f"| {ABLATION_LABELS[r['control']]} | {r['metric']} | {groups[r['label']]} "
                    f"({r['source_count']}/{r['pair_count']}) | {contribution} | {within} | "
                    f"{r['supported_draws']} / {r['draws']} | {r['within_draws']} |")
    if not rows:
        return []
    return ["", "### Đóng góp của bài có giọng và bài nhạc cụ vào fidelity bản phối", "",
            "Các hiệu đều dùng PQ của toàn FOCUS. C3 chọn nghiệm riêng cho từng chỉ số trên toàn panel, "
            "rồi dùng chính nghiệm đó trong cả hai nhóm. Đóng góp giữ trọng số của nhóm trong FOCUS. "
            "Trung bình trong nhóm chia đóng góp cho tỷ trọng bài của nhóm trên từng lượt. "
            "Hai đóng góp cộng lại cho hiệu toàn FOCUS đã được kiểm ở C1-149. Các CI95 dùng lượt có giao PQ. "
            "Trung bình trong nhóm còn cần lượt lấy lại có ít nhất một bài thuộc nhóm ấy.", "",
            "| Đối chứng | Chỉ số | Nhóm (bài/cặp) | Đóng góp vào FOCUS [CI95] | Trung bình trong nhóm [CI95] | "
            "Có giao / tổng | Lượt cho trung bình nhóm |", "|---|---|---|---:|---:|---:|---:|", *rows, "",
            "FOCUS lấy cả bảy biến thể của bài có giọng và chỉ lấy các biến thể đơn đã chọn ở bài nhạc cụ. "
            f"Hai nhóm vì vậy cũng khác cơ cấu lỗi. [Phân rã bản phối của C3]({report_link(path)})"]


def e3_visqol_track_counts(folder, selection, operating_path):
    """Count tracks at each panel's mixture PQ using C2's delivered comparison."""
    path = folder / "result.json"
    if not path.is_file():
        return []
    result = json.loads(path.read_text())
    points = frozen_panel_points(operating_path, selection)
    if (result.get("status") != "COMPLETE_ROUND2_SOURCE_PAIRS" or result.get("control") != "e3"
            or result.get("selected_arm") != selection["selected_arm"] or result.get("selected_w") != selection["selected_w"]
            or result.get("seed") != selection["seed"]):
        return []
    rows = []
    for scope, label in (("DEV_FIT32", "DEV_FIT32"), ("FOCUS_union", "FOCUS/vocal"), ("vocal_panel", "Bản phối có giọng")):
        point = points.get(scope)
        panel = result["panels"].get(scope)
        if not point or not panel or point["freeze_commit"] != result.get("freeze_commit"):
            continue
        fixed = panel["same_w"].get("visqol", {})
        matched = panel["matched_panel_pq"].get("visqol", {})
        if any(r.get("status") != "COMPLETE" for r in (fixed, matched)):
            continue
        n, pairs = int(point["n_sources"]), int(point["n_pairs"])
        if any((r["evaluated_sources"], r["evaluated_pairs"]) != (n, pairs) for r in (fixed, matched)):
            continue
        if not math.isclose(matched["target_pq"], float(point["target_pq"]), abs_tol=1e-9, rel_tol=0):
            raise ValueError(f"ViSQOL track counts use a different target PQ for {scope}")
        rows.append(f"| {label} | {n} / {pairs} | {matched['target_pq']:.5f} | "
                    f"{fixed['favorable_sources']} / {n} | {matched['favorable_sources']} / {n} |")
    if not rows:
        return []
    return ["", "### Số bài có ViSQOL cao hơn E3", "",
            "C2 áp nghiệm của đường PQ trung bình từng panel cho mọi bài trong panel đó. "
            "Các số đếm thăm dò dùng bài làm đơn vị. Ba panel có bài trùng nhau.", "",
            "| Panel | Bài / cặp | PQ đích | Bài tăng ở cùng w / tổng | Bài tăng ở cùng PQ / tổng |",
            "|---|---:|---:|---:|---:|", *rows, "",
            f"[Điểm theo từng bài và nghiệm của đối chứng E3]({report_link(folder / 'paired_sources.csv')})"]


def frozen_bypass_quality(folder, selection, operating_path, fad_path):
    """Report on/off quality and track counts on the joint PQ and ViSQOL support."""
    summary = folder / "off_quality.csv"
    manifest = folder / "result.json"
    if not manifest.is_file():
        return []
    release = json.loads(manifest.read_text())
    if (release["status"] != "COMPLETE_FROZEN_OFF_QUALITY" or release["selected_w"] != selection["selected_w"]
            or release["seed"] != selection["seed"] or release["draws"] != selection["draws"]):
        return []

    points = frozen_panel_points(operating_path, selection)
    arm = selection["selected_arm"]
    bypass = arm.rsplit("_w", 1)[0] + "_w0000"
    names = {"FOCUS_union": "FOCUS", "DEV_FIT32": "DEV_FIT32", "vocal_panel": "Bản phối có giọng"}
    effects, counts = {}, {}
    for row in optional_summary(summary):
        scope = row["scope"]
        point = points.get(scope)
        if (scope not in names or not point or point["freeze_commit"] != release["freeze_commit"]
                or (row["system"], row["arm"], row["reference"], row["status"]) != ("prompt-vocal", arm, bypass, "FULL")
                or row["seed"] != point["seed"] or float(row["w"]) != selection["selected_w"]):
            continue
        n, pairs = point["n_sources"], point["n_pairs"]
        if (any(row[k] != n for k in ("n_sources", "target_sources", "pq_sources", "visqol_sources"))
                or row["n_pairs"] != pairs or row["target_pairs"] != pairs or row["draws"] != point["draws"]):
            raise ValueError(f"Inconsistent joint PQ and ViSQOL coverage on {scope}")
        if scope in effects:
            raise ValueError(f"Duplicate frozen on/off quality row for {scope}")
        scalar = [effect_interval(row, k, k + "_lo", k + "_hi") for k in ("delta_pq", "delta_visqol")]
        fad = "—"
        if row["fad_status"] == "COMPLETE":
            if (row["fad_n_sources"], row["fad_n_pairs"], row["fad_draws"]) != (n, pairs, point["draws"]):
                raise ValueError(f"Inconsistent paired FAD coverage on {scope}")
            fad = effect_interval(row, "fad_delta", "fad_lo", "fad_hi")
        label = f"| {names[scope]} ({n}/{pairs}) | "
        effects[scope] = label + " | ".join([*scalar, fad]) + " |"
        fields = ("visqol_up", "up_lower_pq", "up_preserved_pq")
        up, lower, preserved = (int(row[k]) for k in fields)
        ties = int(row["up_equal_pq"])
        if not (0 <= lower <= up <= int(n) and 0 <= ties <= preserved and lower + preserved == up):
            raise ValueError(f"Inconsistent ViSQOL and PQ track counts on {scope}")
        fractions = [
            f"{row[k]}/{n} · {float(row[k + '_pct']):.1f}% "
            f"[{float(row[k + '_pct_lo']):.1f}, {float(row[k + '_pct_hi']):.1f}]" for k in fields
        ]
        counts[scope] = label + " | ".join(fractions) + f" | {ties} |"
    if not effects:
        return []
    baseline_note = []
    for row in optional_summary(fad_path):
        if ("FOCUS_union" in effects and row["scope"] == "FOCUS_union" and row["arm"] == bypass
                and row["reference"] == "S" and row["design"] == "paired_variants_equal_source"
                and row["status"] == "COMPLETE"
                and all(row[k] == points["FOCUS_union"][k] for k in ("seed", "draws", "n_sources", "n_pairs"))):
            offset = effect_interval(row, "mean", "lo", "hi")
            baseline_note = ["", f"Trên FOCUS, C3 đo trực tiếp hiệu FAD-CLAP giữa hai mốc. "
                             f"Bản FLOAT ở w=0 trừ S đạt {offset}. "
                             f"[Hiệu và CI95 ghép theo bài của C3]({report_link(fad_path)})"]
            break
    w = f"{selection['selected_w']:.2f}".replace(".", ",")
    return ["", "### Chất lượng khi bật adapter trên cùng bộ giải mã", "",
            f"C2 so H-C1 ở w={w} với w=0 trên cùng latent và cùng quy trình xuất âm thanh FLOAT. "
            "Các biên bảo vệ ViSQOL và FAD-CLAP dùng bản SonicMaster phát hành S (PCM16) làm mốc. "
            "PQ và ViSQOL cao hơn là thuận lợi. FAD-CLAP thấp hơn là thuận lợi và được tính trên phân bố của cả panel.", "",
            "| Panel (bài/cặp) | ΔPQ [CI95] | ΔViSQOL [CI95] | ΔFAD-CLAP ghép [CI95] |",
            "|---|---:|---:|---:|", *(effects[s] for s in names if s in effects), *baseline_note, "",
            "C2 đếm các bài có đủ cả PQ và ViSQOL sau khi lấy trung bình các biến thể của từng bài. "
            "CI95 của tỷ lệ thăm dò lấy lại bài trong từng panel. Ba panel có bài trùng nhau.", "",
            "| Panel (bài/cặp) | Tăng ViSQOL · % [CI95] | Tăng ViSQOL, giảm PQ · % [CI95] | "
            "Tăng ViSQOL, giữ hoặc tăng PQ · % [CI95] | Trong cột trước, số bài giữ nguyên PQ |",
            "|---|---:|---:|---:|---:|", *(counts[s] for s in names if s in counts), "",
            f"[Hiệu bật trừ tắt và tỷ lệ theo bài]({report_link(summary)}) · "
            f"[Hiệu PQ và ViSQOL của từng bài]({report_link(folder / 'off_quality_sources.csv')})"]


def ablation_source_counts(jobs, selection, operating_path, out):
    """Use C2's per-track effects at the panel match and keep track counts separate from draw counts."""
    table, links, points, focus_counts = [], [], {}, {}
    frozen = frozen_panel_points(operating_path, selection)
    if "FOCUS_union" not in frozen:
        return []
    for family, slug in ABLATION_SLUGS.items():
        folder = jobs / f"c2-v34-r2-{slug}-source-pairs-r1/collected/round2-source-pairs"
        summary = folder / "result.json"
        if not summary.is_file():
            continue
        result = json.loads(summary.read_text())
        key = (result["status"], result["control"], result["selected_arm"], result["selected_w"], result["seed"])
        if (key != ("COMPLETE_ROUND2_SOURCE_PAIRS", slug, selection["selected_arm"], selection["selected_w"], selection["seed"])
                or result["freeze_commit"] != frozen["FOCUS_union"]["freeze_commit"]):
            continue
        for scope, label in (("FOCUS_union", "FOCUS/vocal"), ("DEV_FIT32", "DEV_FIT32"), ("vocal_panel", "Bản phối có giọng")):
            panel = result["panels"][scope]
            cells = []
            for mode in ("same_w", "matched_panel_pq"):
                r = panel[mode]
                both, n = r["both_higher_sources"], r["evaluated_sources"]
                cells.append(f"{both} / {n}" if both is not None and n else "—")
                lsd = r["lsd"]
                cells.append(f"{lsd['favorable_sources']} / {lsd['evaluated_sources']}"
                             if lsd["favorable_sources"] is not None and lsd["evaluated_sources"] else "—")
            table.append(f"| {label} ({panel['n_sources']}/{panel['n_pairs']}) | {ABLATION_LABELS[family]} | "
                         + " | ".join(cells) + " |")
        source_file = folder / "paired_sources.csv"
        links.append(f"[Kết quả theo bài trước hệ {ABLATION_LABELS[family].lower()}]({report_link(source_file)})")
        focus = result["panels"]["FOCUS_union"]["matched_panel_pq"]
        focus_counts[family] = (focus["both_higher_sources"], focus["lsd"]["favorable_sources"])
        values = {}
        for row in optional_summary(source_file):
            if (row["scope"], row["comparison"], row["control"]) != ("FOCUS_union", "matched_panel_pq", slug):
                continue
            if (float(row["target_w"]) != selection["selected_w"] or not row["delta_mel_ssim"] or not row["delta_mmsnr"]):
                continue
            if row["source_id"] in values or not math.isclose(float(row["panel_target_pq"]), focus["target_pq"], abs_tol=1e-10):
                raise ValueError(f"Incompatible FOCUS source rows for {slug}")
            values[row["source_id"]] = (float(row["delta_mel_ssim"]), float(row["delta_mmsnr"]))
        if values:
            count = sum(mel > 0 and snr > 0 for mel, snr in values.values())
            if len(values) != focus["evaluated_sources"] or count != focus["both_higher_sources"]:
                raise ValueError(f"Source-level fidelity counts differ from the {slug} summary")
            points[family] = sorted(values.values())
    if not table:
        return []
    lines = ["", "### Bao nhiêu bài cải thiện ở điểm vận hành của panel?", "",
             "C2 áp w của bản đầy đủ và nghiệm đối chứng mạnh nhất của từng chỉ số trên toàn panel cho từng bài. "
             "Mỗi bài đóng góp một lần. Hai cột fidelity đếm bài có cả Mel-SSIM và Multi-Mel-SNR cùng tăng. "
             "Hai cột LSD đếm bài có phổ gần bản sạch hơn.", "",
             "| Panel (bài/cặp) | Đối chứng | Cả hai fidelity tăng, cùng w | LSD giảm, cùng w | "
             "Cả hai fidelity tăng, cùng PQ panel | LSD giảm, cùng PQ panel |",
             "|---|---|---:|---:|---:|---:|", *table, "", " · ".join(links)]
    k4_path = operating_path.parent.parent / "sc203-c3-v34-hc1-ablation-source-counts-k4-r1/frozen_ablation_source_counts.csv"
    checked = set()
    for r in optional_summary(k4_path):
        ref = r["reference"]
        if (ref not in focus_counts or r["arm"] != selection["selected_arm"] or r["scope"] != "FOCUS_union"
                or (r["n_sources"], r["n_pairs"]) != (frozen["FOCUS_union"]["n_sources"], frozen["FOCUS_union"]["n_pairs"])
                or r["k4_status"] != "MATCH"):
            continue
        if (int(r["sign_mismatched_sources"]) or not math.isclose(float(r["target_pq"]), float(frozen["FOCUS_union"]["target_pq"]), abs_tol=1e-10)
                or (int(r["both_higher_sources"]), int(r["lower_lsd_sources"])) != focus_counts[ref]):
            raise ValueError("The FOCUS source counts differ from C3's independent recomputation")
        checked.add(ref)
    if checked == ABLATION_LABELS.keys():
        lines.extend(("", "C1-151 hoàn tất. C3 tính lại bốn số đếm ở cùng PQ trên FOCUS từ điểm gốc. "
                      f"Dấu của ba chỉ số khớp theo từng bài và đối chứng. [Kiểm độc lập C1-151]({report_link(k4_path)})"))
    if points:
        figure = "P1_ABLATION_SOURCES.png"
        fig, axes = plt.subplots(1, len(points), figsize=(4.2 * len(points), 3.5), sharex=True, sharey=True, squeeze=False)
        for ax, (family, values) in zip(axes[0], points.items()):
            xs, ys = zip(*values)
            ax.axhline(0, color="#818a90", lw=.9)
            ax.axvline(0, color="#818a90", lw=.9)
            ax.scatter(xs, ys, color="#176a67", edgecolor="white", linewidth=.45, s=33, alpha=.85)
            ax.set_title(ABLATION_LABELS[family], fontsize=11)
            ax.set_xlabel("ΔMel-SSIM")
            ax.spines[["right", "top"]].set_visible(False)
        axes[0, 0].set_ylabel("ΔMulti-Mel-SNR, dB")
        fig.suptitle("Hiệu của bản đầy đủ trên từng bài ở cùng PQ toàn FOCUS")
        fig.tight_layout()
        fig.savefig(out / figure, dpi=150, bbox_inches="tight", pad_inches=.14)
        plt.close(fig)
        lines.extend(("", f"![Hiệu của từng bài FOCUS tại PQ của panel]({figure})", "",
                      "Mỗi chấm là một bài ở nghiệm của panel gốc. Hai hình dùng chung thang đo. "
                      "Góc trên bên phải chứa các bài có cả hai fidelity cao hơn đối chứng. "
                      "Trong C1-149, mỗi lượt bootstrap dựng lại nghiệm và so sánh trung bình trên các bài được lấy lại."))
    return lines


def ablation_pq_support(folder, selection, operating_path, *, quality_folder=None):
    """Read the joint PQ crossing counts and the single-xband strength ranges from C2."""
    path, manifest = folder / "pq_support.csv", folder / "result.json"
    points = frozen_panel_points(operating_path, selection)
    if not manifest.is_file() or "FOCUS_union" not in points:
        return []
    release = json.loads(manifest.read_text())
    if (release["status"] != "COMPLETE_PAIRED_PQ_SUPPORT" or release["freeze_commit"] != points["FOCUS_union"]["freeze_commit"]
            or release["seed"] != selection["seed"] or release["draws"] != selection["draws"]):
        return []
    names = {"FOCUS_union": "FOCUS", "DEV_FIT32": "DEV_FIT32", "vocal_panel": "Bản phối có giọng",
             "locked_single_xband": "Xband đơn"}
    table, xband, support_rows = {}, [], {}
    for row in optional_summary(path):
        scope = row["scope"]
        if (scope not in names or row["seed"] != str(release["seed"]) or float(row["target_w"]) != selection["selected_w"]
                or int(row["pq_draws"]) != release["draws"]):
            continue
        if scope in points and (any(row[k] != points[scope][k] for k in ("n_sources", "n_pairs"))
                                or not math.isclose(float(row["target_pq"]), float(points[scope]["target_pq"]),
                                                    rel_tol=0, abs_tol=1e-9)):
            raise ValueError(f"Wrong frozen population or target PQ for {scope}")
        both, only_no_labels, only_no_stem, neither = (
            int(row[k]) for k in ("both_pq_draws", "only_no_prompt", "only_no_vocal", "neither"))
        draws = release["draws"]
        partition = (both, only_no_labels, only_no_stem, neither)
        if scope in table or min(partition) < 0 or sum(partition) != draws:
            raise ValueError(f"Inconsistent joint PQ support on {scope}")
        strengths = []
        for control, label, only in (("no_prompt", "Bỏ nhãn", only_no_labels), ("no_vocal", "Bỏ stem", only_no_stem)):
            matches = both + only
            if (row[control + "_pq_grid_sources"] != row["n_sources"]
                    or int(row[control + "_no_crossing_draws"]) + matches != draws):
                raise ValueError(f"Inconsistent PQ support for {control} on {scope}")
            roots = json.loads(row[control + "_point_w_intervals"])
            strengths.append(", ".join(f"{a:.5f}" if a == b else f"{a:.5f}–{b:.5f}" for a, b in roots) or "—")
            if scope == "locked_single_xband" and matches:
                intervals = []
                for end in ("first", "last"):
                    prefix = f"{control}_conditional_{end}_w_"
                    intervals.append(f"[{float(row[prefix + 'lo']):.5f}, {float(row[prefix + 'hi']):.5f}]")
                xband.append(f"| {label} | {matches}/{draws} | {row[control + '_multiple_component_draws']} | "
                             + " | ".join(intervals) + " |")
        table[scope] = (f"| {names[scope]} ({row['n_sources']}/{row['n_pairs']}) | {float(row['target_pq']):.5f} | "
                        f"{strengths[0]} | {strengths[1]} | {both} | {only_no_labels} | {only_no_stem} | {neither} |")
        support_rows[scope] = row
    if not table:
        return []
    lines = ["", "### Bao nhiêu lượt khớp được PQ của cả hai đối chứng?", "",
             "C2 dùng cùng các bài trong mỗi lượt để tìm w khớp PQ của H-C1 trên lưới của từng đối chứng. "
             f"Bốn cột cuối chia đủ {release['draws']} lượt của từng panel theo hệ đạt đích. "
             "Hai cột w ghi mọi nghiệm trên đường PQ trung bình của panel.", "",
             "| Panel (bài/cặp) | PQ đích | w bỏ nhãn | w bỏ stem | Cả hai | Chỉ bỏ nhãn | Chỉ bỏ stem | Thiếu cả hai |",
             "|---|---:|---:|---:|---:|---:|---:|---:|", *(table[s] for s in names if s in table)]
    if xband:
        lines.extend(("", "Trên xband đơn, một lượt có thể cho nhiều nghiệm rời nhau. CI95 của w nhỏ nhất và lớn nhất "
                      "dùng các lượt có giao của riêng từng đối chứng.", "",
                      "| Đối chứng | Lượt có giao / tổng | Lượt có nhiều nghiệm rời | CI95 của w nhỏ nhất | CI95 của w lớn nhất |",
                      "|---|---:|---:|---:|---:|", *xband))
    lines.extend(("", f"[Độ phủ và các nghiệm PQ do C2 giao]({report_link(path)})"))
    if quality_folder is None or not (quality_folder / "result.json").is_file():
        return lines
    quality_file = quality_folder / "joint_visqol.csv"
    quality = json.loads((quality_folder / "result.json").read_text())
    if (quality["status"] != "COMPLETE_PAIRED_QUALITY_PROFILE" or quality["selected_w"] != selection["selected_w"]
            or any(quality[k] != release[k] for k in ("seed", "draws", "freeze_commit"))):
        return lines
    joint = {}
    for row in optional_summary(quality_file):
        scope = row["scope"]
        if scope not in support_rows or row["status"] != "COMPLETE" or float(row["target_w"]) != selection["selected_w"]:
            continue
        support = support_rows[scope]
        fields = ("seed", "n_sources", "n_pairs", "pq_draws", "both_pq_draws", "only_no_prompt", "only_no_vocal", "neither")
        if (any(row[k] != support[k] for k in fields) or not math.isclose(float(row["target_pq"]), float(support["target_pq"]), abs_tol=1e-10, rel_tol=0)
                or (row["joint_quality_sources"], row["joint_quality_pairs"], row["quality_draws"]) !=
                   (support["n_sources"], support["n_pairs"], support["pq_draws"])):
            raise ValueError(f"Joint ViSQOL and PQ use different populations or draws on {scope}")
        wins, matches, draws = (int(row[k]) for k in ("wins_against_both", "both_pq_draws", "quality_draws"))
        if scope in joint or not 0 <= wins <= matches <= draws:
            raise ValueError(f"Invalid joint ViSQOL counts for {scope}")
        effect = effect_interval(row, "delta_visqol", "conditional_lo", "conditional_hi")
        joint[scope] = (f"| {names[scope]} ({row['n_sources']}/{row['n_pairs']}) | {float(row['target_pq']):.5f} | "
                        f"{effect} | {matches}/{draws} | {wins}/{draws} |")
    if joint:
        lines.extend(("", "#### ViSQOL so với đối chứng mạnh hơn ở cùng PQ", "",
                      "Trong mỗi lượt lấy lại bài có giao chung, C2 chọn ViSQOL cao nhất trên các nghiệm của mỗi đối chứng, "
                      "rồi lấy H-C1 trừ giá trị cao hơn giữa hai đối chứng. CI95 thăm dò dùng các lượt có giao chung. "
                      "Số lượt H-C1 cao hơn cả hai dùng toàn bộ lượt lấy lại bài làm mẫu số.", "",
                      "| Panel (bài/cặp) | PQ đích | ΔViSQOL, MOS-LQO [CI95 có điều kiện] | Cùng có giao / tổng | Cao hơn cả hai / tổng |",
                      "|---|---:|---:|---:|---:|", *(joint[s] for s in names if s in joint), "",
                      f"[Hiệu chung và CI95 do C2 tính trên cùng lượt bài]({report_link(quality_file)})"))
    return lines


def frozen_label_gates(folder, selection, operating_path):
    """Describe the measured label response of the five frozen sigmoid gates."""
    path, manifest = folder / "gate_response.csv", folder / "result.json"
    points = frozen_panel_points(operating_path, selection)
    focus = points.get("FOCUS_union")
    if not focus or not path.is_file() or not manifest.is_file():
        return []
    result = json.loads(manifest.read_text())
    if (result["status"] != "COMPLETE_FROZEN_LABEL_GATES" or result["freeze_commit"] != focus["freeze_commit"]
            or result["selected_w"] != selection["selected_w"] or result["seed"] != selection["seed"]
            or result["draws"] != selection["draws"]
            or result["training"]["prompt-vocal"]["checkpoint_sha256"] != selection["checkpoint_sha256"]):
        return []
    names = {"FOCUS_union": "FOCUS", "DEV_FIT32": "DEV_FIT32", "vocal_panel": "Bản phối có giọng",
             "single_dark": "Dark", "single_xband": "Xband", "single_comp": "Comp", "single_volume": "Volume"}
    cells = {}
    for r in optional_summary(path):
        scope, layer = r["scope"], r["layer"]
        if scope not in names or r["unit"] != "gate_percentage_points" or r["seed"] != focus["seed"] or r["draws"] != focus["draws"]:
            continue
        if layer != "mean_of_five" and (scope != "FOCUS_union" or layer not in ("0", "1", "2", "3", "4")):
            continue
        if scope in points and any(r[k] != points[scope][k] for k in ("n_sources", "n_pairs")):
            raise ValueError(f"Unexpected gate-response population for {scope}")
        key = scope, layer
        if key in cells:
            raise ValueError(f"Duplicate label gate response for {scope}, {layer}")
        cells[key] = r
    aggregate = cells.get(("FOCUS_union", "mean_of_five"))
    if not aggregate:
        return []
    rows = []
    ordered = [(scope, "mean_of_five") for scope in names] + [("FOCUS_union", str(i)) for i in range(5)]
    for scope, layer in ordered:
        r = cells.get((scope, layer))
        if not r:
            continue
        effects = [effect_interval(r, k, k + "_lo", k + "_hi", digits=3)
                   for k in ("within_signed", "within_abs", "vs_no_prompt_abs")]
        label = "Trung bình năm tầng" if layer == "mean_of_five" else str(int(layer) + 1)
        rows.append(f"| {names[scope]} | {label} | {r['n_sources']}/{r['n_pairs']} | " + " | ".join(effects) + " |")
    w = selection["selected_w"]
    effect, lo, hi = (w * float(aggregate[k]) for k in ("within_abs", "within_abs_lo", "within_abs_hi"))
    return ["", "### Nhãn lỗi thay đổi hệ số cổng trong decoder bao nhiêu?", "",
            "Trong checkpoint H-C1, C2 so hệ số sigmoid g(t) với g(0) khi thay nhãn thật bằng vector 0. "
            "Cột cuối lấy độ chênh tuyệt đối so với hệ số hằng của bản bỏ nhãn được huấn luyện riêng. "
            "Đơn vị là điểm phần trăm của hệ số. C2 lấy trị tuyệt đối ở từng tầng và từng biến thể trước khi "
            "cân đều các tầng và các bài. CI95 lấy lại bài. Các biến thể mang cùng một nhãn đơn cho cùng giá trị g(t).", "",
            "| Panel | Tầng | Bài/cặp | g(t) trừ g(0) [CI95] | Độ dịch tuyệt đối [CI95] | Chênh tuyệt đối so bản bỏ nhãn [CI95] |",
            "|---|---|---:|---:|---:|---:|", *rows, "",
            f"Ở w={w:g}, hệ số nhân phần dư là w × g(t). Trên FOCUS, thay vector 0 bằng nhãn thật làm hệ số "
            f"nhân dịch tuyệt đối trung bình {effect:.3f} [{lo:.3f}, {hi:.3f}] điểm phần trăm. "
            "Bảng này mô tả cơ chế trên DEV_FIT. Các hiệu âm thanh của hai ablation được đo ở các bảng ghép theo bài.",
            "", f"[Hệ số của từng tầng và CI95 do C2 giao]({report_link(path)})"]


def ablation_error_table(path, selection, fixed_refs, paired):
    """Show source-paired fixed-strength contrasts for the four locked attributes and raw KL."""
    attr_path = path.with_name("e3_type_errors.csv")
    results = {}
    for r in optional_summary(attr_path):
        metric, ref = r.get("metric"), r.get("reference")
        if (metric not in FOCUS_TYPE_ERRORS or r.get("scope") != "locked_single" or r.get("label") != FOCUS_TYPE_ERRORS[metric]
                or ref not in fixed_refs or r.get("arm") != selection["selected_arm"] or r.get("seed") != str(selection["seed"])):
            continue
        n = int(r["n_sources"])
        if not n:
            continue
        if (not 0 < n <= int(r["target_sources"]) or not n <= int(r["n_pairs"]) <= int(r["target_pairs"])
                or int(r["draws"]) != (selection["draws"] if n > 1 else 0)):
            raise ValueError(f"Inconsistent source coverage for {metric} and {ref}")
        if (metric, ref) in results:
            raise ValueError(f"Duplicate fixed-strength error contrast for {metric} and {ref}")
        results[metric, ref] = r
    links = [f"[Sai số trên các biến thể đơn]({report_link(attr_path)})"] if results else []
    for ref in fixed_refs:
        if ("FOCUS_union", ref, "kl") in paired:
            results["kl", ref] = paired["FOCUS_union", ref, "kl"]
    if any(("kl", ref) in results for ref in fixed_refs):
        links.append(f"[KL ghép trên FOCUS]({report_link(path)})")
    if not results:
        return []
    table = []
    for metric, name in {**FOCUS_TYPE_ERRORS, "kl": "KL thô"}.items():
        rows = [results.get((metric, ref)) for ref in fixed_refs]
        sizes = {(r["target_sources"], r["target_pairs"]) for r in rows if r}
        if not sizes:
            continue
        if len(sizes) != 1:
            raise ValueError(f"Different target panels for the fixed-strength {metric} contrasts")
        (n, pairs), = sizes
        field = "mean_delta" if metric == "kl" else "delta_error"
        effects = [fixed_source_interval(r, field, digits=7) for r in rows]
        label = "xband (sai số cosin)" if name == "xband" else name
        table.append(f"| {label} | {n} / {pairs} | " + " | ".join(effects) + " |")
    k4_path = path.parent.parent / "sc203-c3-v34-hc1-attribute-ablations-k4-r1/frozen_ablation_attributes_k4.csv"
    confirmed = {(r["metric"], r["reference"], r["n_sources"], r["n_pairs"]) for r in optional_summary(k4_path)
                 if r["arm"] == selection["selected_arm"] and r["checkpoint_sha256"] == selection["checkpoint_sha256"]
                 and r["seed"] == str(selection["seed"]) and r["k4_status"] == "MATCH"
                 and Path(r["published_ref"]).name == path.parent.name}
    reported = {(m, ref, r["n_sources"], r["n_pairs"]) for (m, ref), r in results.items()}
    verification = (f"C3 đã tính lại {len(reported)}/{len(reported)} hiệu và CI95 từ điểm gốc. "
                    if reported <= confirmed else "")
    if verification:
        links.append(f"[Kiểm độc lập C1-150]({report_link(k4_path)})")
    return ["", "#### Sai số theo loại lỗi và KL khi thêm từng đầu vào", "",
            f"Cả hai hệ trong mỗi phép so đều dùng w={selection['selected_w']:g}. Hiệu dương nghĩa là "
            "sai số thuộc tính hoặc KL tăng ở bản đầy đủ. Mỗi loại lỗi dùng các biến thể đơn đã khóa. "
            "CI95 riêng từng chỉ số lấy lại bài trong chính nhóm đó. KL dùng hợp FOCUS/vocal. "
            "Nếu chỉ một phần nhóm có điểm, ô ghi số bài/cặp đã dùng.", "",
            "| Chỉ số | Bài / cặp đích | Thêm nhãn khi giữ stem [CI95] | Thêm stem khi giữ nhãn [CI95] |",
            "|---|---:|---:|---:|", *table, "",
            verification + "Luật G1 dùng hệ tham chiếu S cho bốn sai số và KL. "
            + " · ".join([*links, "[Luật G1](../v33/G1_RULE.md)"])]


def fixed_ablation_fad(path, selection, fixed_refs, panels, *, verified=False):
    """Read C3's direct differences of FAD-CLAP on the same whole-panel resamples."""
    cells = {}
    for r in optional_summary(path):
        scope, ref = r.get("scope"), r.get("reference")
        if (scope not in panels or ref not in fixed_refs or r.get("arm") != selection["selected_arm"]
                or r.get("design") != "paired_variants_equal_source" or r.get("seed") != str(selection["seed"])):
            continue
        if verified and (r.get("checkpoint_sha256") != selection["checkpoint_sha256"]
                         or float(r.get("weight") or -1) != selection["selected_w"]
                         or r.get("metric") != "fad_clap" or r.get("comparison") != "same_w"
                         or r.get("k4_status") not in ("MATCH", "PENDING_QUALITY")):
            continue
        _, target, total = panels[scope]
        n, pairs, draws = (int(r[k]) for k in ("n_sources", "n_pairs", "draws"))
        if ((int(r["target_sources"]), int(r["target_pairs"])) != (target, total) or not 0 <= n <= target
                or not n <= pairs <= min(7 * n, total - (target - n))):
            raise ValueError(f"Invalid FAD coverage on {scope} for {ref}")
        if r["status"] == "COMPLETE":
            if (n, pairs, draws) != (target, total, selection["draws"]) or not all(r[k] for k in ("mean", "lo", "hi")):
                raise ValueError(f"Incomplete paired FAD marked COMPLETE on {scope} for {ref}")
        elif r["status"] == "INSUFFICIENT_COMPLETE_SOURCES":
            if n == target or draws or any(r[k] for k in ("mean", "lo", "hi")):
                raise ValueError(f"Unexpected estimate for incomplete paired FAD on {scope} for {ref}")
        else:
            continue
        key = scope, ref, "fad_clap"
        if key in cells:
            raise ValueError(f"Duplicate fixed-strength FAD on {scope} for {ref}")
        cells[key] = dict(r, mean_delta=r["mean"])
    return cells if any(int(r["n_sources"]) for r in cells.values()) else {}


def ablation_scalar_cells(path, selection, panels, refs, metrics):
    cells = {}
    for row in optional_summary(path):
        scope, ref, metric = row.get("scope"), row.get("reference"), row.get("metric")
        if (scope not in panels or ref not in refs or metric not in metrics or row.get("label")
                or row.get("arm") != selection["selected_arm"] or row.get("seed") != str(selection["seed"])
                or not int(row["n_sources"])):
            continue
        _, size, pairs = panels[scope]
        n, count = int(row["n_sources"]), int(row["n_pairs"])
        if ((int(row["target_sources"]), int(row["target_pairs"])) != (size, pairs)
                or not 1 <= n <= size or not n <= count <= pairs
                or int(row["draws"]) != (selection["draws"] if n >= 2 else 0)):
            raise ValueError(f"Unexpected ablation target panel for {scope}")
        if metric == "visqol" and not ref.endswith("_AT_MATCHED_PQ"):
            if (not row["mean_delta"] or not math.isfinite(float(row["mean_delta"]))
                    or not n <= count <= min(7 * n, pairs - (size - n)) or (n == size) != (count == pairs)
                    or bool(row["lo"]) != (n > 1) or bool(row["hi"]) != (n > 1)):
                raise ValueError(f"Incomplete fixed-strength ViSQOL on {scope} for {ref}")
            if n > 1:
                lo, hi = float(row["lo"]), float(row["hi"])
                if not (math.isfinite(lo) and math.isfinite(hi) and lo <= hi):
                    raise ValueError(f"Invalid fixed-strength ViSQOL interval on {scope} for {ref}")
        key = (scope, ref, metric)
        if key in cells:
            raise ValueError(f"Duplicate ablation contrast for {key}")
        cells[key] = row
    return cells


def frozen_ablations(path, selection, *, quality_folder=None, scalar_path=None, published_scalars=()):
    """Read fixed-strength and matched-PQ comparisons for C2's two trained ablations."""
    panels = {"FOCUS_union": ("FOCUS/vocal", selection["n_sources"], selection["n_pairs"]),
              "DEV_FIT32": ("DEV_FIT32", 32, 224), "vocal_panel": ("Bản phối có giọng", 17, 119)}
    arm = selection["selected_arm"]
    suffix = arm[arm.rindex("_w"):]
    fixed_refs = [family + suffix for family in ABLATION_LABELS]
    refs = set(fixed_refs) | {family + "_AT_MATCHED_PQ" for family in ABLATION_LABELS}
    cells = ablation_scalar_cells(path, selection, panels, refs, (*METRICS, "visqol", "kl"))
    quality_folder = quality_folder or path.parent
    scalar_sources = [*published_scalars, quality_folder / "e3_paired.csv"]
    if scalar_path is not None:
        scalar_sources.append(scalar_path)
    sources_by_cell = {}
    for quality_csv in dict.fromkeys(scalar_sources):
        if quality_csv.resolve() == path.resolve() and quality_csv != scalar_path:
            continue
        extra = ablation_scalar_cells(quality_csv, selection, panels, fixed_refs, ("visqol",))
        if quality_csv == scalar_path and not extra:
            raise ValueError(f"No measured fixed-strength ViSQOL for the frozen ablations in {scalar_path}")
        for key, row in extra.items():
            previous = cells.get(key)
            if previous and (previous["n_sources"], previous["n_pairs"]) == (previous["target_sources"], previous["target_pairs"]):
                continue
            cells[key] = row
            sources_by_cell[key] = quality_csv
    same_w, matched_pq = [], []
    checked_fad = quality_folder / "frozen_ablation_fad_k4.csv"
    fad_file = quality_folder / "fad32.csv"
    if checked_fad.is_file():
        fad_file = checked_fad
    elif not fad_file.is_file():
        fad_file = path.with_name("fad32.csv")
    cells.update(fixed_ablation_fad(fad_file, selection, fixed_refs, panels, verified=fad_file == checked_fad))
    available_fixed = {metric for _, ref, metric in cells if ref in fixed_refs}
    fixed_metrics = (*METRICS, *(metric for metric in ("visqol", "fad_clap") if metric in available_fixed))
    for scope, (panel, size, pairs) in panels.items():
        for family, label in ABLATION_LABELS.items():
            fixed = [cells.get((scope, family + suffix, metric)) for metric in fixed_metrics]
            if any(fixed):
                effects = [fixed_source_interval(r) for r in fixed]
                same_w.append(f"| {panel} ({size}/{pairs}) | {label} | " + " | ".join(effects) + " |")
            ref = family + "_AT_MATCHED_PQ"
            mel, snr = (cells.get((scope, ref, metric)) for metric in METRICS[1:])
            if not mel or not snr:
                continue
            shared = ("n_sources", "n_pairs", "target_pq", "grid_points", "draws", "supported_draws", "undefined_draws",
                      "joint_supported_draws", "joint_wins", "status")
            if any(mel[k] != snr[k] for k in shared) or mel["grid_points"] != "5":
                raise ValueError(f"Ablation fidelities use different draws or curves for {scope} {label}")
            draws, support, missing = (int(mel[k]) for k in ("draws", "supported_draws", "undefined_draws"))
            wins = int(mel["joint_wins"] or 0)
            if not (0 <= wins <= support <= draws and support + missing == draws and int(mel["joint_supported_draws"]) == support):
                raise ValueError(f"Inconsistent ablation crossing counts for {scope} {label}")
            effects = [effect_interval(r, "mean_delta", "conditional_lo", "conditional_hi") for r in (mel, snr)]
            counts = f"{support} / {draws} | {missing} | {wins} / {draws}" if draws else "— | — | —"
            matched_pq.append(f"| {panel} | {mel['n_sources']} / {mel['n_pairs']} | {label} | "
                              f"{float(mel['target_pq']):.5f} | {effects[0]} | {effects[1]} | {counts} |")
    errors = ablation_error_table(path, selection, fixed_refs, cells)
    if not same_w and not matched_pq and not errors:
        return [], {}
    lines = ["", "### Đóng góp của nhãn lỗi và nhánh giọng ở điểm đã khóa", "",
             f"Mỗi hiệu lấy prompt-vocal w={selection['selected_w']:g} trừ hệ bỏ một đầu vào. "
             "Cả ba hệ dùng cùng latent mà SonicMaster sinh từ bản phối X và văn bản hướng dẫn của từng biến thể. "
             "Bản bỏ nhãn đặt vector nhãn lỗi ở decoder bằng 0 và giữ stem. Bản bỏ stem giữ bản phối X và nhãn lỗi ở decoder. "
             "[Hai đường đưa thông tin vào hệ](../lanes/c2/METHOD_DRAFT_v33.md)"]
    if same_w:
        lines.extend(("", "Ở cùng w, mỗi ô ghi hiệu [CI95 theo bài]. Nếu chỉ một phần panel có điểm, "
                      "số bài/cặp dùng cho ô đó nằm trong ngoặc.", "",
                      "| Panel (bài/cặp đích) | Đối chứng | ΔPQ | ΔMel-SSIM | ΔMulti-Mel-SNR, dB |"
                      + (" ΔViSQOL |" if "visqol" in fixed_metrics else "")
                      + (" ΔFAD-CLAP |" if "fad_clap" in fixed_metrics else ""),
                      "|---|---|" + "---:|" * len(fixed_metrics), *same_w))
        if sources_by_cell:
            links = [f"[Hiệu ViSQOL ghép ở cùng w của C3]({report_link(p)})" for p in dict.fromkeys(sources_by_cell.values())]
            lines.extend(("", "Các ô ViSQOL bổ sung dùng hiệu, CI95 và số bài/cặp trong cùng một hàng của đợt đo chất lượng. "
                          + " · ".join(links)))
        if "fad_clap" in fixed_metrics:
            lines.extend(("", "ΔFAD-CLAP lấy chênh lệch giữa hai khoảng cách đến phân bố bản sạch. C3 tính lại "
                          "cả hai khoảng cách trên cùng lượt lấy lại bài. Giá trị âm là thuận lợi. Ô thiếu "
                          "embedding ghi độ phủ và để trống ước lượng. "
                          f"[{'Hiệu FAD do C3 tính lại độc lập' if fad_file == checked_fad else 'Hiệu FAD ghép ở cùng w'}]"
                          f"({report_link(fad_file)})"))
    lines.extend(errors)
    if matched_pq:
        lines.extend(("", "#### Fidelity của bản phối ở cùng PQ", "",
                      "C3 tìm mọi giao điểm trên năm mức w của riêng từng hệ bỏ đầu vào và lấy fidelity "
                      "cao nhất cho từng chỉ số. Hiệu điểm để trống nếu đường trung bình thiếu giao. CI95 dùng các lượt "
                      "có giao. Số lượt cả hai hiệu cùng dương dùng toàn bộ lượt lấy lại bài.", "",
                      "| Panel | Bài / cặp | Đối chứng | PQ đích | ΔMel-SSIM [CI95] | ΔMulti-Mel-SNR, dB [CI95] | "
                      "Có giao / tổng | Thiếu giao | Cùng dương / tổng |",
                      "|---|---:|---|---:|---:|---:|---:|---:|---:|", *matched_pq))
    full_focus = {(ref, metric): r for (scope, ref, metric), r in cells.items()
                  if scope == "FOCUS_union" and metric in METRICS[1:]
                  and (int(r["n_sources"]), int(r["n_pairs"])) == (selection["n_sources"], selection["n_pairs"])
                  and (r["mean_delta"] or r.get("conditional_lo"))}
    if (same_w or matched_pq) and path.is_file():
        lines.extend(("", f"[Hiệu theo nguồn và mọi nghiệm của đường trung bình do C3 giao]({report_link(path)})"))
    return lines, full_focus


def frozen_pq_profile(path, selection):
    """Show the single PQ guard on the represented label profiles, under the design assumption."""
    required = dict(arm=selection["selected_arm"], checkpoint_sha256=selection["checkpoint_sha256"],
                    reference="DFT0_SONIC", dft0_w="1", population="GATE_REPRESENTED_PROFILES",
                    singleton_sd_multiplier="1", alternative="ZERO", true_delta="0.0",
                    model="IID_NORMAL_MATCHED_MOMENTS", mean_ci="FIXED_LABEL_COUNTS_SINGLETON_CENTERS",
                    mean_ci_draws=str(selection["draws"]), mean_ci_seed=str(selection["seed"]), k4_status="MATCH")
    rows = [r for r in optional_summary(path) if all(r.get(k) == v for k, v in required.items())
            and r["n_planned"] == r["represented_sources"]]
    if not rows:
        return []
    row, = rows
    effect = effect_interval(row, "mean", "mean_lo", "mean_hi")
    return ["", "#### Độ nhạy của riêng phép kiểm PQ theo cơ cấu nhãn", "",
            f"Trên {row['n_fit']} bài FIT/{row['n_pairs']} cặp, cân theo nhãn của {row['represented_sources']}/"
            f"{row['gate_sources']} nguồn GATE có đại diện cho ΔPQ H-C1 trừ DFT0 bằng {effect}. CI95 giữ cố định "
            f"số nguồn đích từng ô và tâm của {row['singleton_profiles']} ô chỉ có một bài FIT "
            f"({row['singleton_target']} nguồn đích). Còn {row['missing_sources']} nguồn thuộc ô vắng ở FIT.", "",
            f"Nếu ΔPQ thật bằng 0 và SD của ô đơn bằng SD gộp, power của riêng kiểm không kém hơn là "
            f"{float(row['power']):.2%} ở n={row['n_planned']} (biên {float(row['ni_lower']):g}, "
            f"α một phía {float(row['one_sided_alpha']):g}). "
            f"[Mọi giả định về hiệu thật và SD của ô đơn]({report_link(path)})"]


def frozen_vocal_reference(path, mix_path, selection):
    """Show the blend vocal reference at the selected candidate's whole-mix PQ."""
    shared = {"scope": "vocal_panel", "n_sources": "17", "n_pairs": "119",
              "seed": str(selection["seed"]), "draws": str(selection["draws"])}
    required = dict(shared, reference="BLEND_AT_MATCHED_PQ", nodes="16", target_arm=selection["selected_arm"])
    controls = {}
    for row in optional_summary(path):
        if row.get("k4_status") != "MATCH" or any(row.get(k) != v for k, v in required.items()):
            continue
        model = row["model"]
        if model not in SEPARATORS:
            continue
        if model in controls:
            raise ValueError(f"Duplicate frozen vocal reference for {model}")
        controls[model] = row
    if not controls:
        return []
    r = next(iter(controls.values()))
    matched, missing, wins, draws = (int(r[k]) for k in ("supported_draws", "missing_draws", "mix_joint_wins", "draws"))
    common = ("target_mix_pq", "alpha_intervals", "point_supported", "supported_draws", "missing_draws", "mix_joint_wins")
    if (not 0 <= wins <= matched <= draws or missing != draws - matched
            or any(row[k] != r[k] for row in controls.values() for k in common)):
        raise ValueError("Vocal reference rows disagree on the common blend match or draw counts")
    roots = json.loads(r["alpha_intervals"])
    alphas = ", ".join(f"{a:.5f}" if a == b else f"{a:.5f}–{b:.5f}" for a, b in roots)
    matching = f"Đường blend trung bình có nghiệm α={alphas}." if roots else "Đường blend trung bình thiếu giao."
    lines = ["", "### Giọng của blend tại PQ bản phối của prompt-vocal", "",
             f"Trên 17 bài DEV_FIT có giọng (119 cặp), prompt-vocal w={selection['selected_w']:g} có PQ bản phối "
             f"{float(r['target_mix_pq']):.5f}. {matching} Trong {draws} lượt lấy lại bài, có {matched} lượt khớp PQ "
             f"và {missing} lượt thiếu giao. Mỗi bộ tách dùng nghiệm có khoảng cách stem blend đến stem sạch nhỏ nhất.", "",
             "R là phần khoảng cách của S vượt sàn bộ tách mà blend thu hẹp. C3 cân đều các bài, rồi lấy tỷ số "
             "giữa hai trung bình. CI95 dùng các lượt có giao. CI95 của R cần mẫu số dương trong mọi lượt đó.", "",
             "| Bộ tách · 17 bài / 119 cặp | Khoảng cách stem blend đến stem sạch [CI95] | R của blend, % [CI95] |",
             "|---|---:|---:|"]
    for model, label in SEPARATORS.items():
        if model not in controls:
            continue
        row = controls[model]
        distance = f"{float(row['blend_distance']):.5f}" if row["blend_distance"] else "—"
        lo, hi = row["conditional_lo_distance"], row["conditional_hi_distance"]
        interval = f"[{float(lo):.5f}, {float(hi):.5f}]" if lo and hi else "[—]"
        bad = int(row["undefined_den_on_supported_draws"])
        if not 0 <= bad <= matched or (bad and (row["conditional_lo_recovery"] or row["conditional_hi_recovery"])):
            raise ValueError(f"Incompatible vocal recovery interval for {model}")
        recovery = stem_recovery_interval(row, "blend_recovery")
        if bad:
            recovery += f" ({bad} lượt mẫu số ≤ 0)"
        lines.append(f"| {label} | {distance} {interval} | {recovery} |")
    lines.extend(("", f"[Đối chứng giọng đã kiểm độc lập]({report_link(path)})"))
    mix_key = dict(shared, arm=selection["selected_arm"], checkpoint_sha256=selection["checkpoint_sha256"], k4_status="MATCH")
    mix_rows = [row for row in optional_summary(mix_path) if all(row.get(k) == v for k, v in mix_key.items())]
    if mix_rows:
        mix, = mix_rows
        if (int(mix["joint_wins"]) != wins or int(mix["supported_draws"]) != matched
                or not math.isclose(float(mix["target_pq"]), float(r["target_mix_pq"]), rel_tol=0, abs_tol=1e-10)):
            raise ValueError("Mixture and vocal summaries use different PQ targets or source draws")
        mel = operating_effect(mix, "blend_mel_ssim", "blend_mel_ssim_conditional")
        snr = operating_effect(mix, "blend_mmsnr", "blend_mmsnr_conditional")
        lines.extend(("", f"Trên bản phối của cùng 17 bài, H-C1 trừ blend đạt {mel} Mel-SSIM và {snr} dB "
                      f"Multi-Mel-SNR (CI95 có điều kiện). Có {wins}/{draws} lượt vượt cả blend và DFT0 ở cả hai "
                      "fidelity. Đây là cận trên cho số lượt cùng thuận về bản phối và giọng trên đủ 17 bài. "
                      f"[K4 của bản phối]({report_link(mix_path)})"))
    return lines


def frozen_paired_vocals(folder, selection, controls_path):
    """Read C3's direct candidate contrasts and joint counts on their own common-source panel."""
    paired_path = folder / "frozen_vocal_paired.csv"
    joint_path = folder / "frozen_mix_vocal_joint.csv"
    key = {"scope": "vocal_panel", "arm": selection["selected_arm"], "seed": str(selection["seed"]),
           "target_sources": "17", "target_pairs": "119"}
    def selected_rows(path):
        return [r for r in optional_summary(path) if all(r.get(k) == v for k, v in key.items())]
    paired = [r for r in selected_rows(paired_path) if r["model"] in SEPARATORS]
    joint = selected_rows(joint_path)
    rows = paired + joint
    if not rows:
        return []
    panel = rows[0]
    n, pairs, draws = (int(panel[k]) for k in ("n_sources", "n_pairs", "draws"))
    ids = panel["source_ids"].split()
    if (not 0 <= n <= 17 or pairs != 7 * n or len(set(ids)) != n or len(ids) != n
            or panel["coverage"] != ("FULL" if n == 17 else "PARTIAL")
            or draws != (selection["draws"] if n >= 2 else 0)):
        raise ValueError("Invalid common-source coverage in the frozen vocal comparison")
    panel_keys = ("coverage", "source_ids", "n_sources", "n_pairs", "draws")
    if (any(r[k] != panel[k] for r in rows for k in panel_keys) or len(joint) > 1
            or len({r["model"] for r in paired}) != len(paired)):
        raise ValueError("Frozen vocal summaries do not describe one common-source panel")
    links = []
    if paired:
        links.append(f"[Hiệu ghép giọng của ứng viên]({report_link(paired_path)})")
    if joint:
        links.append(f"[Số lượt ghép bản phối và giọng]({report_link(joint_path)})")
    lines = ["", "### Giọng của prompt-vocal so với blend ở cùng PQ bản phối", "",
             f"Ở w={selection['selected_w']:g}, có đủ bảy biến thể trên cả ba bộ tách cho {n}/17 bài và {pairs}/119 cặp."]
    checked = [r for r in rows if r["k4_status"] == "MATCH"]
    if not checked or n < 2:
        note = "Ước lượng ghép cần ít nhất hai bài đủ điểm." if n < 2 else "C3 đang đối chiếu các ước lượng ghép."
        return [*lines, note, "", " · ".join(links)]
    point = checked[0]
    shared = ("target_mix_pq", "point_supported", "supported_draws", "missing_draws", "all_three_closer_draws")
    matched, missing, closer = (int(point[k]) for k in ("supported_draws", "missing_draws", "all_three_closer_draws"))
    if (any(r[k] != point[k] for r in checked for k in shared)
            or not 0 <= closer <= matched <= draws or missing != draws - matched):
        raise ValueError("Inconsistent PQ support across the frozen vocal comparisons")
    target = float(point["target_mix_pq"])
    lines.append(f"PQ bản phối của {n} bài là {target:.5f}. Có {matched}/{draws} lượt khớp blend và {missing} lượt thiếu giao.")
    if point["point_supported"].lower() == "false":
        lines.append("Đường blend trung bình trên các bài này thiếu giao PQ. Bảng để trống hiệu điểm trước blend.")
    if n < 17:
        lines.append("C3 dựng lại đường blend, PQ đích và các lượt lấy mẫu trên tập con này.")
    verified = {r["model"]: r for r in paired if r["k4_status"] == "MATCH"}
    if verified:
        lines.extend(("", "R đo phần khoảng cách của S vượt sàn mà ứng viên thu hẹp. Hiệu khoảng cách lấy blend trừ ứng viên. "
                      f"ΔR dương khi ứng viên phục hồi nhiều hơn blend. CI95 của R dùng toàn bộ {draws} lượt lấy lại bài. "
                      "Hai CI95 so với blend chỉ dùng các lượt có giao. CI95 của tỷ lệ cần mẫu số dương ở mọi lượt dùng cho khoảng.", "",
                      "| Bộ tách | R của H-C1, % [CI95] | Hiệu khoảng cách [CI95] | ΔR trước blend, điểm phần trăm [CI95] |",
                      "|---|---:|---:|---:|"))
        for model, label in SEPARATORS.items():
            if model in verified:
                r = verified[model]
                bad = int(r["undefined_den_on_supported_draws"])
                if not 0 <= bad <= matched or (bad and (r["conditional_lo_recovery"] or r["conditional_hi_recovery"])):
                    raise ValueError(f"Invalid conditional recovery interval for {model}")
                recovery = effect_interval(r, "candidate_recovery", "lo_candidate_recovery", "hi_candidate_recovery", percent=True)
                distance = effect_interval(r, "distance_gain", "conditional_lo_distance", "conditional_hi_distance")
                gain = stem_recovery_interval(r)
                if bad:
                    gain += f" ({bad} lượt có mẫu số ≤ 0)"
                lines.append(f"| {label} | {recovery} | {distance} | {gain} |")
    if joint and joint[0]["k4_status"] == "MATCH":
        r = joint[0]
        if int(r["stem_supported"]) != matched or int(r["stem_wins"]) != closer:
            raise ValueError("The joint stem counts disagree with the verified vocal summary")
        if n == 17:
            for ref in optional_summary(controls_path):
                if (ref["target_arm"], ref["scope"], ref["nodes"], ref["n_sources"], ref["n_pairs"], ref["seed"],
                        ref["reference"], ref["k4_status"]) != (selection["selected_arm"], "vocal_panel", "16", "17",
                                                               "119", key["seed"], "BLEND_AT_MATCHED_PQ", "MATCH"):
                    continue
                if (int(ref["mix_joint_wins"]) != int(r["mix_wins"]) or int(ref["supported_draws"]) != matched
                        or not math.isclose(float(ref["target_mix_pq"]), target, rel_tol=0, abs_tol=1e-10)):
                    raise ValueError("Full-panel vocal comparison differs from the frozen blend reference")
        lines.extend(("", f"H-C1 đạt đồng thời hai điều kiện trong {r['both']}/{draws} lượt. "
                      "Bản phối đạt khi cả hai fidelity vượt blend ở cùng PQ và DFT0. Giọng đạt khi ứng viên "
                      "gần stem tách từ bản sạch hơn blend theo cả ba bộ tách. Mọi lượt thiếu giao nằm trong mẫu số.", "",
                      *mix_vocal_partition(r)))
    return [*lines, "", " · ".join(links)]


def selected_vocal_panel(folder, status, selection, operating_path):
    """Match a delivered C2 comparison to the frozen vocal mixture point."""
    summary = folder / "result.json"
    point = frozen_panel_points(operating_path, selection).get("vocal_panel")
    if not point or not summary.is_file():
        return None
    result = json.loads(summary.read_text())
    if (result["status"] != status or result["freeze_commit"] != point["freeze_commit"]
            or result["selected_w"] != selection["selected_w"] or result["seed"] != selection["seed"]
            or result["draws"] != selection["draws"] or not math.isclose(
                result["target_panel_pq"], float(point["target_pq"]), rel_tol=0, abs_tol=1e-9)):
        return None
    return point


def vocal_pq_adjustments(folder, selection, operating_path):
    """Report paired changes caused by moving each ablation along its own PQ curve."""
    point = selected_vocal_panel(folder, "COMPLETE_VOCAL_PQ_ADJUSTMENT", selection, operating_path)
    if not point:
        return []
    path = folder / "paired_adjustments.csv"
    metrics = {"mel_ssim": ("Mel-SSIM", "index"), "mmsnr": ("Multi-Mel-SNR (dB)", "dB"),
               **{k: (v + " (điểm %)", "percentage_points") for k, v in SEPARATORS.items()}}
    labels = {"no-vocal": "Bỏ stem", "no-prompt": "Bỏ nhãn"}
    rows = []
    for r in optional_summary(path):
        metric = r["metric"]
        if r["control"] not in labels or metric not in metrics or r["unit"] != metrics[metric][1]:
            continue
        if (any(r[k] != point[k] for k in ("n_sources", "n_pairs", "seed", "draws"))
                or float(r["frozen_w"]) != selection["selected_w"]
                or not math.isclose(float(r["target_pq"]), float(point["target_pq"]), rel_tol=0, abs_tol=1e-9)):
            continue
        supported, missing, usable, undefined, draws = (int(r[k]) for k in
            ("pq_supported_draws", "missing_crossings", "usable_draws", "undefined_den_on_supported", "draws"))
        if not 0 <= usable <= supported <= draws or supported + missing != draws or usable + undefined != supported:
            raise ValueError("Invalid coverage for the paired PQ adjustment")
        digits = 2 if metric in SEPARATORS else 5
        fixed = f"{float(r['fixed_gain']):+.{digits}f}" if r["fixed_gain"] else "—"
        matched = f"{float(r['matched_gain']):+.{digits}f}" if r["matched_gain"] else "—"
        shift = effect_interval(r, "match_minus_fixed", "conditional_lo", "conditional_hi", digits=digits)
        strength = f"{float(r['matched_w']):.5f}" if r["matched_w"] else "—"
        rows.append(f"| {labels[r['control']]} | {metrics[metric][0]} | {float(r['fixed_control_pq']):.5f} "
                    f"| {strength} | {fixed} | {matched} | {shift} | {supported}/{usable}/{draws} |")
    if not rows:
        return []
    return ["", "### Ghép PQ của đối chứng làm thay đổi hiệu bao nhiêu?", "",
            f"C2 giữ H-C1 ở w={selection['selected_w']:g}, PQ bản phối {float(point['target_pq']):.5f} "
            f"trên {point['n_sources']} bài có giọng/{point['n_pairs']} cặp. Hiệu lấy hệ đầy đủ trừ đối chứng "
            "đối với fidelity, hoặc phần giọng phục hồi thêm đối với stem. Trong từng lượt C2 lấy hiệu ở cùng PQ "
            "trừ hiệu ở cùng w rồi tính CI95 của phần thay đổi trên các lượt dùng được. Đây là chẩn đoán thăm dò.", "",
            "| Đối chứng | Chỉ số | PQ đối chứng ở cùng w | w khớp PQ | Hiệu ở cùng w | Hiệu ở cùng PQ "
            "| Phần thay đổi [CI95] | Có giao / dùng được / tổng |",
            "|---|---|---:|---:|---:|---:|---:|---:|", *rows, "",
            f"[Mười hiệu ghép trên cùng lượt lấy lại bài của C2]({report_link(path)})"]


def vocal_mix_track_counts(folder, selection, operating_path, *, verification=None):
    """Report song counts separately from bootstrap wins for mean vocal recovery."""
    path = folder / "source_counts.csv"
    point = selected_vocal_panel(folder, "COMPLETE_VOCAL_MIX_SOURCES", selection, operating_path)
    if not point:
        return []
    counts = {}
    for r in optional_summary(path):
        if any(r[k] != point[k] for k in ("n_sources", "n_pairs", "draws", "seed")):
            continue
        key = (r["control"], r["comparison"])
        group = counts.setdefault(key, {})
        if r["outcome"] in group:
            raise ValueError(f"Duplicate song count for {key}, {r['outcome']}")
        group[r["outcome"]] = r
    rows = []
    controls = (("no-vocal", "Bỏ stem"), ("no-prompt", "Bỏ nhãn"), ("both", "Cả hai đối chứng"))
    for mode, title in (("matched_pq", "Cùng PQ"), ("same_w", "Cùng w")):
        for control, label in controls:
            group = counts.get((control, mode), {})
            if not {"both_mix", "all_stems", "all_five"}.issubset(group):
                continue
            r = group["all_five"]
            mixture, stems, both = (int(group[o]["observed_sources"]) for o in ("both_mix", "all_stems", "all_five"))
            n = int(r["n_sources"])
            if not (0 <= both <= mixture <= n and both <= stems <= n):
                raise ValueError("Invalid intersection of song-level vocal and mixture improvements")
            fraction = f"{float(r['fraction']):.1%} [{float(r['conditional_lo']):.1%}, {float(r['conditional_hi']):.1%}]"
            rows.append(f"| {title} | {label} | {mixture}/{n} | {stems}/{n} | {both}/{n} | "
                        f"{fraction} | {r['supported_draws']}/{r['draws']} |")
    if not rows:
        return []
    evidence = f"[Số bài và CI95 của C2]({report_link(path)}) · [Kết quả theo bài]({report_link(folder / 'paired_songs.csv')})"
    confirmed = set()
    for r in optional_summary(verification):
        if (r["k4_status"] != "MATCH" or r["comparison"] != "matched_pq" or r["outcome"] != "all_five"
                or r["arm"] != point["arm"] or r["freeze_commit"] != point["freeze_commit"]
                or r["checkpoint_sha256"] != selection["checkpoint_sha256"] or float(r["target_w"]) != selection["selected_w"]):
            continue
        published = counts.get((r["control"], "matched_pq"), {}).get("all_five")
        if not published:
            continue
        common = ("seed", "draws", "n_sources", "n_pairs", "observed_sources", "supported_draws", "missing_draws")
        if any(r[k] != published[k] for k in common) or any(
                not math.isclose(float(r[k]), float(published[k]), abs_tol=1e-10, rel_tol=0)
                for k in ("fraction", "conditional_lo", "conditional_hi")):
            raise ValueError("Independent vocal and mixture song-count estimates disagree with the displayed values")
        confirmed.add(r["control"])
    if confirmed == {"no-prompt", "no-vocal", "both"}:
        evidence += f" · [C3 kiểm ba tỷ lệ đạt cả năm chỉ số ở cùng PQ]({report_link(verification)})"
    return ["", "### Bài nào cải thiện đồng thời ở giọng và bản phối?", "",
            f"C2 đếm số bài ở PQ bản phối {float(point['target_pq']):.5f} trên {point['n_sources']} bài có giọng/"
            f"{point['n_pairs']} cặp. Hai chỉ số bản phối là Mel-SSIM và Multi-Mel-SNR. Ba chỉ số giọng là "
            "khoảng cách stem của từng bộ tách. Mỗi bài dùng nghiệm của panel cho từng chỉ số. "
            "CI95 của tỷ lệ bài dùng lượt có giao sau khi lấy lại bài và tìm lại nghiệm.", "",
            "| Phép so | Đối chứng | Hai fidelity tăng | Ba khoảng cách giảm | Đạt cả năm | Tỷ lệ đạt cả năm [CI95] | Lượt có thể so / tổng |",
            "|---|---|---:|---:|---:|---:|---:|", *rows, "",
            evidence]


def plot_vocal_ablation_recovery(groups, point, path):
    """Compare the two matched-PQ ablations on the three separator scales in percentage points."""
    controls = (("no-vocal", "Thêm stem khi giữ nhãn", "#a54720", "D", .13),
                ("no-prompt", "Thêm nhãn khi giữ stem", "#176a67", "o", -.13))
    if any(groups.get((key, "matched_pq"), {}).keys() != SEPARATORS.keys() for key, *_ in controls):
        return False
    fig, ax = plt.subplots(figsize=(8, 3.1), layout="constrained")
    for control, label, color, marker, offset in controls:
        models = groups[control, "matched_pq"]
        for i, model in enumerate(SEPARATORS):
            r = models[model]
            y = len(SEPARATORS) - 1 - i + offset
            ax.hlines(y, float(r["lo_pp"]), float(r["hi_pp"]), color=color, lw=2)
            ax.plot(float(r["delta_r_pp"]), y, marker, color=color, ms=6)
        ax.plot([], [], color=color, lw=2, marker=marker, label=label)
    ax.axvline(0, linestyle="--", color="#79868f", lw=1, zorder=0)
    ax.set_yticks(range(len(SEPARATORS)), list(reversed(SEPARATORS.values())))
    ax.set_ylim(-.45, len(SEPARATORS) - .55)
    ax.set_xlabel("Phục hồi thêm so với hệ bỏ đầu vào (điểm phần trăm, CI95)")
    ax.set_title(f"Giọng tách trên {point['n_sources']} bài/{point['n_pairs']} cặp ở cùng PQ bản phối "
                 + f"{float(point['target_pq']):.5f}".replace(".", ","), loc="left", fontsize=12)
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.tick_params(axis="y", length=0)
    ax.legend(loc="upper center", bbox_to_anchor=(.5, -.26), ncol=2, frameon=False)
    fig.savefig(path, dpi=160)
    plt.close(fig)
    return True


def ablation_stem_summary(folder, selection, operating_path, *, output=None):
    """Use independent vocal recovery estimates for each control and their within-draw minimum."""
    point = frozen_panel_points(operating_path, selection).get("vocal_panel")
    if not point:
        return []
    required = {k: point[k] for k in ("arm", "freeze_commit", "n_sources", "n_pairs", "seed", "draws")}
    individual = folder / "frozen_ablation_stems_k4.csv"
    joint = folder / "frozen_ablation_stems_joint_k4.csv"
    labels = {"no-vocal": "Bỏ stem, giữ nhãn", "no-prompt": "Bỏ nhãn, giữ stem", "joint": "Mạnh hơn trong hai ablation"}
    groups, links = {}, []
    for path, source in ((individual, "Các hiệu trước từng ablation"), (joint, "Hiệu trên giao chung")):
        for r in optional_summary(path):
            if (r["k4_status"] != "MATCH" or any(r.get(k) != v for k, v in required.items())
                    or not math.isclose(float(r["target_mix_pq"]), float(point["target_pq"]), rel_tol=0, abs_tol=1e-9)):
                continue
            control = "joint" if path == joint else r["control"]
            if path == joint and (r["reference"] != "joint" or r["joint_counts_k4"] != "MATCH"):
                continue
            if control not in labels or r["model"] not in SEPARATORS:
                continue
            group = groups.setdefault((control, r["comparison"]), {})
            if r["model"] in group:
                raise ValueError(f"Duplicate vocal ablation for {control}, {r['comparison']}, {r['model']}")
            group[r["model"]] = r
        if path.is_file():
            links.append(f"[{source}]({report_link(path)})")
    rows = []
    for control, label in labels.items():
        for mode, title in (("matched_pq", "Cùng PQ"), ("same_w", "Cùng w")):
            group = groups.get((control, mode), {})
            if group.keys() != SEPARATORS.keys():
                continue
            first = next(iter(group.values()))
            if any(r[k] != first[k] for r in group.values() for k in ("supported_draws", "missing_draws", "all_three_closer_draws")):
                raise ValueError("Vocal ablations use different track draws across separators")
            supported, wins, draws = (int(first[k]) for k in ("supported_draws", "all_three_closer_draws", "draws"))
            if not 0 <= wins <= supported <= draws or supported + int(first["missing_draws"]) != draws:
                raise ValueError("Invalid vocal ablation coverage")
            effects = [effect_interval(group[m], "delta_r_pp", "lo_pp", "hi_pp", digits=2) for m in SEPARATORS]
            rows.append(f"| {title} | {label} | " + " | ".join(effects) + f" | {supported}/{draws} | {wins}/{draws} |")
    if not rows:
        return []
    figure = "P1_VOCAL_ABLATIONS.png"
    chart = []
    if output is not None and plot_vocal_ablation_recovery(groups, point, output / figure):
        chart = ["", f"![Mức phục hồi thêm theo bộ tách khi thêm stem hoặc nhãn ở cùng PQ]({figure})"]
    return ["", "### Đóng góp của stem và nhãn vào phục hồi giọng", "",
            f"Trên {point['n_sources']} bài/{point['n_pairs']} cặp, bản đầy đủ ở w={selection['selected_w']:g} "
            f"đạt PQ bản phối {float(point['target_pq']):.5f}. ΔR là số điểm phần trăm phục hồi thêm. "
            "Ở cùng PQ, CI95 dùng lượt có giao. Trên giao chung, mỗi bộ tách chọn khoảng cách nhỏ nhất "
            "trong cả hai đối chứng ngay trong từng lượt. Mỗi lượt thiếu giao đóng góp 0 lần thắng.", "",
            "| Phép so | Đối chứng | HTDemucs ΔR [CI95] | SCNet-small ΔR [CI95] | Mel-Band RoFormer ΔR [CI95] "
            "| Có thể so / tổng | Cả ba khoảng cách giảm / tổng |",
            "|---|---|---:|---:|---:|---:|---:|", *rows, *chart, "", " · ".join(links)]


def frozen_e3_stems(folder, selection, operating_path):
    """Show round-two versus E3 vocal recovery at fixed strength and at matched vocal-panel mixture PQ."""
    summary, path = folder / "result.json", folder / "paired_stems.csv"
    if not summary.is_file() or not path.is_file():
        return []
    result = json.loads(summary.read_text())
    point = frozen_panel_points(operating_path, selection).get("vocal_panel")
    if (not point or result.get("status") != "COMPLETE_ROUND2_STEM_COMPARISON" or result.get("control") != "e3"
            or result.get("selected_arm") != selection["selected_arm"] or result.get("selected_w") != selection["selected_w"]
            or result.get("seed") != selection["seed"] or result.get("freeze_commit") != point["freeze_commit"]):
        return []
    measures = {}
    for r in optional_summary(path):
        mode, model = r["comparison"], r["model"]
        if (mode not in ("same_w", "matched_pq") or model not in SEPARATORS or r["reference"] != "E3"
                or r["target_family"] != selection["selected_arm"].rpartition("_w")[0]
                or float(r["target_w"]) != selection["selected_w"] or r["seed"] != point["seed"]):
            continue
        coverage = result["coverage"][mode]
        if any(int(r[k]) != coverage[k] for k in ("n_sources", "n_pairs", "draws")):
            raise ValueError("The E3 stem contrast and its reported coverage disagree")
        models = measures.setdefault(mode, {})
        if model in models:
            raise ValueError(f"Duplicate E3 vocal contrast for {mode} {model}")
        models[model] = r
    rows = []
    for mode, label in (("same_w", "Cùng w"), ("matched_pq", "Cùng PQ")):
        models = measures.get(mode, {})
        if not models:
            continue
        r = next(iter(models.values()))
        shared = ("source_ids", "target_mix_pq", "control_mix_pq", "supported_draws", "missing_draws", "all_three_closer_draws")
        if any(v[k] != r[k] for v in models.values() for k in shared):
            raise ValueError("The E3 stem contrasts use different source draws")
        draws, supported, missing, closer = (int(r[k]) for k in ("draws", "supported_draws", "missing_draws", "all_three_closer_draws"))
        if (not 0 <= closer <= supported <= draws or supported + missing != draws or (mode == "same_w" and missing)
                or (r["n_sources"] == point["n_sources"] and not math.isclose(float(r["target_mix_pq"]), float(point["target_pq"]), abs_tol=1e-10))):
            raise ValueError("Invalid PQ or draw counts for the E3 stem comparison")
        strength = f"{selection['selected_w']:g}"
        if mode == "matched_pq":
            roots = json.loads(r["mean_crossing_intervals"])["E3"]
            strength = ", ".join(f"{a:.5f}" if a == b else f"{a:.5f}–{b:.5f}" for a, b in roots) or "—"
        effects = [stem_recovery_interval(models[m]) if m in models else "—" for m in SEPARATORS]
        rows.append(f"| {label} | {r['n_sources']} / {r['n_pairs']} | {float(r['target_mix_pq']):.5f} | {strength} | "
                    + " | ".join(effects) + f" | {supported}/{draws} | {missing} | {closer}/{draws} |")
    if not rows:
        return []
    return ["", "### Giọng của prompt-vocal so với E3 vòng một", "",
            "ΔR là số điểm phần trăm phục hồi thêm so với E3, tính bằng khoảng cách stem E3 trừ khoảng cách stem "
            "H-C1 rồi chia cho phần khoảng cách của S vượt sàn bộ tách. Mỗi bộ tách dùng stem tách từ cùng bản sạch. "
            "Ở cùng w, CI95 lấy lại bài trực tiếp. Ở cùng PQ bản phối, mỗi bộ tách dùng nghiệm có khoảng cách E3 "
            "nhỏ nhất và CI95 chỉ dùng các lượt có giao. Mẫu số của số lượt cả ba stem gần hơn gồm cả lượt thiếu giao.", "",
            "| Phép so | Bài / cặp | PQ đích | w E3 | HTDemucs ΔR [CI95] | SCNet-small ΔR [CI95] | "
            "Mel-Band RoFormer ΔR [CI95] | Lượt so được / tổng | Thiếu giao | Cả ba stem gần hơn / tổng |",
            "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|", *rows, "",
            "E3 đã khóa ở w=0,25 cho vòng một. Hai hàng trên mô tả thay đổi của toàn cấu hình. "
            f"[Phép so nguồn ghép của C2]({report_link(path)})"]


def stem_grid_results(rows, path):
    if not rows:
        return []
    panel = rows[0]
    lines = [
        "", f"### Phục hồi stem ở PQ khớp trên {panel['n_sources']} nguồn", "",
        f"Tại w E3={float(panel['e3_w']):g}, PQ bản phối là {float(panel['target_mix_pq']):.5f} "
        f"trên cùng {panel['n_sources']} nguồn/{panel['n_pairs']} cặp có đủ stem ở cả hai lưới. "
        f"Panel bản phối có giọng gồm {panel['target_sources']} nguồn/{panel['target_pairs']} cặp. "
        "ΔR dương khi E3 lấy lại nhiều hơn blend phần khoảng cách từ S đến stem sạch vượt sàn của bộ tách.", "",
        "| Lưới blend | α tại PQ đích | Bộ tách | ΔR, điểm phần trăm [CI95 có điều kiện] | Lượt khớp blend / tổng |",
        "|---:|---:|---|---:|---:|",
    ]
    for r in rows:
        if r["reference"] != "blend":
            continue
        roots = json.loads(r["mean_crossing_intervals"])["blend"]
        alpha = ", ".join(f"{a:.5f}" if a == b else f"{a:.5f}–{b:.5f}" for a, b in roots) or "—"
        lines.append(f"| {r['blend_nodes']} | {alpha} | {SEPARATORS[r['model']]} | {stem_recovery_interval(r)} "
                     f"| {r['supported_draws']} / {r['draws']} |")
    lines.extend(("", f"CI95 lấy từ {panel['draws']} lượt bootstrap theo nguồn, giữ các lượt khớp blend."))
    if panel["exact_ordered_draws"]:
        lines.append(f"Bảng sau duyệt đủ {panel['exact_ordered_draws']} dãy có thứ tự lấy lại chính "
                     f"{panel['n_sources']} nguồn. Mỗi dãy được đếm một lần.")
        matched, total, closer = "exact_supported", "exact_ordered_draws", "exact_all_three_closer"
    else:
        lines.append("Bảng sau đếm trên cùng các lượt bootstrap theo nguồn.")
        matched, total, closer = "supported_draws", "draws", "all_three_closer_draws"
    lines.extend(("Cột cuối đếm trường hợp stem của E3 gần stem sạch hơn từng đối chứng ở cả ba bộ tách.", "",
                  "| Lưới | Đối chứng tại PQ đích | Có giao / tất cả | Cả ba bộ tách / có giao |", "|---:|---|---:|---:|"))
    for r in rows:
        if r["model"] == "htdemucs" and r["reference"] in ("joint", "blend"):
            label = "Blend và IAD-S" if r["reference"] == "joint" else "Blend"
            lines.append(f"| {r['blend_nodes']} | {label} | {r[matched]} / {r[total]} | {r[closer]} / {r[matched]} |")
    pq_range = json.loads(panel["pq_ranges"])["s_reencode"]
    lines.extend(("", f"Miền PQ trung bình của IAD-S trên {panel['n_sources']} nguồn là [{pq_range[0]:.5f}, {pq_range[1]:.5f}]. "
                  f"[PQ, khoảng cách stem, ΔR và số dãy của C2]({report_link(path)})"))
    return lines


def operating_point_controls(folder, paired, paired_file, stems=None):
    """Show the delivered practical checks at C2's exploratory strengths."""
    lines = []
    shuffle = folder / "v34_shuffle_matched_pq.csv"
    shuffle_rows, links = matched_control_rows(shuffle, "v34_focus_shuffle_matched_pq.csv")
    if shuffle_rows:
        lines.extend(("", "## E3 đúng X và shuffle", "",
                      "C3 ghép hai bản phối ở cùng w. Hiệu trong bảng đầu lấy shuffle trừ E3 đúng X.", "",
                      "| Panel | w | Nguồn / cặp | Metric | Hiệu [CI95] |",
                      "|---|---:|---:|---|---:|"))
        for r in paired:
            if (r["scope"] not in ("DEV_FIT32", "FOCUS_union") or r["metric"] not in METRICS
                    or r["arm"] not in (SHUFFLE[1], SHUFFLE[-1])
                    or r["reference"] != PRACTICAL[SHUFFLE.index(r["arm"])] or not r["mean_delta"]):
                continue
            scope = "FOCUS/vocal" if r["scope"] == "FOCUS_union" else r["scope"]
            point, ci, _ = matched_estimate(r, "mean_delta", "supported_draws")
            lines.append(f"| {scope} | {int(r['arm'][-4:])/1000:g} | {r['n_sources']} / {r['n_pairs']} "
                         f"| {r['metric']} | {point} {ci} |")
        lines.extend(("", f"[Hiệu cùng w của C3]({report_link(paired_file)})", "",
                      "C2 ghép lại ở PQ của E3. Bảng sau lấy E3 đúng X trừ shuffle. Mỗi CI95 có điều kiện "
                      "đi kèm số lượt đạt PQ đích trên tổng số lượt lấy lại nguồn.", "",
                      "| Panel | w E3 | Nguồn / cặp | PQ E3 | Metric | Hiệu | CI95 | Lượt dùng cho CI95 |",
                      "|---|---:|---:|---:|---|---:|---|---|"))
        for r in shuffle_rows:
            scope = "FOCUS/vocal" if r["scope"] == "FOCUS_union" else r["scope"]
            point, ci, basis = matched_estimate(r, "delta", "supported_draws")
            lines.append(f"| {scope} | {float(r['e3_w']):g} | {r['n_sources']} / {r['n_pairs']} "
                         f"| {float(r['target_pq']):.5f} | {r['metric']} | {point} | {ci} | {basis} |")
        lines.extend(("", links))
    vocal_files = [p for p in (folder / "v34_vocal_operating_points_full17.csv",
                               folder / "v34_vocal_operating_points.csv") if p.is_file()]
    if vocal_files:
        lines.extend(("", "## Phần giọng phục hồi tại các điểm vận hành", "",
                      "R chia mức giảm khoảng cách đến stem C cho phần khoảng cách của S vượt sàn của cùng "
                      "separator. Các hiệu R và CI95 dưới đây tính bằng điểm phần trăm. PQ đo trên cả bản phối "
                      "của chính các nguồn đã có đủ stem, kể cả khi nhãn vocal của quần thể đích rộng hơn.", "",
                      "| E3 so với hệ tham chiếu | Separator | Nguồn / cặp | R E3 / R tham chiếu (%) | ΔR [CI95], điểm % | ΔPQ bản phối [CI95] |",
                      "|---|---|---:|---:|---:|---:|"))
        for vocal in vocal_files:
            for r in optional_summary(vocal):
                w = float(r["e3_w"])
                if (w, r["reference"]) not in ((0.25, "DFT0_SONIC"), (1, PRACTICAL[1])):
                    continue
                ref = "DFT0 w=1" if r["reference"] == "DFT0_SONIC" else "E3 w=0,25"
                lo, hi = r["recovery_gain_lo"], r["recovery_gain_hi"]
                ci = f"[{100*float(lo):+.2f}, {100*float(hi):+.2f}]" if lo and hi else "[—]"
                lines.append(f"| E3 w={w:g} trừ {ref} | {SEPARATORS[r['model']]} | {r['n_sources']} / {r['n_pairs']} "
                             f"| {100*float(r['target_recovery']):.2f} / {100*float(r['reference_recovery']):.2f} "
                             f"| {100*float(r['recovery_gain']):+.2f} {ci} | {float(r['delta_pq']):+.5f} "
                             f"[{float(r['pq_lo']):+.5f}, {float(r['pq_hi']):+.5f}] |")
        lines.extend(("", " · ".join(f"[Điểm vận hành và CI95 trên {('17' if 'full17' in p.stem else '5')} nguồn]({report_link(p)})"
                                     for p in vocal_files)))
    matched_vocals = folder / "v34_vocal_matched_controls"
    for filename, comparison in (("conditioning.csv", "IAD-S và shuffle"), ("blend_iads.csv", "blend và IAD-S")):
        path = matched_vocals / filename
        if not path.is_file():
            continue
        with path.open(newline="") as stream:
            selected = [r for r in csv.DictReader(stream) if float(r["e3_w"]) == 0.25 and r["reference"] == "joint"]
        if selected:
            r = selected[0]
            lines.extend(("", f"Ở w=0,25 trên {r['n_sources']} nguồn/{r['n_pairs']} cặp có đủ dữ liệu stem, "
                          f"{r['draws_both']}/{r['draws']} lượt khớp cả {comparison} tại PQ đích {float(r['target_mix_pq']):.5f}. "
                          f"Duyệt mọi dãy lấy nguồn có thứ tự cho {r['exact_supported']}/{r['exact_ordered_draws']} "
                          f"dãy ghép được cả hai. [Khoảng cách và hiệu R so với {comparison}]({report_link(path)})"))
    for path, rows in (stems or {}).items():
        lines.extend(stem_grid_results(rows, folder / path))
        if path == STEMS_FULL:
            k4 = folder.parent / "c3/devfit32_v34/sc203-c3-v34-vocal-blend-k4-r1/vocal_blend_k4.csv"
            if k4.is_file():
                lines.extend(("", f"[Ba hiệu R và số lượt trên lưới 16 tính lại từ PQ và khoảng cách gốc]({report_link(k4)})"))
    for filename, controls in (("conditioning_full17.csv", "IAD-S và shuffle"),
                               ("three_controls_full17.csv", "blend 16, IAD-S và shuffle")):
        conditioned = matched_vocals / filename
        joint = [r for r in optional_summary(conditioned) if float(r["e3_w"]) == 0.25 and r["reference"] == "joint"]
        if not joint:
            continue
        lines.extend(("", f"### Phục hồi stem so với {controls} tại cùng PQ", "",
                      f"| Bộ tách | Nguồn / cặp | ΔR nhỏ nhất trước {controls}, điểm % [CI95] "
                      "| Cùng khớp / tổng | Cả ba gần stem sạch hơn / cùng khớp |", "|---|---:|---:|---:|---:|"))
        for r in joint:
            lines.append(f"| {SEPARATORS[r['model']]} | {r['n_sources']} / {r['n_pairs']} "
                         f"| {stem_recovery_interval(r)} | {r['supported_draws']} / {r['draws']} "
                         f"| {r['all_three_closer_draws']} / {r['supported_draws']} |")
        lines.extend(("", f"[Độ phủ và hiệu R trước {controls}]({report_link(conditioned)})"))
    return lines


def focus_eq_operating_point(folder, vocal_comparisons=None):
    lines = []
    names = {"pq": "Audiobox PQ", "mel_ssim": "Mel-SSIM", "mmsnr": "Multi-Mel-SNR (dB)",
             "attr.xband.cosine_abs_error_after": "Sai số cosin xband", "attr.dark.abs_error_after": "Sai số dark"}
    links = []
    for effect, filename in (("xband", "xband_paired.csv"), ("dark", "dark_mean_contrasts.csv")):
        path = folder / filename
        if not path.is_file():
            continue
        links.append(f"[Số đo {effect}]({report_link(path)})")
        with path.open(newline="") as stream:
            for r in csv.DictReader(stream):
                if r["arm"] != PRACTICAL[1] or r["metric"] not in names:
                    continue
                value = r.get("delta", r.get("candidate_minus_eq"))
                point = f"{float(value):+.5f}" if value else "—"
                ci = f"[{float(r['lo']):+.5f}, {float(r['hi']):+.5f}]" if r.get("lo") and r.get("hi") else "—"
                lines.append(f"| {effect} | {r['n_sources']} / {r['n_pairs']} | {names[r['metric']]} "
                             f"| {point} | {ci} |")
    if not lines:
        return []
    report = ["", "### E3 w=0,25 trừ DeepAFx-ST trên từng loại EQ", "",
            "C2 so hai điểm vận hành đã đo. Xband có CI95 ghép trực tiếp theo nguồn. "
            "Với dark, C2 lấy hiệu của hai trung bình so với cùng S trên cùng tám nguồn. "
            "Hai CI95 riêng so với S được ghi trong CSV.", "",
            "| Lỗi đơn | Nguồn / cặp | Metric | Hiệu E3 trừ EQ | CI95 ghép |", "|---|---:|---|---:|---|",
            *lines, "", " · ".join(links)]
    stems_path = folder / "vocal_distance_complete.csv"
    stems = [r for r in optional_summary(stems_path) if r["arm"] == PRACTICAL[1] and r["scope"] in ("dark", "xband")]
    if stems:
        report.extend(("", "Khoảng cách stem đo trên các nguồn có giọng của từng lỗi đơn. Hiệu âm nghĩa là "
                       "giọng tách từ DeepAFx-ST gần stem sạch hơn giọng tách từ E3.", "",
                       "| Lỗi | Bộ tách | Nguồn / cặp | Khoảng cách EQ trừ E3 w=0,25 [CI95] |", "|---|---|---:|---:|"))
        for r in stems:
            report.append(f"| {r['scope']} | {SEPARATORS[r['model']]} | {r['n_sources']} / {r['n_pairs']} "
                          f"| {float(r['eq_minus_arm']):+.5f} [{float(r['lo']):+.5f}, {float(r['hi']):+.5f}] |")
        report.extend(("", f"[So sánh stem trên các biến thể EQ có giọng]({report_link(stems_path)})"))
    baselines = [r for r in optional_summary(vocal_comparisons)
                 if r["reference"] in ("S", "M1") and r["arm"] == "DEEPAFX_ST_EQ" and r["metric"] == "distance_delta"]
    if baselines:
        report.extend(("", "Trên toàn bộ các biến thể EQ có giọng, hiệu âm cho biết stem của EQ gần stem sạch hơn hệ tham chiếu.", "",
                       "| Bộ tách | Hệ tham chiếu | Nguồn / cặp | Khoảng cách EQ trừ tham chiếu [CI95] |",
                       "|---|---|---:|---:|"))
        for r in baselines:
            report.append(f"| {SEPARATORS[r['model']]} | {r['reference']} | {r['n_sources']} / {r['n_pairs']} "
                          f"| {float(r['mean']):+.5f} [{float(r['lo']):+.5f}, {float(r['hi']):+.5f}] |")
        report.extend(("", f"[Khoảng cách EQ trước S và M1 trên các nguồn có giọng]({report_link(vocal_comparisons)})"))
    return report


def joint_conditioning_controls(path, full):
    panels = {"DEV_FIT32": "DEV_FIT32", "FOCUS_union": "FOCUS/vocal", "vocal_panel": "Bản phối có giọng"}
    groups = {}
    rows, links = matched_control_rows(path, "v34_focus_conditioning_joint_pq.csv")
    for row in rows:
        if row["scope"] in panels and row["metric"] in METRICS[1:]:
            key = (row["scope"], float(row["e3_w"]), row["n_sources"], row["n_pairs"])
            groups.setdefault(key, {})[row["metric"]] = row
    if not groups:
        return [], {}
    lines = ["", "## E3 so với cả IAD-S và shuffle tại cùng PQ", "",
             "Trong mỗi lượt lấy lại nguồn, C2 tìm mọi nghiệm của từng đường đối chứng và lấy hiệu nhỏ hơn "
             "riêng cho từng metric. Các CI95 có điều kiện dùng số lượt khớp cả hai trên đúng panel. "
             "Các lượt giữ cùng hoán vị nguồn cho (seed 20333).", "",
             "| Panel | w | Nguồn / cặp | PQ E3 | Δ Mel-SSIM [CI95] | Δ Multi-Mel-SNR, dB [CI95] | Cả hai / tổng | Chỉ IAD-S | Chỉ shuffle | Thiếu cả hai | Cận khớp thêm blend từ S/X |",
             "|---|---:|---:|---:|---|---|---:|---:|---:|---:|---:|"]
    plot_points = {}
    for (scope, w, sources, pairs), metrics in groups.items():
        row = next(iter(metrics.values()))
        cells = []
        for metric in METRICS[1:]:
            if metric not in metrics:
                cells.append("—")
                continue
            point, ci, _ = matched_estimate(metrics[metric], "smaller_gap", "both_supported")
            cells.append(f"{point} {ci}" if ci != "—" else point)
        both, draws = row["both_supported"], row["draws"]
        count = f"{both} / {draws}" if both else "—"
        lower, upper = row["three_support_lower"], row["three_support_upper"]
        bound = "—"
        if lower and upper:
            count_range = lower if lower == upper else f"{lower}–{upper}"
            bound = f"{count_range} / {draws}"
        lines.append(f"| {panels[scope]} | {w:g} | {sources} / {pairs} | {float(row['target_pq']):.5f} "
                     f"| {cells[0]} | {cells[1]} | {count} | {row['iads_only'] or '—'} | {row['shuffle_only'] or '—'} "
                     f"| {row['neither'] or '—'} | {bound} |")
        if (scope == "DEV_FIT32" and w == 0.25 and (sources, pairs) == ("32", "224")
                and complete(full, PRACTICAL[1], 32) and set(metrics) == set(METRICS[1:])
                and all(r["smaller_gap"] and r["point_supported_by_both"] == "True" and
                        math.isclose(float(r["target_pq"]), value(full["pq"], PRACTICAL[1])[0], abs_tol=1e-8)
                        for r in metrics.values())):
            plot_points = metrics
    lines.extend(("", "Cận dưới của cột cuối đếm các lượt khớp cả hai đối chứng điều kiện và được S/X kẹp PQ. "
                  "Cận trên là số lượt khớp IAD-S và shuffle. Khi hai cận bằng nhau, bảng ghi số lượt chính xác. "
                  "Các bảng so với blend báo fidelity tại nghiệm theo độ phủ của từng lưới.", "", links))
    return lines, plot_points


def visqol_operating_points(path):
    if not path.is_file():
        return []
    contrasts = {}
    scopes = {"DEV_FIT32": "DEV_FIT32", "FOCUS_union": "FOCUS/vocal"}
    with path.open(newline="") as stream:
        for row in csv.DictReader(stream):
            step = (row["reference"], row["arm"])
            if (row["scope"] in scopes and row["metric"] in ("pq", "visqol")
                    and step in ((PRACTICAL[1], PRACTICAL[2]), (PRACTICAL[3], PRACTICAL[4]))):
                key = (row["scope"], *step, row["n_sources"], row["n_pairs"])
                contrasts.setdefault(key, {})[row["metric"]] = row
    lines = ["", "## ViSQOL và PQ khi tăng hệ số w của E3", "",
             "Mỗi hiệu lấy mức w sau trừ mức trước trên cùng biến thể. CI95 lấy mẫu lại nguồn. "
             "Cột cuối đếm các nguồn có cả hai hiệu âm.", "",
             "| Panel | w | Nguồn / cặp | ΔViSQOL [CI95] | ΔAudiobox PQ [CI95] | Cả hai giảm |",
             "|---|---|---:|---|---|---:|"]
    for (scope, start, end, sources, pairs), scores in contrasts.items():
        if set(scores) == {"pq", "visqol"}:
            cells = []
            for metric in ("visqol", "pq"):
                row = scores[metric]
                cells.append(f"{float(row['delta']):+.5f} [{float(row['lo']):+.5f}, {float(row['hi']):+.5f}]")
            step = f"{int(start[-4:])/1000:g} → {int(end[-4:])/1000:g}"
            lines.append(f"| {scopes[scope]} | {step} | {sources} / {pairs} | {cells[0]} | {cells[1]} "
                         f"| {scores['pq']['visqol_down_pq_down_sources']} / {sources} |")
    return [*lines, "", f"[Bốn metric và năm mức w của C2]({report_link(path)})"]


def conditioning_quality(paired, paired_file, fad_file, *, donor_swap=False):
    if not fad_file.is_file():
        return []
    scopes = {"DEV_FIT32": "DEV_FIT32", "FOCUS_union": "FOCUS/vocal", "vocal_panel": "Bản phối có giọng"}
    same_w = dict(zip(SHUFFLE, PRACTICAL)) if donor_swap else dict(zip(PRACTICAL, IAD_S))
    keys = ("scope", "arm", "reference", "n_sources", "n_pairs", "seed", "draws")
    visqol = {tuple(r[k] for k in keys): r for r in paired if r["metric"] == "visqol"
              and r["reference"] == same_w.get(r["arm"]) and r["mean_delta"] and r["lo"] and r["hi"]}
    rows = []
    with fad_file.open(newline="") as stream:
        for fad in csv.DictReader(stream):
            vi = visqol.get(tuple(fad[k] for k in keys))
            if vi and fad["scope"] in scopes and fad["status"] == "COMPLETE":
                vi_mean, vi_ci, _ = matched_estimate(vi, "mean_delta", "draws")
                fad_mean, fad_ci, _ = matched_estimate(fad, "mean", "draws")
                w = int(fad["arm"][-4:]) / 1000
                rows.append(f"| {scopes[fad['scope']]} | {w:g} | {fad['n_sources']} / {fad['n_pairs']} "
                            f"| {vi_mean} {vi_ci} | {fad_mean} {fad_ci} |")
    if not rows:
        return []
    contrast = "shuffle trừ E3 đúng X" if donor_swap else "E3 trừ IAD-S"
    title = "ViSQOL và FAD khi hoán đổi X ở cùng w" if donor_swap else "ViSQOL và FAD khi E3 và IAD-S dùng cùng w"
    note = " Hoán vị nguồn cho cố định ở seed 20333." if donor_swap else ""
    return ["", f"## {title}", "",
            f"Hai hiệu lấy {contrast} trên cùng nguồn và biến thể. ViSQOL cao hơn và FAD thấp hơn thuận lợi. "
            f"Mỗi lượt lấy lại nguồn dùng chung cho hai hệ, rồi tính lại FAD từ các embedding.{note}", "",
            "| Panel | w | Nguồn / cặp | ΔViSQOL [CI95] | ΔFAD-CLAP [CI95] |", "|---|---:|---:|---|---|",
            *rows, "", f"[Hiệu ViSQOL của C3]({report_link(paired_file)}) · [Hiệu FAD của C3]({report_link(fad_file)})"]


def matched_visqol(path):
    if not path.is_file():
        return []
    panels = {"DEV_FIT32": "DEV_FIT32", "FOCUS_union": "FOCUS/vocal", "vocal_panel": "Bản phối có giọng"}
    controls = {"IAD_S_SONIC": "IAD-S", "IAD_SHUFFLE_SONIC": "Shuffle", "both": "Cả hai"}
    rows = []
    with path.open(newline="") as stream:
        for row in csv.DictReader(stream):
            if (row["scope"] not in panels or row["reference"] not in controls or row["target_family"] != "IAD_SONIC"
                    or float(row["target_w"]) != 0.25):
                continue
            point, ci, basis = matched_estimate(row, "delta_visqol", "supported_draws")
            rows.append(f"| {panels[row['scope']]} | {row['n_sources']} / {row['n_pairs']} | {float(row['target_pq']):.5f} "
                        f"| {controls[row['reference']]} | {point} {ci} | {basis} | {row['positive_draws']} |")
    if not rows:
        return []
    return ["", "## ViSQOL của E3 tại PQ khớp với các đối chứng đầu vào", "",
            "Mỗi đường được ghép ở Audiobox PQ của E3 w=0,25. C2 lấy ViSQOL cao nhất của từng đối chứng "
            "trên các nghiệm phù hợp. Hàng “Cả hai” lấy mức lợi nhỏ hơn trong từng lượt khớp đồng thời IAD-S "
            "và shuffle. ViSQOL đo bản phối bằng điểm MOS-LQO so với bản sạch.", "",
            "| Panel | Nguồn / cặp | PQ đích | Đối chứng | ΔViSQOL [CI95] | Lượt dùng cho CI95 | Lượt dương |",
            "|---|---:|---:|---|---|---|---:|", *rows, "",
            f"[Hiệu, nghiệm và độ phủ ở cả năm w]({report_link(path)})"]


def vocal_recovery(path, *, clean_latent=False):
    if not path.is_file():
        return []
    reference = "C_ORACLE_ROUNDTRIP" if clean_latent else "S"
    arms = ORACLE[1:] if clean_latent else PRACTICAL
    title = "E2 giữ cố định latent sạch E(C)" if clean_latent else "Mức phục hồi giọng của E3 so với S"
    description = ("C3 giữ E(C) như nhau cho decoder gốc và E2. Tử là mức giảm khoảng cách từ giọng tách "
                   "đến stem C so với vòng codec của C, mẫu là phần khoảng cách của vòng codec vượt sàn cùng separator. "
                   "Bảng E2 dùng hai nguồn có giọng, 14 biến thể ghép cặp."
                   if clean_latent else
             "C3 tính R bằng tỉ số hai trung bình nguồn. Tử là mức giảm khoảng cách đến stem C, mẫu là phần "
             "khoảng cách của S vượt sàn theo cùng separator.")
    lines = ["", f"## {title}", "", description + " CI95 lấy mẫu lại nguồn và tính lại cả tỉ số.", "",
             "| w | Separator | Nguồn đủ / đích | Cặp | Tử | Mẫu | R (%) [CI95] | Lượt mẫu số thiếu |",
             "|---:|---|---:|---:|---:|---:|---|---:|"]
    with path.open(newline="") as stream:
        for r in csv.DictReader(stream):
            if r["arm"] not in arms or r["reference_arm"] != reference or r["model"] not in SEPARATORS or not r["recovery"]:
                continue
            ci = (f"[{100*float(r['recovery_lo']):.2f}, {100*float(r['recovery_hi']):.2f}]"
                  if r["recovery_lo"] and r["recovery_hi"] else "[—]")
            lines.append(f"| {int(r['arm'][-4:])/1000:g} | {SEPARATORS[r['model']]} | {r['n_sources']} / {r['n_target']} | {r.get('n_pairs', '—')} "
                         f"| {float(r['numerator']):.5f} | {float(r['denominator']):.5f} "
                         f"| {100*float(r['recovery']):.2f} {ci} | {r['undefined_draws']} |")
    lines.extend(("", f"[Ước lượng R của C3 theo separator]({report_link(path)})"))
    if clean_latent:
        k4 = path.parent.parent / "sc203-c3-v34-oracle-vocal-k4-r1/oracle_vocal_k4.csv"
        if k4.is_file():
            lines[-1] += f" · [C3 đã tính lại ba tỷ lệ và CI95 ở w=1 từ khoảng cách gốc]({report_link(k4)})"
    else:
        k4 = path.parent.parent / "sc203-c3-v34-practical-vocal-k4-r1/practical_vocal_k4.csv"
        if k4.is_file() and path.parent.name != "sc203-c3-v34-vocal-practical32-r1":
            lines[-1] += f" · [Ba R ở w=0,25 tính lại từ khoảng cách gốc trên 17 nguồn]({report_link(k4)})"
        paired_path = path.with_name("vocal_paired.csv")
        dft = [r for r in optional_summary(paired_path) if r.get("arm") == PRACTICAL[1]
               and r.get("reference_arm") == "DFT0_SONIC" and r.get("metric") == "distance_delta"]
        if dft:
            lines.extend(("", "| Bộ tách | Nguồn / cặp | Khoảng cách stem E3 w=0,25 trừ DFT0 w=1 [CI95] |",
                          "|---|---:|---:|"))
            for r in dft:
                lines.append(f"| {SEPARATORS[r['model']]} | {r['n_sources']} / {r['n_pairs']} "
                             f"| {float(r['mean']):+.5f} [{float(r['lo']):+.5f}, {float(r['hi']):+.5f}] |")
            lines.extend(("", f"[Khoảng cách đến stem sạch trên cùng các nguồn]({report_link(paired_path)})"))
    return lines


def read_blend_support(path):
    if not path.is_file():
        return []
    with path.open(newline="") as src:
        return [r for r in csv.DictReader(src)
                if r.get("scope") in {"DEV_FIT32", "FOCUS_union"} and r.get("arm") in PRACTICAL]


def matching_focus_support(points, rows):
    """Annotate the figure only when both fidelity endpoints use the reported draws."""
    effects = [r for r in points if r["scope"] == "FOCUS_union" and r["arm"] == PRACTICAL[1]]
    if {r["metric"] for r in effects} != set(METRICS[1:]):
        return None
    keys = ("n_sources", "n_pairs", "supported_draws", "draws", "seed")
    coverage = {tuple(r.get(k) for k in keys) for r in effects}
    grids = {r.get("grid_points") for r in effects}
    subset_keys = ("n_full_grid_sources", "n_full_grid_pairs", "grid_subset_supported", "grid_subset_draws", "seed")
    for row in rows:
        if (row["scope"] == "FOCUS_union" and row["arm"] == PRACTICAL[1]
                and row.get("grid_subset_interior_only") and row.get("grid_subset_endpoint_supported")
                and (not row.get("grid_points") or grids == {row["grid_points"]})
                and coverage == {tuple(row.get(k) for k in subset_keys)}):
            return row
    return None


def blend_endpoint_support(path, rows=None):
    """Report full-panel endpoint counts and crossings within the measured grid subset."""
    if rows is None:
        rows = read_blend_support(path)
    if not rows:
        return []
    scopes = {"DEV_FIT32": "DEV_FIT32", "FOCUS_union": "FOCUS/vocal"}
    lines = [
        "", "## Miền PQ của blend trên cùng panel", "",
        "Trong mỗi lượt bootstrap theo nguồn, C3 đếm PQ của E3 nằm giữa hai đầu S và X, kể cả bằng đầu mút. "
        "Đây là số lượt chắc chắn có ít nhất một điểm giao khi nối đủ lưới theo α trên cùng hàng. "
        "Một đường không đơn điệu còn có thể giao ở nội điểm dù PQ đích nằm ngoài hai đầu.", "",
        "| Quần thể | w | Nguồn / cặp | Giữa hai đầu / tổng lượt | Dưới cả hai | Trên cả hai | Nguồn / cặp đủ lưới | Chỉ giao ở nội điểm | Không giao toàn lưới |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for row in rows:
        w = int(row["arm"][-4:]) / 1000
        lines.append(
            f"| {scopes[row['scope']]} | {w:g} | {row['n_sources']} / {row['n_pairs']} "
            f"| {row['endpoint_supported_draws']} / {row['draws']} | {row['below_both']} | {row['above_both']} "
            f"| {row['n_full_grid_sources']} / {row['n_full_grid_pairs']} "
            f"| {row.get('interior_only_draws') or '—'} | {row.get('no_crossing_draws') or '—'} |"
        )
    lines.extend(("", "Các cột nội điểm và không giao dùng toàn quần thể của hàng. Dấu gạch chỉ số đếm chưa có. "
                  "Điểm fidelity của blend tại PQ đích còn phụ thuộc vị trí và giá trị của các giao điểm. "
                  f"[Số đếm ghép theo nguồn của C3]({report_link(path)})"))
    subset = [r for r in rows if int(r.get("grid_subset_draws") or 0) > 0]
    if subset:
        lines.extend((
            "", "### Giao điểm trên các nguồn có đủ lưới blend", "",
            "C3 dựng lại PQ đích, hai đầu S và X và cả đường blend trên đúng nguồn và cặp ghi ở từng hàng. "
            "Lượt được hai đầu kẹp và lượt chỉ có giao nhờ nội điểm cộng thành tổng có giao. "
            "Cột nhiều nghiệm đếm một lượt khi có ít nhất hai giá trị α khác nhau. "
            "Một nút chung của hai đoạn kề được tính một lần. Các lượt có nhiều nghiệm nằm trong tổng có giao.", "",
            "| Panel | w | Nguồn / cặp đủ lưới | S/X kẹp PQ | Chỉ có giao nhờ nội điểm | Có giao / tổng "
            "| Thiếu giao | Có ≥2 nghiệm α | Có đoạn phẳng tại PQ đích |",
            "|---|---:|---:|---:|---:|---:|---:|---:|---:|",
        ))
        for row in subset:
            w = int(row["arm"][-4:]) / 1000
            counts = [row.get("grid_subset_" + k) or "—" for k in
                      ("endpoint_supported", "interior_only", "supported", "missing", "multiple_alpha", "flat_target")]
            lines.append(f"| {scopes[row['scope']]} | {w:g} | {row['n_full_grid_sources']} / {row['n_full_grid_pairs']} "
                         f"| {counts[0]} | {counts[1]} | {counts[2]} / {row['grid_subset_draws']} "
                         f"| {counts[3]} | {counts[4]} | {counts[5]} |")
        lines.extend(("", f"[Điểm giao và độ phủ trên đúng tập có đủ lưới]({report_link(path)})"))
        if path.parent.name == "sc203-c3-v34-blend12-support-r1":
            lines.extend(("", "C3-v34-056 dùng 11 mức α cách nhau 0,10. C4-v34-008 đã giao waveform cho "
                          "đủ 16 mức trên 32 nguồn/224 cặp, gồm năm mức bổ sung 0,05, 0,15, 0,25, 0,35 và 0,45. "
                          "[Lưới α cùng yêu cầu chấm M1 và POST](../../outputs/lanes/c4/requests/v34_post_full.json)"))
    return lines


def focus_safeguards(folder, paired):
    """Display the practical quality and attribute error contrasts on the locked mask."""
    attrs = folder / "e3_type_errors.csv"
    margins = (Path(__file__).resolve().parents[2] / "outputs/lanes/c3/devfit32_v34/focus_type_margins.csv")
    if not attrs.is_file() or not margins.is_file():
        return []
    with attrs.open(newline="") as src:
        errors = {
            (r.get("metric"), r.get("arm")): r for r in csv.DictReader(src)
            if r.get("scope") == "locked_single" and r.get("reference") == "S" and r.get("arm") in PRACTICAL
        }
    if not errors:
        return []
    with margins.open(newline="") as src:
        type_margins = list(csv.DictReader(src))
    quality = {
        (r["metric"], r["arm"]): r for r in paired if r.get("scope") == "FOCUS_union"
        and r.get("reference") == "S" and r.get("arm") in PRACTICAL
    }
    lines = [
        "", "## Sai số thuộc tính và chất lượng trên FOCUS", "",
        "Mỗi ô là hiệu E3 trừ S [CI95 pointwise] và số nguồn quan sát. Sai số thuộc tính và KL nhỏ hơn là tốt hơn. "
        "Hàng KL và ViSQOL dùng hợp FOCUS/vocal. Đối với từng thuộc tính trong bảng này, C3 lấy lại các nguồn "
        "mang lỗi đơn tương ứng, giữ cố định số nguồn của loại đó trong mỗi lượt. "
        "M là biên lập kế hoạch của G1 theo đơn vị tương ứng.", "",
        "| Phép so | Biên M | " + " | ".join(f"w={w/1000:g}" for w in WEIGHTS) + " |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    measures = [("KL thô", "kl", "+0,0002743315", quality, "mean_delta", 6),
                ("ViSQOL", "visqol", "−0,02 (cận dưới)", quality, "mean_delta", 4)]
    measures += [(r["type"], r["metric"], f"{float(r['ni_margin']):+.6f}", errors, "delta_error", 6)
                 for r in type_margins]
    for label, metric, margin, data, field, digits in measures:
        cells = []
        for arm in PRACTICAL:
            r = data.get((metric, arm))
            if not r or not r.get(field):
                cells.append("—")
                continue
            ci = "[—]"
            if r["lo"] and r["hi"]:
                ci = f"[{float(r['lo']):+.{digits}f}, {float(r['hi']):+.{digits}f}]"
            cells.append(f"{float(r[field]):+.{digits}f} {ci} (n={r['n_sources']})")
        lines.append(f"| {label} | {margin} | " + " | ".join(cells) + " |")
    lines += ["", "Biên áp dụng cho cận trên, riêng ViSQOL dùng cận dưới. "
              "Ô trống biểu thị phép đo còn thiếu. FAD-CLAP có bảng riêng. "
              f"[Sai số thuộc tính của C3]({report_link(attrs)}) · [Các biên theo loại]({report_link(margins)}) · [Luật G1](../v33/G1_RULE.md)"]
    return lines


def xband_controls(folder, paired, xband=()):
    """Show the paired xband contrast and C2's interpolation of the control means."""
    means_file = Path(__file__).resolve().parents[2] / "outputs/lanes/c2/v34_xband_iads_matched_means.csv"
    error_file = folder / "e3_type_errors.csv"
    arm, control = "IAD_SONIC_w0250", "IAD_S_SONIC_w0250"

    def same_setting(row):
        return (row.get("scope") == "locked_single" and row.get("label") == "xband"
                and row.get("arm") == arm and row.get("reference") == control)

    direct = {r["metric"]: r for r in paired if same_setting(r)}
    if not direct or not means_file.is_file():
        return []
    if error_file.is_file():
        with error_file.open(newline="") as src:
            direct.update((r["metric"], r) for r in csv.DictReader(src) if same_setting(r))
    lines = [
        "", "## Đối chứng IAD-S trên xband đơn lỗi", "",
        "Hiệu cùng w=0,25 là E3 đúng X trừ IAD-S trên cùng các nguồn và biến thể. "
        "Hai chỉ số fidelity tăng khi gần bản sạch hơn. Sai số cosin tăng khi thuộc tính phổ sai lệch nhiều hơn.", "",
        "| Phép đo ở cùng w=0,25 | Nguồn / cặp | Hiệu [CI95 theo nguồn] |",
        "|---|---:|---:|",
    ]
    for metric, label, field in [
        ("mel_ssim", "Mel-SSIM", "mean_delta"), ("mmsnr", "Multi-Mel-SNR (dB)", "mean_delta"),
        ("pq", "Audiobox PQ", "mean_delta"),
        ("attr.xband.cosine_abs_error_after", "Sai số cosin xband", "delta_error"),
    ]:
        r = direct.get(metric)
        if r and r.get(field):
            ci = f"[{float(r['lo']):+.5f}, {float(r['hi']):+.5f}]" if r["lo"] and r["hi"] else "[—]"
            lines.append(f"| {label} | {r['n_sources']} / {r['n_pairs']} | {float(r[field]):+.5f} {ci} |")
    lines += [
        "", f"[Hiệu cùng w của C3]({report_link(folder / 'e3_paired.csv')})"
        + (f" · [Sai số cosin theo mask đã khóa]({report_link(error_file)})" if error_file.is_file() else ""),
        "", "C2-115 nội suy các trung bình trên đường IAD-S để khớp PQ của E3. "
        "Các hàng dưới đây ghi vị trí khớp và hiệu điểm trên toàn bộ nhóm xband.", "",
        "| w của E3 | Nguồn / cặp | PQ đích | w của IAD-S tại PQ đích | Δ Mel-SSIM | Δ Multi-Mel-SNR (dB) |",
        "|---:|---:|---:|---:|---:|---:|",
    ]
    with means_file.open(newline="") as src:
        for r in csv.DictReader(src):
            if (r["stratum"], r["label"]) != ("locked_single", "xband"):
                continue
            if r["point_status"] == "IN_SUPPORT":
                values = (f"{float(r['matched_iads_w']):.5f} | {float(r['delta_mel_ssim']):+.5f}"
                          f" | {float(r['delta_mmsnr_db']):+.5f}")
            else:
                status = "Ngoài miền PQ" if r["point_status"] == "OUTSIDE_SUPPORT" else r["point_status"]
                values = f"{status} | — | —"
            lines.append(f"| {float(r['e3_w']):g} | {r['n_sources']} / {r['n_pairs']} "
                         f"| {float(r['e3_pq']):.5f} | {values} |")
    sources = f"[Điểm ghép theo trung bình của C2]({report_link(means_file)})"
    variants = folder.parent / "locked_single_xband_variants.csv"
    if variants.is_file():
        sources += f" · [Bốn metric theo từng biến thể xband của C3]({report_link(variants)})"
    lines.extend(("", sources))
    intervals = means_file.parent / "v34_xband_source_sensitivity/matched_pq.csv"
    if intervals.is_file():
        lines.extend((
            "", "C2-116 lấy mẫu lại các nguồn, giữ nguyên các cặp của mỗi nguồn được chọn, "
            "rồi dựng lại PQ đích và mọi đoạn của đường IAD-S. Khi PQ đích của toàn nhóm nằm "
            "ngoài miền, một số lượt lấy mẫu vẫn có thể tìm được điểm giao.", "",
            "| w của E3 | Metric | Nguồn / cặp | CI95 đầy đủ | CI95 có điều kiện trên lượt có giao "
            "| Có giao / tổng | Thiếu giao |",
            "|---:|---|---:|---:|---:|---:|---:|",
        ))
        names = {"mel_ssim": "Mel-SSIM", "mmsnr": "Multi-Mel-SNR (dB)"}
        with intervals.open(newline="") as src:
            for row in csv.DictReader(src):
                if row["metric"] not in names:
                    continue
                full = conditional = "—"
                if row["lo"] and row["hi"]:
                    full = f"[{float(row['lo']):+.5f}, {float(row['hi']):+.5f}]"
                elif row["conditional_lo"] and row["conditional_hi"]:
                    conditional = f"[{float(row['conditional_lo']):+.5f}, {float(row['conditional_hi']):+.5f}]"
                lines.append(f"| {float(row['w']):g} | {names[row['metric']]} | {row['n_sources']} / {row['n_pairs']} "
                             f"| {full} | {conditional} | {row['supported_draws']} / {row['draws']} | {row['missing_draws']} |")
        lines.extend(("", f"[Khoảng và độ phủ khi ghép PQ của C2]({report_link(intervals)})"))
    if xband:
        lines.extend(("", "### Sai số cosin ở cùng PQ", "",
                      "E3 được so với sai số cosin **lớn nhất** của IAD-S trong các nghiệm khớp PQ. "
                      "Hiệu dương nghĩa là E3 tái tạo phổ kém hơn IAD-S ở mọi nghiệm. "
                      "Cả hai fidelity tăng khi Mel-SSIM và Multi-Mel-SNR đều cao hơn IAD-S ở mọi nghiệm. "
                      "Điều kiện không kém hơn về xband của G1 so E3 với S.", "",
                      "| w E3 | Nguồn / cặp | Δ sai số cosin [CI95 trên lượt có giao] | Có giao / tổng "
                      "| Cả hai fidelity tăng | Sai số tăng | Cả ba cùng tăng |",
                      "|---:|---:|---:|---:|---:|---:|---:|"))
        for r in xband:
            point = f"{float(r['delta_cosine_vs_max_control']):+.6f}" if r["delta_cosine_vs_max_control"] else "—"
            lo, hi = r["cosine_vs_max_control_conditional_lo"], r["cosine_vs_max_control_conditional_hi"]
            ci = f"[{float(lo):+.6f}, {float(hi):+.6f}]" if lo and hi else "[—]"
            lines.append(f"| {float(r['target_w']):g} | {r['n_sources']} / {r['n_pairs']} | {point} {ci} "
                         f"| {r['supported_draws']} / {r['draws']} | {r['both_fidelities_higher_draws']} "
                         f"| {r['higher_error_than_all_controls_draws']} | {r['both_fidelities_higher_and_error_higher_draws']} |")
        lines.extend(("", f"[Sai số và fidelity trên cùng các lượt khớp IAD-S]({report_link(means_file.parent / XBAND_MATCHED)})"))
        visqol = next((r for r in xband if float(r["target_w"]) == 0.25 and r.get("delta_visqol")), None)
        if visqol:
            path = (means_file.parent / XBAND_MATCHED).with_name("cosine_visqol_at_matched_pq.csv")
            lines.extend(("", f"Ở w E3=0,25, hiệu ViSQOL so với IAD-S là {float(visqol['delta_visqol']):+.5f} MOS-LQO "
                          f"[CI95 {float(visqol['visqol_conditional_lo']):+.5f}, {float(visqol['visqol_conditional_hi']):+.5f}]. "
                          f"Trong {visqol['supported_draws']} lượt có giao, {visqol['all_three_fidelities_higher_draws']} lượt "
                          f"có cả ba fidelity cao hơn. Trong đó {visqol['all_three_fidelities_higher_and_error_higher_draws']} "
                          f"lượt cũng có sai số cosin lớn hơn ở mọi nghiệm. [ViSQOL trên cùng các lượt nguồn]({report_link(path)})"))
    blend_path = intervals.with_name("blend_matched_pq.csv")
    blend = [r for r in optional_summary(blend_path) if r["comparison"] == "matched_pq" and float(r["target_w"]) == 0.25]
    if blend:
        lines.extend(("", "### E3 trừ blend tại PQ của riêng các nguồn xband", "",
                      "C2 khớp blend với PQ của E3 w=0,25 trên các biến thể xband đơn. "
                      "Mỗi CI95 dùng các lượt có giao. Hai fidelity trong cột cuối là Mel-SSIM và Multi-Mel-SNR.", "",
                      "| Lưới | Nguồn / cặp | PQ đích | α tại PQ đích | Metric | Hiệu [CI95] | Có giao / tổng "
                      "| Hai fidelity tăng / có giao |", "|---:|---:|---:|---:|---|---:|---:|---:|"))
        for r in blend:
            roots = json.loads(r["mean_pq_roots"])
            alpha = ", ".join(f"{a:.5f}" if a == z else f"{a:.5f}–{z:.5f}" for a, z in roots) or "—"
            for key, label in (("mel_ssim", "Mel-SSIM"), ("mmsnr", "Multi-Mel-SNR (dB)"), ("visqol", "ViSQOL")):
                point, lo, hi = r["delta_" + key], r[key + "_conditional_lo"], r[key + "_conditional_hi"]
                estimate = f"{float(point):+.5f}" if point else "—"
                ci = f" [{float(lo):+.5f}, {float(hi):+.5f}]" if lo and hi else ""
                lines.append(f"| {r['blend_nodes']} | {r['n_sources']} / {r['n_pairs']} | {float(r['target_pq']):.5f} | {alpha} "
                             f"| {label} | {estimate}{ci} | {r['supported_draws']} / {r['draws']} "
                             f"| {r['both_fidelities_higher_draws']} / {r['supported_draws']} |")
        lines.extend(("", f"[Hai lưới blend và cả năm mức w trên xband]({report_link(blend_path)})"))
    return lines


def fad_results(path, out, shuffle_file=None):
    """Show paired differences in distance to clean music for each delivered reference."""
    scopes = {"DEV_FIT32": "DEV_FIT32", "FOCUS_union": "FOCUS/vocal", "vocal_panel": "Bản phối có giọng"}
    off = PRACTICAL[0]
    names = {"S": "S (PCM16)", off: "E3 w=0 (FLOAT)"}
    with path.open(newline="") as src:
        results = {(r.get("reference"), r.get("scope"), r.get("arm")): r for r in csv.DictReader(src)
                   if r.get("scope") in scopes and r.get("arm") in PRACTICAL and r.get("reference") in names}
    if not results:
        return []
    references = [key for key in names if any(r[0] == key for r in results)]
    if shuffle_file and shuffle_file.is_file():
        same_w = dict(zip(SHUFFLE, PRACTICAL))
        with shuffle_file.open(newline="") as src:
            for row in csv.DictReader(src):
                if (row["scope"] in scopes and row["reference"] == same_w.get(row["arm"])
                        and row["status"] == "COMPLETE" and row["mean"] and row["lo"] and row["hi"]):
                    results["shuffle_minus_e3", row["scope"], row["reference"]] = row
        if any(key[0] == "shuffle_minus_e3" for key in results):
            references.append("shuffle_minus_e3")
    headings = []
    for scope, name in scopes.items():
        row = next((v for (_, k, _), v in results.items() if k == scope), None)
        if row:
            n = row.get("target_sources") or row["n_sources"]
            pairs = row.get("target_pairs") or row["n_pairs"]
            name += f" · {n} nguồn, {pairs} cặp"
        headings.append(name)
    fig, axes = plt.subplots(len(references), len(scopes), figsize=(11, 0.9 + 2.7 * len(references)),
                             sharey="row" if "shuffle_minus_e3" in references else True, squeeze=False)
    fig.subplots_adjust(left=0.085, right=0.985, bottom=0.14, top=0.79 if len(references) == 1 else 0.86,
                        wspace=0.14, hspace=0.37)
    title = "FAD-CLAP theo hệ so sánh" if "shuffle_minus_e3" in references else "FAD-CLAP của E3 theo hệ tham chiếu"
    fig.suptitle(title, x=0.085, ha="left", weight="bold")
    fig.text(0.085, 0.875 if len(references) == 1 else 0.925,
             "Hiệu khoảng cách đến phân phối sạch. Thanh dọc là CI95 theo nguồn.", fontsize=9)
    lines = [
        "", "## FAD-CLAP của E3 trên latent dự đoán", "",
        "Mỗi hiệu lấy FAD của E3 đến phân phối sạch trừ FAD của hệ tham chiếu đến cùng phân phối. "
        "C3 cân đều nguồn và chia trọng số cho các biến thể đủ điều kiện trong từng nguồn. "
        "Cả hai FAD được tính lại trong mỗi lượt bootstrap. CI95 pointwise dùng 10.000 lượt theo nguồn, seed 20261120.",
        "", "| Hệ tham chiếu | w | " + " | ".join(headings) + " |", "|---|---:|---:|---:|---:|",
    ]
    for i, reference in enumerate(references):
        arms = PRACTICAL[1:] if reference == off else PRACTICAL
        strengths = [int(a[-4:]) / 1000 for a in arms]
        cells = {a: [] for a in arms}
        color = {"S": "#185b60", off: "#644d88", "shuffle_minus_e3": "#a13064"}[reference]
        for j, scope in enumerate(scopes):
            ax = axes[i, j]
            ax.axhline(0, color="#67737a", linewidth=0.8)
            if reference == "S" and scope == "FOCUS_union":
                ax.axhline(0.02, color="#a85118", linestyle="--", linewidth=1)
                ax.annotate("Biên +0,02", (0.02, 0.02), xycoords=("axes fraction", "data"),
                            xytext=(0, 3), textcoords="offset points", color="#894215", fontsize=8)
            means = []
            for arm, x in zip(arms, strengths):
                r = results.get((reference, scope, arm))
                if not r or not r["mean"]:
                    cells[arm].append("—")
                    means.append(float("nan"))
                    continue
                point = float(r["mean"])
                complete_row = r["status"] in ("COMPLETE", "MATCH", "INDEPENDENT_ESTIMATE") and r.get("coverage", "FULL") == "FULL"
                interval = "[—]"
                if r["lo"] and r["hi"]:
                    low, high = float(r["lo"]), float(r["hi"])
                    interval = f"[{low:+.5f}, {high:+.5f}]"
                    if complete_row:
                        ax.vlines(x, low, high, color=color, linewidth=1.3)
                        ax.hlines((low, high), x-0.017, x+0.017, color=color, linewidth=1.3)
                note = "" if complete_row else f" ({r['status']}, {r['n_sources']} nguồn, {r['n_pairs']} cặp)"
                cells[arm].append(f"{point:+.5f} {interval}{note}")
                means.append(point if complete_row else float("nan"))
            ax.plot(strengths, means, "-o", color=color, linewidth=1.2, markersize=4)
            if i == 0:
                ax.set_title(headings[j], fontsize=10, loc="left")
            if j == 0:
                ylabel = "FAD shuffle − E3 đúng X" if reference == "shuffle_minus_e3" else f"FAD E3 − {names[reference]}"
                ax.set_ylabel(ylabel)
            if i == len(references)-1:
                ax.set_xlabel("Mức w")
            ax.set_xlim(-0.065, 1.065)
            ax.set_xticks([w/1000 for w in WEIGHTS], ["0", "0,25", "0,50", "0,75", "1"])
            ax.spines[["top", "right"]].set_visible(False)
        if reference != "shuffle_minus_e3":
            for arm, x in zip(arms, strengths):
                lines.append(f"| {names[reference]} | {x:g} | " + " | ".join(cells[arm]) + " |")
    figure = "P1_FAD_E3.png"
    fig.savefig(out / figure, dpi=160)
    plt.close(fig)
    verification = ""
    if off in references:
        reproduced = sum(r["status"] == "MATCH" for r in results.values())
        added = sum(r["status"] == "INDEPENDENT_ESTIMATE" for r in results.values())
        if reproduced or added:
            verification = (f"C3 đã tái lập {reproduced} hiệu so với S từ embedding gốc bằng SVD và ước lượng thêm "
                            f"{added} hiệu so với E3 w=0 bằng cùng lượt lấy mẫu. ")
    lines.extend(["", f"![Các hiệu FAD-CLAP theo hệ tham chiếu và CI95]({figure})", "",
                  verification + "Biên lập kế hoạch +0,02 áp dụng cho hiệu E3 trừ S trên hợp FOCUS/vocal. "
                  "E3 w=0 dùng cùng renderer FLOAT với các mức w dương. S là tham chiếu PCM16. "
                  "Các panel chồng lấn theo nguồn. Cột bản phối có giọng dùng embedding của cả bản phối. "
                  f"[FAD-CLAP của C3]({report_link(path)}) · [Hai tham chiếu waveform tại w=0](../v33/PRECISION_AND_EXPORT.md)"])
    if "shuffle_minus_e3" in references:
        lines.extend(("", "Hàng cuối của hình lấy FAD của shuffle trừ FAD của E3 đúng X tại cùng w. "
                      f"Mỗi hàng dùng chung thang dọc giữa ba panel. [Hiệu FAD của phép hoán đổi]({report_link(shuffle_file)})"))
    return lines


def post_complement(panels, path):
    """Add the separately delivered POST scores to the four-track E2 cohort."""
    pilot = panels.get("DEV_FIT_E2_4")
    if not pilot or not path.is_file():
        return []
    with path.open(newline="") as src:
        scores = {
            (r["metric"], r["reference"]): r for r in csv.DictReader(src)
            if r["scope"] == "DEV_FIT_E2_4" and r["arm"] == "POST"
            and r["n_sources"] == r["target_sources"] == "4" and r["n_pairs"] == "28"
            and r["metric"] in {"pq", "visqol"} and r["reference"] in {"absolute", "S"}
            and all(r[k] for k in ("mean", "lo", "hi"))
        }
    if not scores:
        return []
    absolute_pq = scores.get(("pq", "absolute"))
    if absolute_pq and "pq" in pilot:
        pq = pilot["pq"]
        if not (value(pq, "POST") and pq.get("POST_n") == "4" and pq.get("POST_pairs") == "28"):
            for field in ("mean", "lo", "hi"):
                pq[f"POST_{field}"] = absolute_pq[field]
            pq["POST_n"], pq["POST_pairs"] = absolute_pq["n_sources"], absolute_pq["n_pairs"]
    lines = [
        "## Bộ hậu lọc POST trên bốn nguồn E2", "",
        "C3 cân đều bốn nguồn, mỗi nguồn có bảy biến thể. Các khoảng là CI95 pointwise theo nguồn. "
        "PQ của POST thuộc cùng bốn nguồn đã có Mel-SSIM và Multi-Mel-SNR.", "",
        "| Chỉ số | Nguồn / cặp | POST [CI95] | POST trừ S [CI95] |",
        "|---|---:|---:|---:|",
    ]
    for metric, label in (("pq", "Audiobox PQ"), ("visqol", "ViSQOL")):
        if not any((metric, ref) in scores for ref in ("absolute", "S")):
            continue
        cells = []
        for ref in ("absolute", "S"):
            row = scores.get((metric, ref))
            if row:
                fmt = ".5f" if ref == "absolute" else "+.5f"
                mean, lo, hi = (format(float(row[key]), fmt) for key in ("mean", "lo", "hi"))
                cells.append(f"{mean} [{lo}, {hi}]")
            else:
                cells.append("—")
        lines.append(f"| {label} | 4 / 28 | " + " | ".join(cells) + " |")
    lines.extend(("", f"[Điểm POST và các hiệu ghép của C3]({report_link(path)})", ""))
    return lines


def post_panel_contrasts(path):
    if not path.is_file():
        return []
    panels = {"DEV_FIT32": "DEV_FIT32", "FOCUS_union": "FOCUS/vocal"}
    measures = {"pq": "Audiobox PQ", "mel_ssim": "Mel-SSIM", "mmsnr": "Multi-Mel-SNR (dB)",
                "visqol": "ViSQOL", "lsd": "LSD", "kl": "KL"}
    with path.open(newline="") as stream:
        rows = [r for r in csv.DictReader(stream) if r["stratum"] == "population" and r["label"] in panels
                and r["arm"] == "POST" and r["reference"] == "S" and r["metric"] in measures and r["mean"]]
    if not any(r["metric"] == "pq" and r["n"] == r["eligible_sources"] for r in rows):
        return []
    lines = ["## POST trừ S trên DEV_FIT32 và FOCUS", "",
             "Số nguồn và số cặp có điểm được ghi trên tổng số đủ điều kiện. "
             "Mỗi CI95 dùng các nguồn có đủ cả POST và S cho phép đo đó.", "",
             "| Panel | Metric | Nguồn | Cặp | Hiệu [CI95] |", "|---|---|---:|---:|---|"]
    for r in rows:
        ci = f"[{float(r['lo']):+.5f}, {float(r['hi']):+.5f}]" if r["lo"] and r["hi"] else "—"
        lines.append(f"| {panels[r['label']]} | {measures[r['metric']]} | {r['n']}/{r['eligible_sources']} "
                     f"| {r['n_pairs']}/{r['eligible_pairs']} | {float(r['mean']):+.5f} {ci} |")
    return [*lines, "", f"[Hiệu ghép trên từng quần thể của C3]({report_link(path)})", ""]


def baseline_quality_summary(folder):
    scores_path, fad_path = folder / "focus_scores.csv", folder / "fad32.csv"
    arms = {"POST": "POST", "DFT0_SONIC": "DFT0 w=1"}
    panels = {"DEV_FIT32": ("DEV_FIT32", "32", "224"), "FOCUS_union": ("FOCUS/vocal", "28", "140"),
              "vocal_panel": ("Bản phối có giọng", "17", "119")}
    scalar = {(r["label"], r["arm"], r["metric"]): r for r in optional_summary(scores_path)
              if r["stratum"] == "population" and r["reference"] == "S" and r["metric"] in ("pq", "visqol")
              and r["arm"] in arms and r["label"] in panels}
    fad = {(r["scope"], r["arm"]): r for r in optional_summary(fad_path)
           if r["reference"] == "S" and r["status"] == "COMPLETE" and r["arm"] in arms and r["scope"] in panels}
    rows = []
    for scope, (panel, n, pairs) in panels.items():
        for arm, label in arms.items():
            pq, vi = (scalar.get((scope, arm, metric)) for metric in ("pq", "visqol"))
            distance = fad.get((scope, arm))
            if not all(r and (r["n"], r["n_pairs"]) == (n, pairs) for r in (pq, vi)):
                continue
            if not distance or (distance["n_sources"], distance["n_pairs"]) != (n, pairs):
                continue
            cells = [f"{float(r['mean']):+.5f} [{float(r['lo']):+.5f}, {float(r['hi']):+.5f}]"
                     for r in (pq, vi, distance)]
            rows.append(f"| {panel} | {label} | {n} / {pairs} | " + " | ".join(cells) + " |")
    if not rows:
        return []
    sources = f"[PQ và ViSQOL của C3]({report_link(scores_path)}) · [FAD-CLAP của C3]({report_link(fad_path)})"
    k4_path = folder.parent / "sc203-c3-v34-baseline-quality32-k4-r1/baseline_quality_k4.csv"
    checked = {(r["arm"], r["metric"]) for r in optional_summary(k4_path)
               if (r["scope"], r["reference"], r["n_sources"], r["n_pairs"], r["draws"], r["seed"], r["k4_status"]) ==
               ("DEV_FIT32", "S", "32", "224", "10000", "20261120", "MATCH")}
    if checked == {(arm, metric) for arm in arms for metric in ("pq", "visqol", "fad_clap")}:
        sources += f" · [K4 của sáu hiệu trên 32 nguồn/224 cặp]({report_link(k4_path)})"
    return ["", "### Chất lượng POST và DFT0 trên các panel đủ điểm", "",
             "Các hiệu lấy từng phương án trừ S trên cùng nguồn và biến thể. PQ và ViSQOL cao hơn là thuận lợi. "
             "FAD-CLAP thấp hơn biểu thị phân bố embedding gần bản sạch hơn.", "",
             "| Panel | Phương án | Nguồn / cặp | ΔPQ [CI95] | ΔViSQOL [CI95] | ΔFAD-CLAP [CI95] |",
             "|---|---|---:|---:|---:|---:|", *rows, "",
             sources]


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
    parser.add_argument(
        "--fad-summary",
        type=Path,
        help="C3's completed paired FAD analysis, delivered separately from the scalar scores",
    )
    parser.add_argument("--paper-frozen-figure", type=Path, metavar="PDF",
                        help="Export the independently checked matched-blend contrasts for the frozen candidate.")
    parser.add_argument("--post-summary", type=Path, help="C3's four-source POST PQ and ViSQOL summary")
    parser.add_argument("--comparison-dir", type=Path, help="C3 summary directory containing e3_paired.csv")
    parser.add_argument("--joint-dir", type=Path, help="C3 directory with joint controls and blend support on the matching grid")
    parser.add_argument("--vocal-pair-dir", type=Path,
                        help="C3's partial or full paired stem release for the frozen prompt-vocal candidate.")
    parser.add_argument("--ablation-dir", type=Path,
                        help="C3's e3_paired.csv directory for trained no-prompt and no-vocal comparisons.")
    parser.add_argument("--ablation-scalars", type=Path, metavar="CSV",
                        help="Add fixed-strength ablation ViSQOL from a separate C3 e3_paired.csv release.")
    parser.add_argument("--matched-quality", action="append", type=Path, default=[], metavar="CSV",
                        help="Add C3's verified matched-PQ ViSQOL for frozen H-C1. Repeat for separate releases.")
    parser.add_argument("--operating-dir", type=Path, action="append", default=[],
                        help="Add a C3 FOCUS operating_points.csv directory for the four paired fidelity contrasts.")
    parser.add_argument("--eq-dir", type=Path, help="C3 summary directory for the single-effect FOCUS EQ comparator")
    parser.add_argument("--candidate-e0", nargs=2, metavar=("JOINT_POWER_CSV", "ARM"),
                        help="Show C3's full-rule power at this exact candidate arm and operating strength.")
    args = parser.parse_args()
    if args.candidate_e0 and not Path(args.candidate_e0[0]).is_file():
        parser.error(f"Missing candidate E0 summary: {args.candidate_e0[0]}")
    panels = {}
    with args.csv.open(newline="") as src:
        for row in csv.DictReader(src):
            panels.setdefault(row["cohort"], {})[row["metric"]] = row
    base = Path(__file__).resolve().parents[2] / "outputs/lanes/c3/devfit32_v34"
    allarms = args.csv.parent.name == "sc203-c3-v34-allarms-full32-r1"
    current_dashboard = allarms or args.csv.parent.name == "sc203-c3-v34-shuffle-quality32-r2"
    c2_dir = base.parent.parent / "c2"
    freeze = c2_dir / "jobs/c2-v34-r2-selection-focus-r1/collected/round2-selection/result.json"
    selected = json.loads(freeze.read_text()) if freeze.is_file() else None
    vocal_pair_dir = args.vocal_pair_dir or base / "sc203-c3-v34-hc1-frozen-vocal17-k4-r1"
    vocal_control_path = base / "sc203-c3-v34-hc1-vocal-blend-control17-r1/frozen_vocal_controls.csv"
    paired_vocal_lines = []
    if selected and (args.vocal_pair_dir or current_dashboard):
        paired_vocal_lines = frozen_paired_vocals(vocal_pair_dir, selected, vocal_control_path)
    if args.vocal_pair_dir and not paired_vocal_lines:
        parser.error(f"No paired vocal summary for the selected candidate in {vocal_pair_dir}")
    ablation_lines, ablation_focus = [], {}
    ablation_dir = args.ablation_dir or base / "sc203-c3-v34-ablations-paired32-r2"
    ablation_quality = args.ablation_dir or base / "sc203-c3-v34-ablations-quality-paired32-r1"
    visqol_dirs = [base / "sc203-c3-v34-ablations-visqol32-r1"] if current_dashboard and not args.ablation_dir else []
    if args.ablation_scalars and not args.ablation_scalars.is_file():
        parser.error(f"Missing ablation scalar release: {args.ablation_scalars}")
    if selected and (args.ablation_dir or args.ablation_scalars or current_dashboard):
        ablation_lines, ablation_focus = frozen_ablations(ablation_dir / "e3_paired.csv", selected,
                                                         quality_folder=ablation_quality, scalar_path=args.ablation_scalars,
                                                         published_scalars=[d / "e3_paired.csv" for d in visqol_dirs])
    if (args.ablation_dir or args.ablation_scalars) and not ablation_lines:
        parser.error(f"No trained ablation contrasts for the selected candidate in {args.ablation_scalars or ablation_dir}")
    profile = base / "sc203-c3-v34-hc1-operating-quality32-k4-r1"
    verified_mixture = base / "sc203-c3-v34-hc1-frozen0500-k4-r1/frozen_operating_k4.csv"
    matched_quality = []
    if selected and (args.matched_quality or current_dashboard):
        for path in args.matched_quality:
            if not path.is_file():
                parser.error(f"Missing matched quality release: {path}")
        quality_folders = dict.fromkeys([*(args.operating_dir or [profile]), ablation_dir, *visqol_dirs, ablation_quality])
        published = [folder / "matched_lsd_visqol.csv" for folder in quality_folders]
        matched_quality = frozen_matched_visqol(args.matched_quality or published, verified_mixture, selected,
                                                published_paths=published if args.matched_quality and current_dashboard else ())
    if args.matched_quality and not matched_quality:
        parser.error("No verified matched ViSQOL comparison for the frozen candidate in the supplied releases")
    candidate_power, candidate_arm = [], None
    candidate_e0 = args.candidate_e0
    released_power = base / "sc203-c3-v34-hc1-frozen0500-power-r1/joint_power.csv"
    if not candidate_e0 and current_dashboard and selected and released_power.is_file():
        candidate_e0 = released_power, selected["selected_arm"]
    if candidate_e0:
        power_file, candidate_arm = candidate_e0
        family = candidate_arm.rsplit("_w", 1)[0]
        bound_selection = selected if selected and family == selected["selected_arm"].rsplit("_w", 1)[0] else None
        try:
            candidate_power = design_power_summary(Path(power_file), candidate_arm, selection=bound_selection)
            design_k4 = base / "sc203-c3-v34-hc1-full-design-k4-r1/frozen_full_design_k4.csv"
            if bound_selection and Path(power_file).resolve() == released_power and design_k4.is_file():
                candidate_power[-1] += f" · [Năm cỡ mẫu do C3 tính lại độc lập]({report_link(design_k4)})"
        except ValueError as exc:
            parser.error(str(exc))
    post_path = args.post_summary or base / "sc203-c3-v34-post4-complements-r1/post_summary.csv"
    post_lines = post_complement(panels, post_path)
    post_lines.extend(post_panel_contrasts(args.csv.with_name("focus_scores.csv")))
    if allarms:
        post_lines.extend(baseline_quality_summary(args.csv.parent))
    if args.paper_frozen_figure:
        try:
            plot_paper_frozen_blend(verified_mixture, selected, args.paper_frozen_figure)
        except ValueError as exc:
            parser.error(str(exc))
    if args.paper_figure:
        plot_paper_oracle(panels["DEV_FIT_E2_4"], args.paper_figure)
    # E2 and the full cohort are distinct. Never draw a point with PQ from a subset.
    full = panels["DEV_FIT32"]
    round_two_scores = profile / "arm_summary.csv"
    frozen_arm = None
    if allarms and selected:
        checked_point = frozen_panel_points(verified_mixture, selected).get("DEV_FIT32")
        if add_prompt_vocal_curve(full, round_two_scores, checked_point):
            frozen_arm = selected["selected_arm"]
    if all(complete(full, a, 32) for a in BLEND) and any(
        complete(full, a, 32) for a in PRACTICAL[1:] + ORACLE[1:]
    ):
        n, cohort = 32, "DEV_FIT32"
    else:
        n, cohort = 4, "DEV_FIT_E2_4"
    rows = panels[cohort]
    blend = GATE_BLEND if all(complete(rows, arm, n) for arm in MIDPOINTS) else BLEND
    available = all(complete(rows, arm, n) for arm in blend)
    contrasts = []
    curve = PRACTICAL if any(complete(rows, arm, n) for arm in PRACTICAL) else ORACLE
    method = "IAD thực dụng" if curve == PRACTICAL else "IAD oracle"
    for arm in curve:
        if available and complete(rows, arm, n):
            q = value(rows["pq"], arm)[0]
            ref = interpolate(rows, q, blend)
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
    positive = sum(ms > 0 and snr > 0 for _, _, ms, snr in contrasts)
    panel_name = "của panel ban đầu" if cohort == "DEV_FIT_E2_4" else "DEV_FIT32"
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
    comparison_dir = args.comparison_dir or args.csv.parent
    # This release updates the absolute scores and baseline spreads only.
    if args.comparison_dir is None and comparison_dir.name == "sc203-c3-v34-reference-post-tables-r1":
        if not (comparison_dir / "e3_paired.csv").is_file():
            comparison_dir = comparison_dir.parent / "sc203-c3-v34-blend-checkpoint-summary-r1"
    if args.comparison_dir is None and comparison_dir.name == "sc203-c3-v34-e3-visqol-guard-power-r2":
        if not (comparison_dir / "e3_paired.csv").is_file():
            comparison_dir = comparison_dir.parent / "sc203-c3-v34-dft0-e0-scalar32-r1"
    paired_file = comparison_dir / "e3_paired.csv"
    if args.comparison_dir is not None and not paired_file.is_file():
        parser.error(f"Missing paired summary in {comparison_dir}")
    paired = []
    if paired_file.is_file():
        with paired_file.open(newline="") as src:
            paired = list(csv.DictReader(src))
    blend_points = [r for r in paired if r.get("scope") in ("DEV_FIT32", "FOCUS_union")
                    and r.get("reference") == "BLEND_AT_MATCHED_PQ" and r.get("arm") in PRACTICAL
                    and r.get("metric") in METRICS[1:] and r.get("mean_delta") and r.get("target_pq")]
    dft_release = any(r.get("scope") == "DEV_FIT32" and r.get("reference") == "DFT0_SONIC"
                      and r.get("arm") == PRACTICAL[1] and r.get("metric") == "pq"
                      and r["mean_delta"] and r["n_sources"] == "32" and r["n_pairs"] == "224" for r in paired)
    grid_sizes = {r["grid_points"] for r in paired if r.get("reference") == "BLEND_AT_MATCHED_PQ"
                  and r.get("arm") in PRACTICAL and r.get("grid_points")}
    joint_dir = args.joint_dir or comparison_dir
    if args.joint_dir is None and dft_release and not (joint_dir / "e3_joint_controls.csv").is_file():
        if grid_sizes == {"11"}:
            joint_dir = comparison_dir.parent / "sc203-c3-v34-shuffle-joint11-r1"
        elif grid_sizes == {"16"}:
            joint_dir = base / "sc203-c3-v34-e3-blend16-full32-r1"
    support_file = joint_dir / "e3_pq_support.csv"
    grid_name = "lưới blend"
    common_lines, iads_range = [], None
    if comparison_dir.name == "sc203-c3-v34-blend-checkpoint-summary-r1":
        grid_name = "lưới 11 mức"
        common_lines, iads_range = common_pq_results(base.parent.parent / "c2/v34_blend_iads_common_pq.csv",
                                                    blend_points, 11)
        detailed = comparison_dir.parent / "sc203-c3-v34-blend12-support-r1/e3_pq_support.csv"
        if detailed.is_file():
            support_file = detailed
    if len(grid_sizes) == 1:
        grid_name = f"lưới {next(iter(grid_sizes))} mức"
    joint_file = joint_dir / "e3_joint_controls.csv"
    if args.joint_dir and not joint_file.is_file():
        parser.error(f"Missing e3_joint_controls.csv in {args.joint_dir}")
    if joint_file.is_file():
        common_lines, iads_range = c3_joint_controls(joint_file, blend_points)
    eq_dir = args.eq_dir
    if eq_dir is None and allarms:
        eq_dir = args.csv.parent
    if eq_dir is None and (joint_file.is_file() or comparison_dir.name == "sc203-c3-v34-blend-checkpoint-summary-r1"):
        eq_dir = base / "sc203-c3-v34-deepafx-blend16-r1"
        if not (eq_dir / "focus_eq_summary.csv").is_file():
            eq_dir = base / "sc203-c3-v34-deepafx-eq16-summary-r2"
    eq_lines, eq_comparisons = focus_eq_results(eq_dir) if eq_dir is not None else ([], {})
    support_rows = read_blend_support(support_file)
    focus_support = matching_focus_support(blend_points, support_rows)
    conditioning_lines, conditioning_points = [], {}
    xband, stems = [], {}
    if dft_release:
        conditioning_lines, conditioning_points = joint_conditioning_controls(
            c2_dir / "v34_conditioning_joint_pq.csv", full)
        xband_file = (c2_dir / XBAND_MATCHED).with_name("cosine_visqol_at_matched_pq.csv")
        xband = [r for r in optional_summary(xband_file if xband_file.is_file() else c2_dir / XBAND_MATCHED)
                 if r["comparison"] == "matched_pq" and float(r["target_w"]) > 0]
        for path in (STEMS_FULL, STEMS_MATCHED):
            panel = [r for r in optional_summary(c2_dir / path) if float(r["e3_w"]) == 0.25]
            if panel:
                stems[path] = panel
    operating_dirs = list(args.operating_dir)
    e3_operating = base / "sc203-c3-v34-operating-e3-focus-r1"
    if grid_sizes == {"16"} and dft_release and (e3_operating / "operating_points.csv").is_file():
        operating_dirs.insert(0, e3_operating)
    hc1_operating = base / "sc203-c3-v34-hc1-operating-focus-r1"
    current_hc1 = (current_dashboard and grid_sizes == {"16"}
                   and dft_release and (hc1_operating / "operating_points.csv").is_file())
    quality_lines = []
    if current_hc1 and selected:
        for folder in dict.fromkeys(args.operating_dir or [profile]):
            if (folder / "operating_points.csv").is_file() and (folder / "operating_guards.csv").is_file():
                quality_lines.extend(frozen_quality_summary(folder, selected))
    if current_hc1 and not args.operating_dir:
        operating_dirs.append(profile if quality_lines else hc1_operating)
    operating_lines = operating_point_summary(operating_dirs, out,
        base / "sc203-c3-v34-operating-e3-fit-vocal-r1/operating_points.csv")
    if operating_lines:
        operating_lines.extend(mix_vocal_joint_k4(
            base / "sc203-c3-v34-mix-vocal-joint17-k4-r1/mix_vocal_joint_k4.csv"))
    e2_rows = panels.get("DEV_FIT_E2_4")
    plot(rows, n, full, out / fig_name, blend_points, focus_support, grid_name,
         iads_range, eq_comparisons, conditioning_points, e2_rows, xband=xband, stems=stems, frozen_arm=frozen_arm)
    e3_w1 = [r for r in paired if r.get("scope") == "DEV_FIT32" and r.get("arm") == PRACTICAL[-1]]
    vs_s = {r["metric"]: r for r in e3_w1 if r["reference"] == "S" and r["n_sources"] == "32"
            and r["n_pairs"] == "224" and r["mean_delta"]}
    match = next((r for r in e3_w1 if r["reference"] == "BLEND_AT_MATCHED_PQ" and r["metric"] == "mel_ssim"), None)
    if n != 32 and all(m in vs_s for m in METRICS) and match:
        lead = (
            f"Trên 32 nguồn DEV_FIT32, ở w=1 E3 trừ S có Mel-SSIM {float(vs_s['mel_ssim']['mean_delta']):+.4f}, "
            f"Multi-Mel-SNR {float(vs_s['mmsnr']['mean_delta']):+.3f} dB và Audiobox PQ {float(vs_s['pq']['mean_delta']):+.4f}, "
            f"còn phép ghép với blend tại cùng PQ đủ lưới trên {match['n_sources']}/{match['target_sources']} nguồn."
        )
    elif reference_coverage and n != 32:
        q_s = value(full["pq"], "S")[0]
        q_x = value(full["pq"], "X")[0]
        mel_gap = value(full["mel_ssim"], "S")[0] - value(full["mel_ssim"], "X")[0]
        lead = (
            f"Trên 32 nguồn, hiệu S − X là {q_s-q_x:+.3f} PQ và {mel_gap:+.3f} Mel-SSIM, "
            "còn phép so IAD với đường blend tại cùng PQ mới có trên bốn nguồn E2."
        )
    control_match = next((
        r for r in paired
        if r.get("scope") == "DEV_FIT32" and r.get("arm") == "IAD_SONIC_w0250"
        and r["reference"] == "IAD_S_AT_MATCHED_PQ" and r["metric"] == "mel_ssim"
        and r["n_sources"] == "32" and r["n_pairs"] == "224" and r["mean_delta"]
    ), None)
    if n != 32 and control_match and match and control_match.get("supported_draws"):
        lead = (
            f"Trên 32 nguồn DEV_FIT32, ở PQ của E3 w=0,25, IAD-S có điểm giao trong "
            f"{control_match['supported_draws']}/{control_match['draws']} lượt bootstrap, "
            f"còn tại w=1 phép so với blend đủ lưới trên {match['n_sources']}/{match['target_sources']} nguồn."
        )
    w1 = {r["metric"]: r for r in blend_points if r["scope"] == "DEV_FIT32" and r["arm"] == PRACTICAL[-1]}
    if all(k in w1 for k in METRICS[1:]) and int(w1["mel_ssim"]["n_sources"]) > 4:
        mel, snr = w1["mel_ssim"], w1["mmsnr"]
        shared = all(mel.get(k) == snr.get(k) for k in ("n_sources", "n_pairs", "supported_draws", "draws"))
        bounds = [(r["lo"] or r.get("conditional_lo"), r["hi"] or r.get("conditional_hi")) for r in (mel, snr)]
        if shared and all(lo and hi for lo, hi in bounds) and snr.get("supported_draws") and snr.get("draws"):
            interval = "CI95 có điều kiện" if int(snr["supported_draws"]) < int(snr["draws"]) else "CI95"
            mel_ci, snr_ci = [f"[{float(lo):+.5f}, {float(hi):+.5f}]" for lo, hi in bounds]
            lead = (
                f"Trên {snr['n_sources']}/{snr['target_sources']} nguồn DEV_FIT32 đủ {grid_name} ở w=1, "
                f"E3 trừ blend tại PQ khớp đạt {float(mel['mean_delta']):+.5f} Mel-SSIM {mel_ci} và "
                f"{float(snr['mean_delta']):+.5f} dB Multi-Mel-SNR {snr_ci} "
                f"({interval} theo nguồn, {snr['supported_draws']}/{snr['draws']} lượt có giao)."
            )
    dft = {r["metric"]: r for r in paired if r["scope"] == "DEV_FIT32" and r["arm"] == PRACTICAL[1]
           and r["reference"] == "DFT0_SONIC" and r["n_sources"] == r["target_sources"]
           and r["n_pairs"] == r["target_pairs"] and r.get("mean_delta")}
    blend_at_quarter = next((r for r in blend_points if r["scope"] == "DEV_FIT32"
                             and r["arm"] == PRACTICAL[1] and r["metric"] == "mel_ssim"), None)
    if all(k in dft for k in METRICS) and blend_at_quarter:
        lead = (f"Ở w=0,25 trên {dft['pq']['n_sources']} nguồn DEV_FIT32, E3 trừ DFT0 thực dụng đạt "
                f"{float(dft['mel_ssim']['mean_delta']):+.5f} Mel-SSIM và {float(dft['mmsnr']['mean_delta']):+.5f} dB "
                f"Multi-Mel-SNR, còn phép so với blend ở cùng PQ trên {grid_name} có "
                f"{blend_at_quarter['n_sources']}/{blend_at_quarter['target_sources']} nguồn.")
    quarter = {(r["scope"], r["metric"]): r for r in blend_points if r["arm"] == PRACTICAL[1]
               and r["n_sources"] == r["target_sources"] and r["n_pairs"] == r["target_pairs"]}
    headline_rows = []
    if len(quarter) == 4 and len(grid_sizes) == 1:
        for scope, label in (("DEV_FIT32", "DEV_FIT32"), ("FOCUS_union", "FOCUS/vocal")):
            mel, snr = (quarter[scope, m] for m in METRICS[1:])
            mel_point, mel_ci, _ = matched_estimate(mel, "mean_delta", "supported_draws")
            snr_point, snr_ci, _ = matched_estimate(snr, "mean_delta", "supported_draws")
            headline_rows.append(f"| {label} | {mel['n_sources']} / {mel['n_pairs']} | {mel_point} {mel_ci} "
                                 f"| {snr_point} {snr_ci} | {mel['supported_draws']} / {mel['draws']} |")
        full_snr, focus_snr = (quarter[scope, "mmsnr"] for scope in ("DEV_FIT32", "FOCUS_union"))
        a, ci_a, _ = matched_estimate(full_snr, "mean_delta", "supported_draws")
        b, ci_b, _ = matched_estimate(focus_snr, "mean_delta", "supported_draws")
        lead = (f"Ở PQ khớp trên {grid_name}, E3 w=0,25 trừ blend đạt {a} dB Multi-Mel-SNR {ci_a} trên "
                f"{full_snr['n_sources']} nguồn DEV_FIT32 và {b} dB {ci_b} trên {focus_snr['n_sources']} nguồn FOCUS "
                "(CI95 theo nguồn ở các lượt có giao).")
    sensitivity = (blend_grid_sensitivity(quarter, base / "sc203-c3-v34-e3-blend11-full32-r1/e3_paired.csv")
                   if grid_sizes == {"16"} else [])
    headline_source = f"[Hiệu ghép và miền PQ của C3]({report_link(paired_file)})"
    if headline_rows:
        knots = next(iter(grid_sizes))
        checked = base / f"sc203-c3-v34-blend{knots}-w025-k4-r1/e3_blend_k4.csv"
        if checked.is_file():
            headline_source += f" · [Phép tính lại từ PQ và fidelity gốc ở w=0,25]({report_link(checked)})"
    selection_lines = []
    if current_hc1 and selected:
        if (selected["scope"], selected["status"], selected["selection_basis"], selected["c3_output"].split("/")[-1]) == (
                "FOCUS_union", "COMPLETE_ROUND2_SELECTION", "DESCRIPTIVE_FALLBACK", hc1_operating.name):
            point = selected["points"][selected["selected_arm"]]
            w = f"{selected['selected_w']:g}".replace(".", ",")
            lead = (f"C2 đã khóa prompt-vocal w={w} theo nhánh mô tả trên FOCUS "
                    f"({selected['n_sources']} nguồn/{selected['n_pairs']} cặp). Ở điểm đó, "
                    f"{point['joint_wins']}/{selected['draws']} lượt thắng cả hai fidelity trước blend và DFT0.")
            selection_lines = ["", "Trong gói dùng khi FREEZE, cả bốn w dương vượt biên điểm xband. Ở điểm đã khóa, "
                               "KL cũng vượt biên. Khi chọn w, C2 có sáu trong tám chỉ số bảo vệ. ViSQOL và FAD-CLAP "
                               "được chấm riêng. "
                               f"[FREEZE theo quy tắc C2-141]({report_link(freeze)})"]
            freeze_k4 = base / "sc203-c3-v34-hc1-frozen0500-k4-r1"
            for filename, label in (("frozen_operating_k4.csv", "K4 điểm đã khóa"), ("frozen_guard_k4.csv", "K4 sáu chỉ số bảo vệ")):
                path = freeze_k4 / filename
                if path.is_file():
                    selection_lines[-1] += f" · [{label}]({report_link(path)})"
            if allarms:
                selection_lines.extend(frozen_panel_frontiers(
                    args.csv.with_name("focus_scores.csv"), base / "sc203-c3-v34-hc1-panel-scores-r1/focus_scores.csv",
                    selected, verified_mixture, out))
            selection_lines.extend(quality_lines)
            selection_lines.extend(frozen_bypass_quality(
                c2_dir / "jobs/c2-v34-r2-frozen-off-quality32-r1/collected/round2-quality", selected,
                verified_mixture, profile / "fad32.csv"))
            checked_file = base / "sc203-c3-v34-hc1-e3-reference-k4-r1/frozen_e3_reference_k4.csv"
            checked = {r["metric"]: r for r in optional_summary(checked_file)
                       if (r.get("k4_status"), r["scope"], r["arm"], r["reference"], r["checkpoint_sha256"]) ==
                       ("MATCH", "FOCUS_union", selected["selected_arm"], "E3_matched_PQ", selected["checkpoint_sha256"])}
            if all(metric in checked for metric in ("mel_ssim", "mmsnr")):
                mel, snr = checked["mel_ssim"], checked["mmsnr"]
                selection_lines.extend(("", f"Trước E3 tại cùng PQ trên {mel['n_sources']} nguồn/{mel['n_pairs']} cặp FOCUS, "
                    f"prompt-vocal đạt {float(mel['delta']):+.5f} Mel-SSIM "
                    f"[{float(mel['conditional_lo']):+.5f}, {float(mel['conditional_hi']):+.5f}] và "
                    f"{float(snr['delta']):+.5f} dB Multi-Mel-SNR "
                    f"[{float(snr['conditional_lo']):+.5f}, {float(snr['conditional_hi']):+.5f}]. "
                    f"CI95 dùng {mel['supported_draws']}/{mel['draws']} lượt có giao. "
                    f"Cả hai hiệu dương trong {mel['joint_fidelity_wins']}/{mel['draws']} lượt. "
                    f"[Phép so đã được C3 tính lại]({report_link(checked_file)})"))
            operating_path = freeze_k4 / "frozen_operating_k4.csv"
            pq_profile = base / "sc203-c3-v34-hc1-frozen0500-pq-profile-r1"
            selection_lines.extend(frozen_spectral_comparisons(pq_profile / "matched_lsd_visqol.csv", operating_path, selected))
            selection_lines.extend(frozen_vocal_reference(vocal_control_path, operating_path, selected))
            selection_lines.extend(paired_vocal_lines)
            xband_jobs = c2_dir / "jobs"
            e3_stems = frozen_e3_stems(
                xband_jobs / "c2-v34-r2-frozen-e3-stem17-r1/collected/round2-stem", selected, operating_path)
            stem_k4 = base / "sc203-c3-v34-hc1-e3-stems17-k4-r1/frozen_e3_stems_k4.csv"
            if e3_stems and stem_k4.is_file():
                e3_stems[-1] += f" · [Sáu hiệu do C3 tính lại độc lập]({report_link(stem_k4)})"
            selection_lines.extend(e3_stems)
            selection_lines.extend(e3_visqol_track_counts(
                xband_jobs / "c2-v34-r2-frozen-e3-quality-sources-r1/collected/round2-source-pairs", selected, operating_path))
            selection_lines.extend(xband_contributions(
                xband_jobs / "c2-v34-r2-xband-panels-r1/collected/round2-xband-panel/full_vs_e3.csv",
                prompt_vocal_weight=selected["selected_w"]))
            xband_release = xband_jobs / "c2-v34-r2-xband-quality-r1/collected/round2-xband"
            if not (xband_release / "full_vs_blend16.csv").is_file():
                xband_release = xband_jobs / "c2-v34-r2-xband-fit8-r1/collected/round2-xband"
            selection_lines.extend(xband_at_own_pq(xband_release, selected["selected_w"]))
            selection_lines.extend(scalar_power_bound(
                base / "sc203-c3-v34-hc1-frozen0500-scalar-power-r1/frozen_scalar_power.csv", selected))
            selection_lines.extend(frozen_pq_profile(pq_profile / "dft0_pq_power.csv", selected))
    if args.vocal_pair_dir and not selection_lines:
        selection_lines.extend(paired_vocal_lines)
    if args.matched_quality or current_hc1:
        selection_lines.extend(matched_quality)
    if args.ablation_dir or args.ablation_scalars or current_hc1:
        selection_lines.extend(ablation_lines)
        if ablation_lines:
            k4_path = base / "sc203-c3-v34-hc1-ablations-k4-r1/frozen_ablation_k4.csv"
            k4 = {(r["reference"], r["metric"]): r for r in optional_summary(k4_path)
                  if r["scope"] == "FOCUS_union" and r["arm"] == selected["selected_arm"]
                  and (r["n_sources"], r["n_pairs"]) == (str(selected["n_sources"]), str(selected["n_pairs"]))
                  and r["checkpoint_sha256"] == selected["checkpoint_sha256"] and r["k4_status"] == "MATCH"
                  and Path(r["published_ref"]).name == ablation_dir.name}
            suffix = selected["selected_arm"][selected["selected_arm"].rindex("_w"):]
            expected = {(family + ending, metric) for family in ABLATION_LABELS
                        for ending, metric in [(suffix, "pq"), ("_AT_MATCHED_PQ", "mel_ssim"), ("_AT_MATCHED_PQ", "mmsnr")]}
            if k4.keys() == expected:
                selection_lines.extend(("", "C3 đã tính lại từ điểm gốc bốn hiệu fidelity tại cùng PQ và hai hiệu PQ "
                                        "tại cùng w trên FOCUS. Cả sáu hiệu, CI95 và các số đếm đều khớp. "
                                        f"[Kiểm độc lập C1-149]({report_link(k4_path)})"))
                stem_gain = [k4["IAD_PLABELS_VNULL_SONIC_AT_MATCHED_PQ", m] for m in METRICS[1:]]
                label_gain = [k4["IAD_PNULL_VSTEM_SONIC_AT_MATCHED_PQ", m] for m in METRICS[1:]]
                if (all(r["conditional_lo"] and float(r["conditional_lo"]) > 0 for r in stem_gain)
                        and all(r["conditional_lo"] and r["conditional_hi"] and
                                float(r["conditional_lo"]) <= 0 <= float(r["conditional_hi"]) for r in label_gain)):
                    lead = (f"Ở cùng PQ trên {selected['n_sources']} bài FOCUS/{selected['n_pairs']} cặp, "
                            "thêm stem khi giữ nhãn làm tăng cả hai chỉ số fidelity của bản phối. Khi thêm nhãn "
                            "và giữ stem, cả hai CI95 đều chứa 0.")
        if ablation_focus:
            plot_frozen_ablations(ablation_focus, selected, out / "P1_ABLATIONS.png")
            selection_lines.extend(("", "![Hiệu fidelity khi bỏ nhãn hoặc bỏ stem trên FOCUS](P1_ABLATIONS.png)", "",
                                    "Ký hiệu là hiệu điểm và đường ngang là CI95. Với đối chứng cùng PQ, CI95 chỉ dùng "
                                    "các lượt có giao. Bảng phía trên ghi độ phủ của từng đối chứng."))
        if ablation_lines:
            selection_lines.extend(frozen_spectral_comparisons(ablation_dir / "matched_lsd_visqol.csv",
                base / "sc203-c3-v34-hc1-frozen0500-k4-r1/frozen_operating_k4.csv", selected, ablations=True))
        if current_hc1 and selected:
            jobs = c2_dir / "jobs"
            frozen_mixture = base / "sc203-c3-v34-hc1-frozen0500-k4-r1/frozen_operating_k4.csv"
            selection_lines.extend(ablation_pq_support(
                jobs / "c2-v34-r2-pq-support32-r1/collected/round2-pq-support", selected, frozen_mixture,
                quality_folder=jobs / "c2-v34-r2-ablations-quality32-r1/collected/round2-quality"))
            selection_lines.extend(frozen_label_gates(
                jobs / "c2-v34-r2-frozen-label-gates32-r1/collected/round2-gates", selected, frozen_mixture))
            selection_lines.extend(ablation_stem_summary(
                base / "sc203-c3-v34-hc1-ablation-stems17-k4-r1", selected, frozen_mixture, output=out))
            selection_lines.extend(vocal_pq_adjustments(
                jobs / "c2-v34-r2-vocal-pq-adjust17-r1/collected/vocal-pq-adjustment", selected, frozen_mixture))
            selection_lines.extend(vocal_mix_track_counts(
                jobs / "c2-v34-r2-vocal-mix-sources17-r1/collected/vocal-mix-sources", selected, frozen_mixture,
                verification=base / "sc203-c3-v34-vocal-mix-sources17-k4-r1/frozen_vocal_mix_source_counts_k4.csv"))
            releases = [jobs / name / "collected/round2-quality" for name in
                        ("c2-v34-r2-ablations-quality32-r1", "c2-v34-r2-spectral-pq-adjust32-r1",
                         "c2-v34-r2-ablation-kl-pq32-r1")]
            spectra = next((p for p in releases if (p / "panel_quality.csv").is_file()), releases[-1])
            selection_lines.extend(matched_ablation_spectra(spectra, selected, frozen_mixture,
                verification=base / "sc203-c3-v34-spectral-pq-adjust-focus-k4-r1/frozen_spectral_pq_adjust_k4.csv",
                visqol_verification=base / "sc203-c3-v34-visqol-pq-adjust-focus-k4-r1/frozen_visqol_pq_adjust_k4.csv"))
            selection_lines.extend(xband_ablation_kl(
                jobs / "c2-v34-r2-xband-kl-split-r1/collected/round2-quality", selected, frozen_mixture))
            selection_lines.extend(matched_ablation_types(
                base / "sc203-c3-v34-ablations-matched-types-r1/ablation_matched_types.csv", selected))
            selection_lines.extend(ablation_vocal_groups(
                base / "sc203-c3-v34-hc1-ablation-vocal-strata-r1/ablation_vocal_strata.csv", selected, frozen_mixture))
            selection_lines.extend(ablation_source_counts(jobs, selected, frozen_mixture, out))
            selection_lines.extend(ablation_xband_components(
                jobs / "c2-v34-r2-ablations-xband-panel-r1/collected/round2-xband-panel", selected))
            selection_lines.extend(xband_at_own_pq(
                jobs / "c2-v34-r2-ablations-xband-r1/collected/round2-xband", selected["selected_w"], ablations=True))
    e0_lines = []
    if grid_sizes == {"16"} and dft_release and candidate_arm != PRACTICAL[1]:
        e0_lines = design_power_summary(base / "sc203-c3-v34-joint-power16-r1/joint_power.csv", PRACTICAL[1])
    e0_lines.extend(candidate_power)
    if frozen_arm:
        point = frozen_panel_points(verified_mixture, selected).get("FOCUS_union")
        if point and point["status"] == "SUPPORTED":
            effects = [effect_interval(point, "blend_" + m, "blend_" + m + "_conditional_lo",
                                       "blend_" + m + "_conditional_hi") for m in METRICS[1:]]
            lead = (f"Trên FOCUS ({point['n_sources']} bài/{point['n_pairs']} cặp), tại cùng PQ với blend, "
                    f"H-C1 w={selected['selected_w']:g} đạt ΔMel-SSIM {effects[0]} và ΔMulti-Mel-SNR {effects[1]} dB "
                    f"(CI95 trên {point['supported_draws']}/{point['draws']} lượt giao). " + lead)
    lines = [
        lead,
        "",
        "# P1 · Đường biên fidelity–quality",
        "",
        "Các kết quả là thăm dò trên nhạc thuộc danh mục huấn luyện của SonicMaster. CSV của C3 cung cấp CI95 pointwise theo nguồn. Với các hiệu ở PQ khớp, C3 dựng lại đường so sánh trong từng lượt bootstrap. Các bảng ghi số nguồn, số lượt thiếu giao và phạm vi từng khoảng. G1 chưa mở. [Thiết kế và quyết định trước cổng](../v33/G1_RULE.md)",
        *(["", "## Ứng viên prompt-vocal ở điểm đã khóa", *selection_lines,
           "", "## Đường biên và các điểm vận hành"] if selection_lines else []),
        "",
        *(["| E3 w=0,25 trừ blend | Nguồn / cặp | ΔMel-SSIM [CI95] | ΔMulti-Mel-SNR, dB [CI95] | Lượt có giao / tổng |",
           "|---|---:|---|---|---:|", *headline_rows, "", headline_source, ""]
          if headline_rows else []),
        f"![PQ, fidelity và các hiệu E3 trừ blend trên các nguồn đủ lưới]({fig_name})",
        *(["", f"Trên DEV_FIT32, đường đứt nối các mức w đã đo của H-C1 và ngôi sao đánh dấu "
           f"w={selected['selected_w']:g} đã khóa. [Tọa độ, độ phủ và CI95 của C3]({report_link(round_two_scores)})"]
          if frozen_arm else []),
        "",
        *operating_lines,
        *(matched_blend_success(c2_dir / "v34_blend16_support_partition.csv") if grid_sizes == {"16"} else []),
        *e0_lines,
        *sensitivity,
        "",
    ]
    base_arms = [
        "C", *PRACTICAL, *PROMPT_VOCAL, *GATE_BLEND, "Cv_FLOAT", "M1", "POST", "DFT0_SONIC",
        *IAD_S, *SHUFFLE, "DFT0_ORACLE", *ORACLE,
    ]
    cohorts = [("DEV_FIT32", full, 32)]
    if e2_rows:
        cohorts.append(("Bốn nguồn E2 ban đầu", e2_rows, 4))
    for title, scores, count in cohorts:
        with_visqol = "visqol" in scores and any(
            format_cell(scores["visqol"], arm, count) != "—" for arm in base_arms
        )
        metrics = (*METRICS, "visqol") if with_visqol else METRICS
        header = "| Arm | n nguồn | PQ [CI95] | Mel-SSIM [CI95] | Multi-Mel-SNR, dB [CI95] |"
        lines.extend([
            f"## {title}", "",
            header + (" ViSQOL [CI95] |" if with_visqol else ""),
            "|---|" + "---:|" * (1 + len(metrics)),
        ])
        for arm in [*base_arms, *controls(scores)]:
            cells = [format_cell(scores[k], arm, count) for k in metrics]
            if any(cell != "—" for cell in cells):
                lines.append(f"| {LABELS.get(arm, arm)} | {count} | " + " | ".join(cells) + " |")
        lines.append("")
    lines += [
        "Điểm w=0 của E2 là D(E(C)). Cv(X) là D(E(X)). Dấu gạch biểu thị metric thiếu dữ liệu trên quần thể đang xét. "
        "Các điểm tọa độ tuyệt đối cần đủ PQ, Mel-SSIM và Multi-Mel-SNR cho cùng nguồn và cặp. "
        "C là mốc sạch tự tham chiếu trong bảng. "
        f"[Bảng điểm và độ phủ của C3]({report_link(args.csv)})"
        + (f" · [Các mức w của H-C1 trên 32 bài]({report_link(round_two_scores)})" if frozen_arm else ""),
        "",
        *post_lines,
        f"## Nội suy theo trung bình trên panel {n} nguồn ({len(blend)} mức blend)",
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
    focus_file = comparison_dir / "matched_pq.csv"
    if focus_file.is_file():
        with focus_file.open(newline="") as src:
            focus = list(csv.DictReader(src))
        lines.extend(
            (
                "",
                "## Độ nhạy khi cố định đoạn blend trên FOCUS/vocal",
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
    shuffle_folder = base / "sc203-c3-v34-shuffle-quality32-r2"
    if args.csv.parent.name == shuffle_folder.name:
        shuffle_folder = args.csv.parent
    shuffle_fad = shuffle_folder / "fad32.csv"
    if paired:
        lines.extend(blend_endpoint_support(support_file, support_rows))
        lines.extend(common_lines)
        focus_curves = c2_dir / "v34_focus_source_curves" if dft_release else None
        if common_lines and (not joint_file.is_file() or dft_release):
            lines.extend(joint_support_bounds(c2_dir / "v34_joint_pq_support_bounds.csv",
                                             focus_curves / "pq_support_bounds.csv" if focus_curves else None))
        grid = next(iter(grid_sizes)) if len(grid_sizes) == 1 else None
        if comparison_dir.name == "sc203-c3-v34-blend-checkpoint-summary-r1" or dft_release:
            lines.extend(vocal_mix_controls(c2_dir / "v34_vocal_mix_controls", grid))
        if dft_release:
            lines.extend(operating_point_controls(c2_dir, paired, paired_file, stems))
            lines.extend(conditioning_lines)
            if grid:
                lines.extend(three_control_results(c2_dir / f"v34_blend{grid}_support_partition.csv", grid))
            lines.extend(xband_contributions(c2_dir / "v34_xband_panel_contribution.csv"))
            lines.extend(visqol_operating_points(c2_dir / "v34_visqol_operating_points.csv"))
            lines.extend(matched_visqol(c2_dir / "v34_visqol_matched_controls.csv"))
            lines.extend(conditioning_quality(paired, paired_file, base / "sc203-c3-v34-iads-e3-fad32-r1/fad32.csv"))
            shuffle_scalar = shuffle_folder / "e3_paired.csv"
            if shuffle_fad.is_file() and shuffle_scalar.is_file():
                if shuffle_scalar.resolve() == paired_file.resolve():
                    shuffle_rows = paired
                else:
                    with shuffle_scalar.open(newline="") as stream:
                        shuffle_rows = list(csv.DictReader(stream))
                lines.extend(conditioning_quality(shuffle_rows, shuffle_scalar, shuffle_fad, donor_swap=True))
            for release in ("sc203-c3-v34-vocal-joint17-r1", "sc203-c3-v34-vocal-method32-resume-r2",
                            "sc203-c3-v34-vocal-practical32-r1"):
                vocal = base / release / "vocal_summary.csv"
                if vocal.is_file():
                    lines.extend(vocal_recovery(vocal))
                    break
            lines.extend(vocal_recovery(base / "sc203-c3-v34-vocal-oracle2-resume-r1/oracle_vocal_summary.csv",
                                        clean_latent=True))
        lines.extend(practical_comparisons(paired_file, paired))
        if match and int(match["n_sources"]) > 4:
            lines.extend(blend_design_results(c2_dir / "v34_blend_fidelity_intervals", focus_curves))
        lines.extend(focus_safeguards(comparison_dir, paired))
        lines.extend(xband_controls(comparison_dir, paired, xband))
    lines.extend(eq_lines)
    if dft_release:
        lines.extend(focus_eq_operating_point(c2_dir / "v34_focus_deepafx",
                                              base / "sc203-c3-v34-vocal-joint17-r1/vocal_focus_eq.csv"))
    fad = args.fad_summary
    if fad is None and allarms:
        fad = args.csv.with_name("fad32.csv")
    if fad is None:
        fad = base / "sc203-c3-v34-fad-k4-r1/fad_k4.csv"
        if not fad.is_file():
            fad = base / "sc203-c3-v34-e3-reference-fad32-r1/fad32.csv"
    if fad.is_file():
        lines.extend(fad_results(fad, out, shuffle_fad if dft_release else None))
    if args.donor_summary.is_file():
        lines.extend(donor_diagnostic(args.donor_summary))
    (out / "P1_PARETO.md").write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
