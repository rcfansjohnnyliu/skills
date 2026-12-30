"""Offline checker for normalized evidence. No device or network access."""

import json

import math

import sys

from pathlib import Path


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def num(x, lower=None):
    require(type(x) in (int, float) and math.isfinite(x), f"expected finite number, got {x!r}")
    require(lower is None or x >= lower, f"{x} below minimum {lower}")
    return float(x)


def seq(x, size=None):
    require(
        isinstance(x, list) and x and (size is None or len(x) == size), "empty list or wrong length"
    )
    return x


def vec(x, size=None):
    return [num(v) for v in seq(x, size)]


def telemetry(d):
    import statistics

    require(
        not {"fit", "holdout", "command_nm"}.intersection(d),
        "telemetry is for records without commands",
    )
    time = vec(d["time_s"])
    dt = [b - a for a, b in zip(time, time[1:])]
    require(dt and min(dt) > 0, "timestamps must increase")
    velocity = seq(d["velocity_rad_s"], len(time))
    torque = seq(d["torque_est_nm"], len(time))
    size = len(seq(velocity[0]))
    speeds = [vec(row, size) for row in velocity]
    estimates = [vec(row, size) for row in torque]
    channels = [
        dict(
            index=i,
            velocity_range_rad_s=[min(w), max(w)],
            bidirectional=min(w) < 0 < max(w),
            peak_abs_est_nm=max(map(abs, t)),
        )
        for i, (w, t) in enumerate(zip(zip(*speeds), zip(*estimates)))
    ]
    return dict(
        findings=["command_missing", "estimated_torque_only"],
        identifiable=False,
        samples=len(time),
        duration_s=time[-1] - time[0],
        median_dt_s=statistics.median(dt),
        max_dt_s=max(dt),
        channels=channels,
    )


def check(d):
    if d.get("mode") == "telemetry":
        return telemetry(d)
    require("mode" not in d, "unknown mode")
    import numpy as np

    period = num(d["dt_s"])
    k = d["max_lag_samples"]
    require(type(k) is int and k >= 0 and period > 0, "invalid lag or sampling interval")

    def table(key):
        arr = np.asarray([vec(r, 3) for r in seq(d[key])])
        require(len(arr) > k + 4, "need more samples")
        return arr

    train, test = table("fit"), table("holdout")
    require(not np.array_equal(train, test), "holdout duplicates training data")
    if not (min(train[k:, 1]) < 0 < max(train[k:, 1])):
        return {"findings": ["insufficient_velocity_excitation"]}

    def design(arr, lag):
        u, w, y = arr.T
        return np.column_stack(
            (u[k - lag : len(u) - lag], -w[k:], -np.sign(w[k:]), np.ones(len(w) - k))
        ), y[k:]

    def err(x, y, beta):
        return float(np.sqrt(np.mean((y - x @ beta) ** 2)))

    fits = []
    for lag in range(k + 1):
        x, y = design(train, lag)
        try:
            beta, _, rank, s = np.linalg.lstsq(x, y, rcond=None)
        except np.linalg.LinAlgError:
            return {"findings": ["numerical_failure"]}
        if rank < 4:
            return {"findings": ["unidentifiable_design"], "lag_samples": lag}
        fits.append((err(x, y, beta), lag, beta, float(s[0] / s[-1])))
    fits.sort(key=lambda f: f[0])
    error, lag, beta, cond = fits[0]
    if k and math.isclose(fits[1][0], error, abs_tol=1e-12, rel_tol=1e-8):
        return {"findings": ["lag_ambiguous"], "training_rmse_nm": [f[0] for f in fits]}
    xt, yt = design(test, lag)
    findings = []
    if lag == k and k:
        findings.append("lag_at_search_limit")
    if beta[0] <= 0 or min(beta[1:3]) < -1e-10:
        findings.append("check_signs_or_model")
    if "condition_limit" in d and cond > num(d["condition_limit"], 1):
        findings.append("ill_conditioned")
    if not (min(test[k:, 1]) < 0 < max(test[k:, 1])):
        findings.append("holdout_lacks_reversal")
    return dict(
        findings=findings,
        lag_samples=lag,
        delay_s=lag * period,
        coefficients=dict(zip(["gain", "viscous", "coulomb", "bias"], beta.tolist())),
        condition_number=cond,
        training_rmse_nm=error,
        holdout_rmse_nm=err(xt, yt, beta),
        candidate_rmse_nm={f[1]: f[0] for f in fits},
    )


def unique(pairs):
    obj = {}
    for k, v in pairs:
        require(k not in obj, f"duplicate key {k}")
        obj[k] = v
    return obj


if __name__ == "__main__":
    try:
        require(len(sys.argv) == 2, "usage: python check.py input.json")
        evidence = json.loads(
            Path(sys.argv[1]).read_text(encoding="utf-8-sig"), object_pairs_hook=unique
        )
        require(isinstance(evidence, dict), "expected JSON object")
        result = check(evidence)
        print(json.dumps(result, ensure_ascii=True, indent=2, allow_nan=False))
    except (
        ValueError,
        KeyError,
        IndexError,
        TypeError,
        ArithmeticError,
        OSError,
        ImportError,
        RecursionError,
    ) as err:
        print(json.dumps({"input_error": str(err)}, ensure_ascii=True), file=sys.stderr)
        sys.exit(2)
