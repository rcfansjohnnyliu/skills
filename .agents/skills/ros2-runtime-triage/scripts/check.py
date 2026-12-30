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


def check(d):
    p, s = d["publisher"], d["subscriber"]
    conflicts, missing = [], []
    encoding = d.get("qos_encoding", "text")
    require(encoding in ("text", "rmw_numeric"), "unknown QoS encoding")
    decoded = {}

    for field in ("topic", "type", "domain", "clock"):
        x, y = p.get(field), s.get(field)
        if x is None or y is None:
            missing.append(field)
            continue
        if field == "domain":
            require(all(type(i) is int and i >= 0 for i in (x, y)), "domain must be integer")
        else:
            label(x)
            label(y)
        if x != y:
            conflicts.append(field)
    for field, values in {
        "reliability": ("best_effort", "reliable"),
        "durability": ("volatile", "transient_local"),
    }.items():
        offered, requested = p.get(field), s.get(field)
        if encoding == "rmw_numeric":

            def decode(x, values=values):
                # In the RMW enums 1 is the stronger offer and 2 the weaker.
                if type(x) is int and x in (1, 2):
                    return values[2 - x]
                return x if x in values else None

            offered, requested = decode(offered), decode(requested)
        decoded[field] = dict(
            offered=offered if offered in values else None,
            requested=requested if requested in values else None,
        )
        if offered not in values or requested not in values:
            missing.append(field)
        elif values.index(offered) < values.index(requested):
            conflicts.append(field)
    if "tf" in d:
        begin, end, t = vec(d["tf"], 3)
        if begin > end:
            conflicts.append("tf_no_overlap")
        elif "clock" in missing or "clock" in conflicts:
            missing.append("tf_clock_alignment")
        elif not begin <= t <= end:
            conflicts.append("tf_past" if t < begin else "tf_future")
    else:
        missing.append("tf")
    misses = []
    if "cycles_ms" in d:
        budget = num(d["budget_ms"])
        require(budget > 0, "budget must be positive")
        misses = [i for i, t in enumerate(seq(d["cycles_ms"])) if num(t, 0) > budget]
        if misses:
            conflicts.append("cycle_overrun")
    return dict(findings=conflicts, unknown=missing, overrun_indices=misses, qos=decoded)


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
