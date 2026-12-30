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


def flag(x):
    require(type(x) is bool, "expected true or false")
    return x


def names(x):
    a = [label(v) for v in seq(x)]
    require(len(set(a)) == len(a), "duplicate labels")
    return a


def fields(x):
    require(isinstance(x, dict) and x, "expected nonempty object")
    return sorted(label(k) for k in x)


def check(d):
    envs = names(d["envs"])
    reset = names(d["reset"])
    require(len(envs) > len(reset) and set(reset) <= set(envs), "require a partial reset")
    shapes = d["widths"]
    require(
        all(type(shapes[k]) is int and shapes[k] > 0 for k in ("obs", "action", "history")),
        "invalid widths",
    )
    tol = num(d["atol"], 0)
    baseline = vec(d["reset_history"], shapes["history"])
    findings = []
    for key in ("pre", "post", "samples"):
        require(fields(d[key]) == sorted(envs), f"environment set differs at {key}")
    for e in envs:
        before, after = [vec(d[k][e], shapes["history"]) for k in ("pre", "post")]
        target = baseline if e in reset else before
        if max(abs(x - y) for x, y in zip(target, after)) > tol:
            findings.append(
                dict(env=e, reason="reset_history" if e in reset else "other_env_changed")
            )
        if e in reset and all(abs(x - y) <= tol for x, y in zip(before, baseline)):
            findings.append(dict(env=e, reason="uninformative_reset_probe"))
        for phase in ("zero", "probe"):
            frame = d["samples"][e][phase]
            invalid = False
            for k in ("obs", "action", "reward"):
                raw = [frame[k]] if k == "reward" else seq(frame[k])
                for index, value in enumerate(raw):
                    if value in ("NaN", "Inf", "-Inf") or (
                        type(value) is float and not math.isfinite(value)
                    ):
                        invalid = True
                        findings.append(
                            dict(env=e, phase=phase, field=k, index=index, reason="nonfinite")
                        )
                    else:
                        num(value)
                if k == "reward":
                    continue
                values = raw
                if len(values) != shapes[k]:
                    findings.append(dict(env=e, phase=phase, reason=k + "_width"))
            flag(frame["terminated"])
            flag(frame["truncated"])
            if invalid:
                continue
            action = frame["action"]
            if max(map(abs, action)) > num(d["action_abs_max"], 0):
                findings.append(dict(env=e, phase=phase, reason="action_range"))
            if (max(map(abs, action)) <= tol) != (phase == "zero"):
                findings.append(dict(env=e, phase=phase, reason="wrong_probe"))
            if frame["terminated"] or frame["truncated"]:
                findings.append(
                    dict(
                        env=e,
                        phase=phase,
                        reason="episode_boundary",
                        terminated=frame["terminated"],
                        truncated=frame["truncated"],
                    )
                )
    changed = sorted(item["env"] for item in findings if item["reason"] == "other_env_changed")
    return dict(
        findings=findings,
        reset=reset,
        unexpected_changes=changed,
        untouched=sorted(set(envs) - set(reset) - set(changed)),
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
