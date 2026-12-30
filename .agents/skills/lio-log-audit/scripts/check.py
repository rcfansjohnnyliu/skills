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


def check(d):
    from bisect import bisect_right

    imu = increasing(vec(d["imu_s"]))
    require(len(imu) >= 2, "insufficient IMU samples")
    limit = num(d["max_gap_s"])
    require(limit > 0, "IMU gap limit must be positive")
    offset = num(d["lidar_to_imu_s"])
    findings, events = [], []
    scans = seq(d["scans"])
    increasing([num(s["start_s"]) for s in scans])
    for i, s in enumerate(scans):
        t = s["start_s"] + offset
        duration = num(s["duration_s"])
        require(duration > 0, "bad scan duration")
        rel = vec(s["point_dt_s"])
        reason = []
        if min(rel) < 0 or max(rel) > duration:
            reason.append("point_time_outside_scan")
        if len(set(rel)) == 1:
            reason.append("point_time_no_span")
        end = t + duration
        if t < imu[0] - 1e-12 or end > imu[-1] + 1e-12:
            reason.append("imu_coverage")
        gaps = []
        for j in range(max(0, bisect_right(imu, t + 1e-12) - 1), len(imu) - 1):
            a, b = imu[j], imu[j + 1]
            if a >= end - 1e-12:
                break
            if b - a > limit + 1e-12:
                gaps.append((a, b))
        if gaps:
            reason.append("imu_gap")
        events.append(
            dict(
                index=i,
                window_s=[t, end],
                gaps=gaps,
                start_shortfall_s=max(0.0, imu[0] - t),
                end_shortfall_s=max(0.0, end - imu[-1]),
            )
        )
        findings.extend(dict(index=i, reason=r) for r in reason)
    unknown = []
    if "rotation" in d:
        a, b, c = [vec(r, 3) for r in seq(d["rotation"], 3)]
        tol = num(d["rotation_atol"], 0)
        r = [a, b, c]
        err = max(
            abs(sum(u * v for u, v in zip(x, y)) - int(i == j))
            for i, x in enumerate(r)
            for j, y in enumerate(r)
        )
        det = sum(
            a[i] * (b[(i + 1) % 3] * c[(i + 2) % 3] - b[(i + 2) % 3] * c[(i + 1) % 3])
            for i in range(3)
        )
        if not math.isfinite(err + det) or err > tol or abs(det - 1) > tol or det <= 0:
            findings.append(dict(reason="not_rotation"))
    else:
        unknown.append("rotation")
    return dict(findings=findings, scans=events, unknown=unknown)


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
