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


def names(x):
    a = [label(v) for v in seq(x)]
    require(len(set(a)) == len(a), "duplicate labels")
    return a


def fields(x):
    require(isinstance(x, dict) and x, "expected nonempty object")
    return sorted(label(k) for k in x)


def exceeds(value, limit):
    return value > limit and not math.isclose(value, limit, rel_tol=1e-12)


def check(d):
    labels = names(d["legs"])
    require(len(labels) > 1, "need multiple legs")
    require(fields(d["observed"]) == sorted(labels), "inconsistent legs")

    def events(side, leg):
        pairs = []
        require(isinstance(d[side][leg], list), "expected event list")
        for row in d[side][leg]:
            t, event = seq(row, 2)
            require(event in ("on", "off"), "unknown edge")
            pairs.append((num(t), event))
        increasing([p[0] for p in pairs])
        require(all(a[1] != b[1] for a, b in zip(pairs, pairs[1:])), "repeated edge")
        return pairs

    if d.get("mode") == "observed_only":
        from statistics import median

        require("plan" not in d, "do not ignore a provided plan")
        threshold = num(d.get("min_interval_s", 0), 0)
        issues, stats = [], {}
        for leg in labels:
            obs = events("observed", leg)
            if not obs:
                issues.append(dict(leg=leg, reason="no_events"))
            times = [t for t, x in obs if x == "on"]
            periods = [b - a for a, b in zip(times, times[1:])]
            durations = {"on": [], "off": []}
            for i, ((a, state), (b, _)) in enumerate(zip(obs, obs[1:])):
                durations[state].append(b - a)
                if exceeds(threshold, b - a):
                    issues.append(
                        dict(
                            leg=leg,
                            reason="short_interval",
                            edge_index=i,
                            state=state,
                            start_s=a,
                            duration_s=b - a,
                        )
                    )
            stats[leg] = dict(
                events=len(obs),
                cycles=len(periods),
                median_cycle_s=median(periods) if periods else None,
                closed_intervals_s=durations,
            )
        return dict(findings=issues, unknown=["planned_timing", "leg_assignment"], channels=stats)
    require("mode" not in d, "unknown mode")
    require(fields(d["plan"]) == sorted(labels), "inconsistent legs")
    window = num(d["max_shift_s"], 0)
    tol = num(d["tolerance_s"], 0)
    require(window >= tol, "matching window must cover tolerance")

    def match(a, b):
        if not a or len(a) != len(b) or any(i[1] != j[1] for i, j in zip(a, b)):
            return None
        return [j[0] - i[0] for i, j in zip(a, b)]

    predicted = {leg: events("plan", leg) for leg in labels}
    issues, delays, possible = [], {}, {}
    for leg in labels:
        obs = events("observed", leg)
        offsets = match(predicted[leg], obs)
        possible[leg] = []
        for name in labels:
            ds = match(predicted[name], obs)
            if ds is not None and not exceeds(max(map(abs, ds)), tol):
                possible[leg].append(name)
        if not obs or not predicted[leg]:
            issues.append(
                dict(
                    leg=leg,
                    reason="no_events",
                    plan_count=len(predicted[leg]),
                    observed_count=len(obs),
                )
            )
        elif offsets is None:
            issues.append(dict(leg=leg, reason="unmatched_event_sequence"))
        elif exceeds(max(map(abs, offsets)), window):
            issues.append(dict(leg=leg, reason="outside_match_window"))
        else:
            delays[leg] = offsets
            for index, v in enumerate(offsets):
                if exceeds(abs(v), tol):
                    issues.append(dict(leg=leg, index=index, reason="late" if v > 0 else "early"))
    swaps = [
        [a, b]
        for i, a in enumerate(labels)
        for b in labels[i + 1 :]
        if possible[a] == [b] and possible[b] == [a]
    ]
    return dict(
        findings=issues,
        observed_minus_planned_s=delays,
        compatible_plans=possible,
        possible_swaps=swaps,
        ambiguous=[k for k, v in possible.items() if len(v) > 1],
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
