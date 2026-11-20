"""Clean-room numerical primitives from prereg prose; execute only on Kaggle.
No SC203/C1 imports. First version precedes any C1 analysis implementation read.
"""
import hashlib
import math
import numpy as np

B = 10000
NI = {"PQ": ("lower", -0.05), "ViSQOL": ("lower", -0.02),
      "Mel-SSIM": ("lower", -0.005), "KL": ("upper", 0.05),
      "FAD": ("upper", 0.02)}
MC_SEEDS = tuple(range(20263200, 20263220))


def source_plan(n, seed, draws=B):
    if n < 2 or draws < 2:
        raise ValueError("Need at least two sources and draws")
    return np.random.default_rng(seed).integers(0, n, size=(draws, n))


def paired_values(candidate, baseline, ids):
    a = np.asarray(candidate, dtype=np.float64)
    b = np.asarray(baseline, dtype=np.float64)
    if a.shape != b.shape or a.ndim != 1 or len(a) != len(ids):
        raise ValueError("One scalar per paired source required")
    if len(set(map(str, ids))) != len(ids):
        raise ValueError("Duplicate source IDs")
    if not np.isfinite(a).all() or not np.isfinite(b).all():
        raise ValueError("Missing/nonfinite source; never available-case")
    return a, b, a-b


def mean_interval(delta, plan, alpha=0.05):
    delta = np.asarray(delta, dtype=np.float64)
    if delta.ndim != 1 or not np.isfinite(delta).all():
        raise ValueError("Invalid source vector")
    means = delta[plan].mean(axis=1)
    lo, hi = np.quantile(means, [alpha/2, 1-alpha/2], method="linear")
    return {"n": len(delta), "mean": float(delta.mean()),
            "lower": float(lo), "upper": float(hi), "draws": len(plan)}


def paired_summary(candidate, baseline, ids, seed, mc=False):
    a, b, d = paired_values(candidate, baseline, ids)
    plan = source_plan(len(ids), seed)
    result = mean_interval(d, plan)
    result.update(seed=seed, candidate_mean=float(a.mean()),
                  baseline_mean=float(b.mean()),
                  source_order_sha256=hashlib.sha256(
                      ("\n".join(map(str, ids))+"\n").encode()).hexdigest(),
                  plan_sha256=hashlib.sha256(plan.astype("<i8").tobytes()).hexdigest())
    if mc:
        intervals = [mean_interval(d, source_plan(len(ids), s)) for s in MC_SEEDS]
        sd = np.std([[r["lower"], r["upper"]] for r in intervals], axis=0, ddof=1)
        result["mc"] = {"seeds": list(MC_SEEDS), "runs": len(MC_SEEDS),
                        "endpoint_sd": sd.tolist(),
                        "independent_difference_se": (math.sqrt(2)*sd).tolist(),
                        "three_se_tolerance": (3*math.sqrt(2)*sd).tolist()}
    return result


def target_or_and_five_ni(target, whole, runtime_complete):
    required_target = ("PQ", "ViSQOL")
    if any(k not in target for k in required_target) or any(k not in whole for k in NI):
        return {"status": "INCOMPLETE", "reason": "Missing required endpoint"}
    if not runtime_complete:
        return {"status": "INCOMPLETE", "reason": "Missing runtime"}
    superiority = any(target[k]["lower"] > 0 for k in required_target)
    gates = {k: (whole[k][side] >= margin if side == "lower"
                 else whole[k][side] <= margin) for k, (side, margin) in NI.items()}
    return {"status": "WIN" if superiority and all(gates.values()) else "NULL",
            "tail_superiority": superiority, "whole_ni": gates}


def bootstrap_t_p(delta, plan):
    d = np.asarray(delta, dtype=np.float64)
    if d.ndim != 1 or len(d) < 2 or not np.isfinite(d).all():
        return {"status": "INCOMPLETE", "p": 1.0}
    sd = float(d.std(ddof=1))
    if sd == 0 or not math.isfinite(sd):
        return {"status": "DEGENERATE_NO_TEST", "p": 1.0}
    z = d[plan]
    s = z.std(axis=1, ddof=1)
    if np.any(s == 0) or not np.isfinite(s).all():
        return {"status": "DEGENERATE_NO_TEST", "p": 1.0}
    observed = float(d.mean()/(sd/math.sqrt(len(d))))
    pivots = (z.mean(axis=1)-d.mean())/(s/math.sqrt(len(d)))
    if not np.isfinite(pivots).all():
        return {"status": "DEGENERATE_NO_TEST", "p": 1.0}
    exceed = int(np.count_nonzero(pivots >= observed))
    return {"status": "COMPLETE", "T": observed, "exceedances": exceed,
            "draws": len(plan), "p": (1+exceed)/(1+len(plan))}


def holm_six(rows):
    """rows in fixed K1+, K2, K3, K5, K7a, K7b order."""
    if [r["claim"] for r in rows] != ["K1+", "K2", "K3", "K5", "K7a", "K7b"]:
        raise ValueError("Wrong prespecified six-claim family/order")
    raw = [min(1.0, 2*min(r["p_PQ"], r["p_ViSQOL"])) for r in rows]
    order = sorted(range(6), key=lambda i: (raw[i], i))
    adjusted = [None]*6
    last = 0.0
    for rank, i in enumerate(order):
        last = max(last, min(1.0, (6-rank)*raw[i]))
        adjusted[i] = last
    return [dict(r, p_claim=raw[i], p_Holm=adjusted[i],
                 target_holm=("TARGET_SUPERIORITY_SURVIVES_HOLM"
                              if adjusted[i] <= 0.05 else "NOT_REJECTED"))
            for i, r in enumerate(rows)]


def h4_contrasts(z1, z0, r1, r0):
    z1, z0, r1, r0 = [np.asarray(x, dtype=np.float64) for x in (z1,z0,r1,r0)]
    if len({x.shape for x in (z1,z0,r1,r0)}) != 1:
        raise ValueError("Factorial source pairing mismatch")
    return {"P": ((r1-z1)+(r0-z0))/2,
            "C": ((z0-z1)+(r0-r1))/2,
            "I": (r0-z0)-(r1-z1)}


def influence(delta, ids):
    """Post-hoc diagnostics only; never a replacement prereg verdict."""
    d = np.asarray(delta, dtype=np.float64)
    n = len(d)
    if n < 3 or not np.isfinite(d).all():
        raise ValueError("Invalid influence vector")
    mean = float(d.mean())
    return {"post_hoc": True, "n": n, "mean": mean,
            "source_sd": float(d.std(ddof=1)),
            "paired_dz": float(mean/d.std(ddof=1)) if d.std(ddof=1) else None,
            "leave_one_out": [{"source_id": str(s), "mean": float((d.sum()-x)/(n-1)),
                               "change": float((mean-x)/(n-1))}
                              for s,x in zip(ids,d)]}


def matches_point(a, b):
    return abs(a-b) <= 1e-9*max(abs(a),abs(b))
