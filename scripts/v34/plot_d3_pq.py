"""Plot C3's paired D3 mixture-quality summaries on the 15-source DEV_FIT panel."""

import argparse
import csv
import math
from pathlib import Path
from statistics import fmean, median

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


ARMS = ("SEP_SM", "SEP_SM_V")
COLORS = ("#24648b", "#b05226")
MARKERS = ("o", "D")
MARGIN = -0.05


def read_pq(path):
    with path.open(newline="") as stream:
        return [r for r in csv.DictReader(stream) if r["metric"] == "pq"
                and r["reference"] == "S" and r["arm"] in ARMS]


def load_panel(folder):
    sources = {arm: {} for arm in ARMS}
    for row in read_pq(folder / "d3_mix_sources.csv"):
        arm, track = row["arm"], row["source_id"]
        delta = float(row["delta"])
        if track in sources[arm] or (row["n_pairs"], row["target_pairs"]) != ("7", "7") or not math.isfinite(delta):
            raise ValueError(f"Invalid seven-pair source mean for {arm} and {track}")
        sources[arm][track] = delta
    both, vocal = (sources[arm] for arm in ARMS)
    if len(both) != 15 or both.keys() != vocal.keys():
        raise ValueError("Both arms must cover the same 15 sources")

    intervals = {}
    for row in read_pq(folder / "d3_mix_paired.csv"):
        arm = row["arm"]
        coverage = tuple(row[k] for k in ("n_sources", "target_sources", "n_pairs", "target_pairs"))
        if arm in intervals or coverage != ("15", "15", "105", "105"):
            raise ValueError(f"Invalid panel summary for {arm}")
        mean, lo, hi = (float(row[k]) for k in ("delta", "lo", "hi"))
        if not all(math.isfinite(x) for x in (mean, lo, hi)) or lo > hi:
            raise ValueError(f"Invalid PQ estimate or interval for {arm}")
        if not math.isclose(mean, fmean(sources[arm].values()), rel_tol=0, abs_tol=1e-8):
            raise ValueError(f"Source and panel means disagree for {arm}")
        intervals[arm] = (mean, lo, hi)
    if intervals.keys() != sources.keys():
        raise ValueError("Both C3 panel intervals are required")
    return sources, intervals


def source_sensitivity(values):
    total = math.fsum(values)
    n = len(values)
    return [(total - value) / (n - 1) for value in values]


def plot(sources, intervals, output):
    both, vocal = (sources[arm] for arm in ARMS)
    tracks = sorted(both, key=lambda track: (vocal[track] - both[track], track), reverse=True)
    fig, (top, bottom) = plt.subplots(2, 1, figsize=(8.5, 7.2), sharex=True,
                                      height_ratios=(5, 1.45), layout="constrained")
    ys = range(len(tracks))
    for i, track in enumerate(tracks):
        top.plot([both[track], vocal[track]], [i, i], color="#9ba5aa", lw=1.3, zorder=1)
    for arm, color, marker in zip(ARMS, COLORS, MARKERS):
        top.scatter([sources[arm][track] for track in tracks], ys, c=color, marker=marker, s=33,
                    edgecolors="white", linewidths=.45, label=arm, zorder=3)
    top.set_yticks(ys, tracks)
    top.invert_yaxis()
    top.set_title("Hai cách phối D3 trên 15 nguồn có giọng, 7 biến thể mỗi nguồn", loc="left", fontsize=13)
    top.set_ylabel("Mã nguồn")

    for i, (arm, color, marker) in enumerate(zip(ARMS, COLORS, MARKERS)):
        mean, lo, hi = intervals[arm]
        bottom.hlines(i, lo, hi, color=color, lw=2)
        bottom.plot([lo, hi], [i, i], "|", color=color, markersize=8)
        bottom.scatter(mean, i, color=color, marker=marker, s=42, zorder=3)
    bottom.set_yticks((0, 1), ARMS)
    bottom.set_ylim(1.65, -.65)
    bottom.axvline(MARGIN, ls="--", color="#684a7b", lw=1.2, label="Ngưỡng trung bình −0,05")
    bottom.set_title("Trung bình 15 nguồn và CI95 của C3", loc="left", fontsize=11)
    bottom.set_xlabel("Hiệu Audiobox PQ của bản phối so với S")
    for ax in (top, bottom):
        ax.axvline(0, color="#666", ls=":", lw=1)
        ax.spines[["top", "right", "left"]].set_visible(False)
        ax.tick_params(axis="y", length=0)
        ax.grid(axis="x", alpha=.13)
    handles, labels = top.get_legend_handles_labels()
    margin_handles, margin_labels = bottom.get_legend_handles_labels()
    fig.legend(handles + margin_handles, labels + margin_labels, loc="outside lower center", ncol=3, frameon=False)
    fig.savefig(output, dpi=150, bbox_inches="tight", pad_inches=.1)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path, help="C3 folder with d3_mix_sources.csv and d3_mix_paired.csv")
    parser.add_argument("output", type=Path, help="Output figure, for example a PNG")
    args = parser.parse_args()
    sources, intervals = load_panel(args.folder)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    plot(sources, intervals, args.output)
    for arm in ARMS:
        values = list(sources[arm].values())
        loo = source_sensitivity(values)
        print(f"{arm}: {sum(x >= MARGIN for x in values)}/15 sources at or above {MARGIN}; "
              f"leave-one-source-out means [{min(loo):+.5f}, {max(loo):+.5f}], "
              f"{sum(x >= MARGIN for x in loo)}/15 at or above the margin")
    both, vocal = (sources[arm] for arm in ARMS)
    differences = [vocal[track] - both[track] for track in both]
    print(f"SEP_SM_V minus SEP_SM: mean {fmean(differences):+.5f}, median {median(differences):+.5f}, "
          f"{sum(x > 0 for x in differences)}/15 positive")


if __name__ == "__main__":
    main()
