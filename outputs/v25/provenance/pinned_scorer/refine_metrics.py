"""Pinned-paper mel-SSIM; per-attribute errors kept in separate units."""

import numpy as np
import librosa
from skimage.metrics import structural_similarity

SR = 44100
BANDS = [20, 60, 250, 500, 2000, 4000, 6000, 10000, 16000, 20000]
BAND_MAP = {
    "clarity": (4000, SR // 2),
    "bright": (6000, SR // 2),
    "dark": (6000, SR // 2),
    "airy": (10000, SR // 2),
    "warm": (20, 400),
    "boom": (20, 150),
    "mud": (200, 500),
    "vocal": (350, 3500),
}

METRIC_CONFIG = {
    "version": 2,
    "rank_biserial": "signed_rank_ties_average_zeros_removed",
    "sr": 44100,
    "mel_bins": 128,
    "n_fft": 2048,
    "hop": 512,
    "ssim": "mono_power_db_ref_max_independent_minmax_eps1e-8",
    "retained_minimum": 0.95,
    "benefit_epsilon": 1e-8,
    "bootstrap_seed": 3203,
    "resamples": 10000,
    "confidence": 0.95,
    "wilcoxon": "two-sided",
    "holm_family": 3,
}


def mel_ssim(a, b):
    def mel(x):
        x = np.asarray(x, dtype=np.float32).mean(0)
        s = librosa.feature.melspectrogram(
            y=x, sr=SR, n_fft=2048, hop_length=512, n_mels=128
        )
        s = librosa.power_to_db(s, ref=np.max)
        return (s - s.min()) / (s.max() - s.min() + 1e-8)

    ma, mb = mel(a), mel(b)
    if ma.shape != mb.shape:
        raise ValueError("Metric expects aligned equal-length waveforms")
    return float(structural_similarity(ma, mb, data_range=1.0))


def attribute_value(a, specific):
    y = np.asarray(a).mean(0)
    if specific == "comp":
        frames = librosa.util.frame(y, frame_length=2048, hop_length=1024)
        return np.array([np.sqrt(np.mean(frames**2, axis=0)).std()])
    if specific == "punch":
        return np.array([librosa.onset.onset_strength(y=y, sr=SR).mean()])
    s = np.abs(librosa.stft(y, n_fft=2048, hop_length=512)) ** 2
    f = librosa.fft_frequencies(sr=SR, n_fft=2048)
    if specific in BAND_MAP:
        lo, hi = BAND_MAP[specific]
        return np.array([s[(f >= lo) & (f < hi)].sum() / (s.sum() + 1e-10)])
    if specific in {"xband", "mic"}:
        e = np.array(
            [s[(f >= lo) & (f < hi)].sum() for lo, hi in zip(BANDS[:-1], BANDS[1:])]
        )
        return e / (e.sum() + 1e-10)
    raise ValueError(f"Unsupported attribute {specific}; cannot silently omit")


def attribute_error(a, target, specific):
    x, y = attribute_value(a, specific), attribute_value(target, specific)
    if specific in {"xband", "mic"}:
        denom = np.linalg.norm(x) * np.linalg.norm(y)
        return (
            float(1 - np.dot(x, y) / denom)
            if denom > 1e-12
            else float(np.linalg.norm(x - y))
        )
    return float(np.abs(x - y).mean())


def scores(a, target, row):
    if a.shape != target.shape or not np.isfinite(a).all():
        raise ValueError("Invalid metric input")
    return {
        "mel_ssim": mel_ssim(a, target),
        "wave_mae": float(np.abs(a - target).mean()),
        "attributes": {s: attribute_error(a, target, s) for s in row["specifics"]},
    }


def retained_constraint(records, method, epsilon=1e-8):
    """Require each attribute's aggregate benefit, never average unlike units."""
    groups = {}
    for r in records:
        for attr in r["methods"]["input"]["attributes"]:
            values = groups.setdefault(
                attr, {"input": [], "baseline": [], "candidate": []}
            )
            for name, key in [
                ("input", "input"),
                ("baseline", "baseline"),
                ("candidate", method),
            ]:
                values[name].append(r["methods"][key]["attributes"][attr])
    details = {}
    feasible = True
    for attr, v in groups.items():
        a, b, c = (float(np.mean(v[k])) for k in ["input", "baseline", "candidate"])
        benefit = a - b
        ratio = (a - c) / benefit if benefit > epsilon else None
        details[attr] = {
            "input_error": a,
            "baseline_error": b,
            "candidate_error": c,
            "benefit": benefit,
            "retained": ratio,
            "n": len(v["input"]),
        }
        if ratio is None or ratio < 0.95:
            feasible = False
    return feasible, details


def paired_summary(
    records,
    method,
    control,
    seed=3203,
    resamples=10000,
    metric="mel_ssim",
    higher_is_better=True,
):
    by_source = {}
    for r in records:
        d = r["methods"][method][metric] - r["methods"][control][metric]
        if not higher_is_better:
            d = -d
        by_source.setdefault(r["source_id"], []).append(d)
    x = np.array([np.mean(v) for v in by_source.values()])
    if not len(x):
        raise ValueError("No paired sources")
    rng = np.random.default_rng(seed)
    means = rng.choice(x, size=(resamples, len(x)), replace=True).mean(1)
    from scipy.stats import wilcoxon, rankdata

    nonzero = x[x != 0]
    ranks = rankdata(np.abs(nonzero))
    effect = (
        float(np.sum(ranks * np.sign(nonzero)) / ranks.sum()) if len(nonzero) else None
    )

    p = 1.0 if np.all(x == 0) else float(wilcoxon(x).pvalue)
    return {
        "n_sources": len(x),
        "n_nonzero": len(nonzero),
        "rank_biserial": effect,
        "metric": metric,
        "higher_is_better": higher_is_better,
        "mean_delta": float(x.mean()),
        "median_delta": float(np.median(x)),
        "ci95": np.quantile(means, [0.025, 0.975]).tolist(),
        "p_unadjusted": p,
        "resamples": resamples,
    }
