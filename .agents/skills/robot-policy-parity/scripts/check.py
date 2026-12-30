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


def label(x):
    require(isinstance(x, str) and x.strip(), "expected nonempty name")
    return x


def increasing(x):
    require(all(a < b for a, b in zip(x, x[1:])), "expected strictly increasing values")
    return x


def names(x):
    a = [label(v) for v in seq(x)]
    require(len(set(a)) == len(a), "duplicate labels")
    return a


def check(d):
    order = names(d["stages"])
    a, b = d["training"], d["deployment"]
    findings, trace = [], []
    for stage in order:
        x, y = names(a["labels"][stage]), names(b["labels"][stage])
        if x != y:
            findings.append(dict(stage=stage, training_labels=x, deployment_labels=y))
    for run in (a, b):
        increasing([num(r["time_s"]) for r in seq(run["frames"])])
    ta = [r["time_s"] for r in a["frames"]]
    tb = [r["time_s"] for r in b["frames"]]
    if ta != tb:
        return dict(findings=findings + ["time_alignment_required"], first_numeric=None, compared=0)
    count = 0
    stats = {
        k: dict(max_abs=None, compared=0, frames_over_tolerance=0, last_mismatch_s=None)
        for k in order
    }
    uninformative = set(order)
    for left, right in zip(a["frames"], b["frames"]):
        for stage in order:
            tol = num(d["atol"][stage], 0)
            x, y = [vec(r[stage], len(cfg["labels"][stage])) for cfg, r in ((a, left), (b, right))]
            if len(x) != len(y):
                if not trace:
                    trace.append(
                        dict(stage=stage, time_s=left["time_s"], reason="different_lengths")
                    )
                continue
            if len(set(x)) == len(x) and (len(x) > 1 or x[0] != 0):
                uninformative.discard(stage)
            st = stats[stage]
            peak = max(abs(u - v) for u, v in zip(x, y))
            st["max_abs"] = max(st["max_abs"] or 0.0, peak)
            st["compared"] += len(x)
            if peak > tol:
                st["frames_over_tolerance"] += 1
                st["last_mismatch_s"] = left["time_s"]
            for j, (u, v) in enumerate(zip(x, y)):
                count += 1
                if abs(u - v) > tol and not trace:
                    trace.append(
                        dict(
                            time_s=left["time_s"],
                            stage=stage,
                            index=j,
                            training=u,
                            deployment=v,
                            abs_error=abs(u - v),
                            atol=tol,
                        )
                    )
    return dict(
        findings=findings + trace,
        first_numeric=next(iter(trace), None),
        compared=count,
        by_stage=stats,
        needs_distinct_probe=sorted(uninformative),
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
