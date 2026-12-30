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


def increasing(x):
    require(all(a < b for a, b in zip(x, x[1:])), "expected strictly increasing values")
    return x


def exceeds(value, limit):
    return value > limit and not math.isclose(value, limit, rel_tol=1e-12)


def joint_envelope(d):
    p = d["limits"]
    require(p.get("use_torque_speed_curve", True) is True, "inactive envelope")
    x1, x2, y1, y2 = [num(p[k], 0) for k in ("X1", "X2", "Y1", "Y2")]
    require(x2 > x1 and min(y1, y2) > 0, "bad envelope")
    labels = seq(d["joints"])
    require(
        all(isinstance(x, str) and x.strip() for x in labels) and len(set(labels)) == len(labels),
        "joint labels",
    )
    tol = num(d["atol_nm"], 0)
    vel = seq(d["velocity_rad_s"])
    demand = seq(d["demand_nm"], len(vel))
    applied = seq(d["applied_nm"], len(vel)) if "applied_nm" in d else None
    stats = {
        k: dict(
            clipped=0,
            braking=0,
            at_or_above_cutoff=0,
            peak_request_nm=0.0,
            peak_reduction_nm=0.0,
            first_clip=None,
        )
        for k in labels
    }
    mismatches = 0
    worst = None
    for i, row in enumerate(vel):
        speeds = vec(row, len(labels))
        wants = vec(demand[i], len(labels))
        got = vec(applied[i], len(labels)) if applied is not None else None
        for j, key in enumerate(labels):
            w, t = speeds[j], wants[j]
            limit = (y1 if w * t > 0 else y2) * min(1.0, max(0.0, (x2 - abs(w)) / (x2 - x1)))
            expected = min(limit, max(-limit, t))
            loss = abs(expected - t)
            r = stats[key]
            r["braking"] += int(w * t < 0)
            r["at_or_above_cutoff"] += int(abs(w) >= x2)
            r["peak_request_nm"] = max(r["peak_request_nm"], abs(t))
            r["peak_reduction_nm"] = max(r["peak_reduction_nm"], loss)
            if loss > tol:
                r["clipped"] += 1
                if r["first_clip"] is None:
                    r["first_clip"] = i
            if got is not None:
                err = abs(got[j] - expected)
                mismatches += int(err > tol)
                if not worst or err > worst["abs_error_nm"]:
                    worst = dict(
                        frame=i,
                        joint=key,
                        expected_nm=expected,
                        applied_nm=got[j],
                        abs_error_nm=err,
                    )
    issues = [
        dict(joint=k, reason="request_clipped", count=v["clipped"])
        for k, v in stats.items()
        if v["clipped"]
    ]
    if mismatches:
        issues.append(dict(reason="applied_mismatch", count=mismatches))
    return dict(
        findings=issues,
        per_joint=stats,
        samples=len(vel) * len(labels),
        clipped=sum(v["clipped"] for v in stats.values()),
        applied_mismatches=mismatches if applied is not None else None,
        worst_residual=worst,
        thermal_validation="not_evaluated",
    )


def check(d):
    if d.get("mode") == "joint_envelope":
        return joint_envelope(d)
    require("mode" not in d, "unknown mode")
    ratio, eta = num(d["ratio"]), num(d["efficiency"])
    require(ratio > 0 and 0 < eta <= 1, "bad ratio or efficiency")
    curve = [vec(p, 3) for p in seq(d["motor_curve"])]
    require(len(curve) >= 2, "provide at least two speed points")
    increasing([p[0] for p in curve])
    require(all(r >= 0 and 0 <= c <= p for r, c, p in curve), "bad torque envelope")
    limit = num(d["max_peak_s"], 0)
    results, findings, on_peak = [], [], 0
    total, squared, unknown = 0, 0, False
    for i, row in enumerate(seq(d["duty"])):
        secs, rpm, tau = vec(row, 3)
        require(secs > 0, "duration must be positive")
        if rpm * tau < 0:
            findings.append({"index": i, "reason": "regeneration_not_modelled"})
            unknown = True
            on_peak = 0
            continue
        speed, demand = abs(rpm) * ratio, abs(tau) / (ratio * eta)
        total += secs
        squared += demand**2 * secs
        bracket = next(((l, r) for l, r in zip(curve, curve[1:]) if l[0] <= speed <= r[0]), None)
        metrics = dict(index=i, motor_rpm=speed, motor_nm=demand)
        results.append(metrics)
        if not bracket:
            findings.append(dict(index=i, reason="speed_outside_curve"))
            on_peak = 0
            continue
        l, r = bracket
        f = (speed - l[0]) / (r[0] - l[0])
        cont, peak = (l[j] + f * (r[j] - l[j]) for j in (1, 2))
        metrics.update(continuous_margin_nm=cont - demand, peak_margin_nm=peak - demand)
        on_peak = on_peak + secs if exceeds(demand, cont) else 0
        if exceeds(demand, peak):
            findings.append(dict(index=i, reason="peak_exceeded"))
        elif exceeds(demand, cont):
            findings.append(
                dict(
                    index=i,
                    reason="peak_duration_exceeded" if exceeds(on_peak, limit) else "peak_only",
                    consecutive_s=on_peak,
                )
            )
    return dict(
        findings=findings,
        points=results,
        rms_motor_nm=None if unknown else math.sqrt(squared / total),
        thermal_validation="not_evaluated",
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
