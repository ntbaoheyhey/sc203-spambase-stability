"""Independent Gaussian embedding distance from prereg and covariance algebra.

No C1 implementation imported or read. Double-precision centered data factors,
sample covariance (n-1), and singular values of the cross data matrix.
"""
import base64
import gzip
import hashlib
import json
import math
import platform
import time
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits


def gaussian_distance(x, y):
    x = np.asarray(x, dtype=np.float64); y = np.asarray(y, dtype=np.float64)
    assert x.ndim == y.ndim == 2 and x.shape[1] == y.shape[1]
    assert min(len(x), len(y)) >= 2 and np.isfinite(x).all() and np.isfinite(y).all()
    mx = x.mean(axis=0); my = y.mean(axis=0)
    a = (x-mx)/math.sqrt(len(x)-1)
    b = (y-my)/math.sqrt(len(y)-1)
    cross_trace = np.linalg.svd(a@b.T, compute_uv=False).sum()
    return float(np.dot(mx-my, mx-my)+np.sum(a*a)+np.sum(b*b)-2*cross_trace)


def fad_run(data, contrasts, seed, draws=10000):
    n = len(data["C"])
    plan = np.random.default_rng(seed).integers(0, n, size=(draws, n))
    arms = [a for a in data if a != "C"]
    values = {a: np.empty(draws, dtype=np.float64) for a in arms}
    for i, indices in enumerate(plan):
        ref = data["C"][indices]
        for arm in arms:
            values[arm][i] = gaussian_distance(ref, data[arm][indices])
    intervals = {}
    for name, (a, b) in contrasts.items():
        intervals[name] = np.quantile(values[a]-values[b], [0.025, 0.975], method="linear").tolist()
    return intervals, hashlib.sha256(plan.astype("<i8").tobytes()).hexdigest()


def run_fad(payload):
    assert Path.cwd().parts[:3] == ("/", "kaggle", "working"), "Kaggle only"
    assert np.__version__ == "2.1.3"
    data = {}
    for arm, item in payload["arrays"].items():
        raw = gzip.decompress(base64.b85decode(item["gzip_b85"]))
        assert hashlib.sha256(raw).hexdigest() == item["sha256"]
        assert item["dtype"] == "<f8" and item["shape"] == [64, 512]
        data[arm] = np.frombuffer(raw, dtype="<f8").reshape(item["shape"]).copy()
    assert all(len(x) == 64 for x in data.values())
    assert len(payload["source_ids"]) == len(set(payload["source_ids"])) == 64
    start = time.monotonic()
    with threadpool_limits(limits=2):
        points = {arm: gaussian_distance(data["C"], x) for arm, x in data.items() if arm != "C"}
        intervals, digest = fad_run(data, payload["contrasts"], payload["seed"])
        repetitions = []
        for seed in range(20263200, 20263220):
            ci, _ = fad_run(data, payload["contrasts"], seed)
            repetitions.append(ci)
            print(json.dumps({"mc_run_complete": seed, "study": payload["study"],
                              "mode": payload["mode"]}), flush=True)
    checks = []
    for name, (a, b) in payload["contrasts"].items():
        expected = payload["expected"][name]
        delta = points[a]-points[b]
        point_match = abs(delta-expected["mean"]) <= 1e-9*max(abs(delta), abs(expected["mean"]))
        sd = np.std([r[name] for r in repetitions], axis=0, ddof=1)
        tolerance = 3*math.sqrt(2)*sd
        difference = np.abs(np.asarray(intervals[name])-expected["ci95"])
        ci_status = ("MATCH_INDEPENDENT" if intervals[name] == expected["ci95"] else
                     "MATCH_WITHIN_MC" if np.all(difference <= tolerance) else "MISMATCH")
        checks.append(dict(contrast=name, mean=delta, expected_mean=expected["mean"],
                           point_status="MATCH_INDEPENDENT" if point_match else "MISMATCH",
                           point_abs_difference=abs(delta-expected["mean"]),
                           ci95=intervals[name], expected_ci95=expected["ci95"],
                           ci_status=ci_status, endpoint_mc_sd=sd.tolist(),
                           three_mc_se_tolerance=tolerance.tolist(),
                           ci_abs_difference=difference.tolist(),
                           ni_upper_pass=intervals[name][1] <= 0.02))
    result = dict(status="COMPLETE_C3_INDEPENDENT_FAD", study=payload["study"], mode=payload["mode"],
                  method="sample covariance, double precision, nuclear norm of centered cross factors",
                  n=64, dimensions=512, source_ids=payload["source_ids"], points=points,
                  bootstrap_draws=10000, seed=payload["seed"], indices_i64_sha256=digest,
                  mc_seeds=list(range(20263200, 20263220)), comparisons=checks,
                  source_payload_sha256=payload["source_payload_sha256"],
                  python=platform.python_version(), numpy=np.__version__,
                  wall_s=time.monotonic()-start, c1_verdict_changed=False,
                  finite_sample_bias_removed=False,
                  warning="Any outside-tolerance result needs a third minimal Kaggle calculation before FINDING")
    out = Path("c3-fad"); out.mkdir(exist_ok=True)
    (out/"result.json").write_text(json.dumps(result, indent=2, allow_nan=False)+"\n")
    print(json.dumps({"status":result["status"], "study":result["study"], "mode":result["mode"]}), flush=True)
