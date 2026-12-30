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


def label(x):
    require(isinstance(x, str) and x.strip(), "expected nonempty name")
    return x


def increasing(x):
    require(all(a < b for a, b in zip(x, x[1:])), "expected strictly increasing values")
    return x


def scorecard(d):
    protocol = label(d["protocol"])
    direction = d["direction"]
    require(direction in ("higher", "lower"), "set higher or lower for every score")
    runs = seq(d["runs"])
    require(len(runs) >= 2, "need at least two evaluations")
    increasing([num(r["step"], 0) for r in runs])
    keys = None
    for r in runs:
        require(r.get("protocol", protocol) == protocol, "protocol mismatch")
        num(r["score"])
        metrics = r["metrics"]
        require(isinstance(metrics, dict) and metrics, "empty score breakdown")
        current = sorted(label(k) for k in metrics)
        require(keys is None or current == keys, "metric sets differ")
        keys = current
        for x in metrics.values():
            num(x)
    sign = 1 if direction == "higher" else -1
    data, issues = [], []
    for a, b in zip(runs, runs[1:]):
        delta = b["score"] - a["score"]
        parts = {k: b["metrics"][k] - a["metrics"][k] for k in keys}
        worse = [k for k in keys if parts[k] * sign < 0]
        data.append(
            dict(
                start=a["step"], end=b["step"], score_delta=delta, metric_deltas=parts, worse=worse
            )
        )
        if worse or sign * delta < 0:
            issues.append(dict(step=b["step"], overall_worse=sign * delta < 0, regressed=worse))
    return dict(
        findings=issues,
        protocol=protocol,
        direction=direction,
        comparisons=data,
        training_dynamics="unknown",
    )


def check(d):
    if d.get("mode") == "scorecard":
        return scorecard(d)
    require("mode" not in d, "unknown mode")
    runs, findings, bad, measured = {}, [], [], []
    keys = ("reward", "tracking_error")
    for case in ("baseline", "candidate"):
        run = d[case]
        series = seq(run["rows"])
        runs[case] = label(run["evaluation"])
        steps = increasing([num(r["step"], 0) for r in series])
        by_step = {}
        for step, r in zip(steps, series):
            for key in keys:
                require(key in r, f"missing {key}")
            vals = {}
            for key, value in r.items():
                if key == "step":
                    continue
                if value in ("NaN", "Inf", "-Inf") or (
                    type(value) is float and not math.isfinite(value)
                ):
                    bad.append(dict(run=case, step=step, metric=key))
                elif value is not None:
                    vals[key] = num(value, 0 if key == "tracking_error" else None)
            by_step[step] = vals
        runs[case + "_values"] = by_step
    if bad:
        findings.append("nonfinite_logged")
    skipped = []
    if runs["baseline"] != runs["candidate"]:
        findings.append("evaluation_mismatch")
    else:
        a, b = runs["baseline_values"], runs["candidate_values"]
        for step in sorted(a.keys() & b.keys()):
            if not all(k in a[step] and k in b[step] for k in keys):
                skipped.append(step)
                continue
            dr, de = (b[step][k] - a[step][k] for k in keys)
            measured.append(dict(step=step, reward_delta=dr, error_delta=de))
            if dr > 0 and de > 0:
                findings.append({"reward_up_error_up": step})
        if not measured:
            findings.append("no_comparable_steps")
    return dict(
        findings=findings,
        first_nonfinite_by_run={
            k: next((r for r in bad if r["run"] == k), None) for k in ("baseline", "candidate")
        },
        skipped=skipped,
        comparisons=measured,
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
