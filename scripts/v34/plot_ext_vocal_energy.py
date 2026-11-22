"""Plot the scalar original-vocal powers delivered by C3 for C1-161."""

import argparse
import csv
import json
import math
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator


def read_energy(folder):
    summary = json.loads((folder / "result.json").read_text())
    if summary["split"] != "EXT" or summary["threshold"] != 1e-10:
        raise ValueError("Expected the registered EXT original-vocal energy threshold")
    with (folder / "energy.csv").open(newline="") as stream:
        rows = list(csv.DictReader(stream))
    if len(rows) != summary["n_requested"] or len({row["source_id"] for row in rows}) != len(rows):
        raise ValueError("Expected one energy row for each requested track")

    measured, active_artists = [], set()
    active = 0
    for row in rows:
        if not row["mean_v_squared"]:
            if row["active"]:
                raise ValueError(f"Missing power with an activity flag on {row['source_id']}")
            continue
        power = float(row["mean_v_squared"])
        if not math.isfinite(power) or power < 0:
            raise ValueError(f"Invalid original-vocal power on {row['source_id']}")
        eligible = power >= summary["threshold"]
        if row["active"] != str(eligible):
            raise ValueError(f"Activity flag differs from registered cutoff on {row['source_id']}")
        measured.append(power)
        if eligible:
            active += 1
            active_artists.add(row["credited_artist"])
    counts = (len(measured), active, len(measured) - active, len(active_artists))
    if counts != tuple(summary[field] for field in ("n_measured", "n_active", "n_silent", "n_active_artists")):
        raise ValueError("Coverage totals differ between the rows and the C3 summary")
    return summary, measured


def plot_energy(folder, output):
    summary, measured = read_energy(folder)
    levels = sorted(10 * math.log10(power) for power in measured if power > 0)
    cutoff = 10 * math.log10(summary["threshold"])
    fig, ax = plt.subplots(figsize=(7.3, 4.0))
    fig.subplots_adjust(left=.12, right=.97, bottom=.29, top=.86)
    fig.suptitle("Mức tín hiệu của stem giọng gốc trên EXT", x=.12, ha="left", fontsize=14)
    ax.axhline(cutoff, linestyle="--", color="#9e5426", linewidth=1.3)
    ax.text(.985, cutoff, f"Ngưỡng đã đăng ký  {cutoff:g} dBFS", transform=ax.get_yaxis_transform(),
            ha="right", va="bottom", fontsize=9, color="#85431e",
            bbox={"facecolor": "white", "edgecolor": "none", "pad": 1})
    ax.scatter(range(1, len(levels) + 1), levels, color="#266783", s=28, zorder=3)
    ax.set_xlim(.5, max(1, len(levels)) + .5)
    if levels:
        ax.xaxis.set_major_locator(MaxNLocator(integer=True, nbins=8))
    else:
        ax.set_xticks([])
    ax.set_xlabel("Các đoạn có công suất dương, xếp từ thấp đến cao")
    ax.set_ylabel("Mức RMS (dBFS)")
    ax.grid(axis="y", color="#e5e9ec", linewidth=.7)
    ax.spines[["top", "right"]].set_visible(False)
    missing = summary["n_requested"] - summary["n_measured"]
    fig.text(.12, .085, f"{summary['n_active']}/{summary['n_requested']} đoạn đạt ngưỡng, "
             f"thuộc {summary['n_active_artists']} tên nghệ sĩ.", fontsize=9)
    fig.text(.12, .035, f"{measured.count(0)} đoạn có công suất bằng 0 (−∞ dBFS), "
             f"{missing} đoạn thiếu phép đo.", fontsize=9)
    output.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output, dpi=150, facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path, help="C3 release containing result.json and energy.csv")
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    plot_energy(args.folder, args.output)
