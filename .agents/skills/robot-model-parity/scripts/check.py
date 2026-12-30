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


def fields(x):
    require(isinstance(x, dict) and x, "expected nonempty object")
    return sorted(label(k) for k in x)


def aggregate(parts):
    # Symmetric tensors in a common basis, before the parallel-axis shift.
    import numpy as np

    bodies = []
    for part in seq(parts):
        m = num(part["kg"])
        require(m > 0, "non-positive mass")
        c = np.array(vec(part["com_m"], 3))
        xx, yy, zz, xy, xz, yz = vec(part["inertia_kg_m2"], 6)
        matrix = np.array([[xx, xy, xz], [xy, yy, yz], [xz, yz, zz]])
        try:
            p = np.linalg.eigvalsh(matrix)
        except np.linalg.LinAlgError as err:
            raise ValueError("inertia eigensolver failed") from err
        require(
            p[0] >= 0 and p[2] <= (p[0] + p[1]) * (1 + 1e-10), "physically invalid central inertia"
        )
        bodies.append((m, c, matrix))
    mass = sum(m for m, _, _ in bodies)
    center = sum(m * r for m, r, _ in bodies) / mass
    tensor = np.zeros((3, 3))
    for m, r, matrix in bodies:
        u = r - center
        tensor += matrix + m * ((u @ u) * np.eye(3) - np.outer(u, u))
    require(np.isfinite(tensor).all() and np.isfinite(center).all(), "arithmetic overflow")
    return {
        "kg": [mass],
        "com_m": center.tolist(),
        "inertia_kg_m2": tensor[[0, 1, 2, 0, 0, 1], [0, 1, 2, 1, 2, 2]].tolist(),
    }


def axis(j):
    v = vec(j["axis"], 3)
    length = math.hypot(*v)
    sign = num(j["sign"])
    require(sign in (-1, 1) and length > 0 and math.isfinite(length), "bad axis or sign")
    return [sign * x / length for x in v]


def joint(j):
    out = {"axis": axis(j)}
    for key in ("range_rad", "effort_nm"):
        if key in j:
            lo, hi = vec(j[key], 2)
            require(lo <= hi, "reversed joint interval")
            out[key] = [lo, hi] if j["sign"] == 1 else [-hi, -lo]
    return out


def check(d):
    issues, comparisons = [], []
    for kind, fn in (("groups", aggregate), ("joints", joint)):
        a, b = d["source"][kind], d["target"][kind]
        if kind == "joints" and a == {} and b == {}:
            issues.append({"kind": kind, "reason": "no_axes_provided"})
            continue
        for key in sorted(set(fields(a)) | set(fields(b))):
            if key not in a or key not in b:
                issues.append(
                    {"name": key, "missing": "source" if key not in a else "target", "kind": kind}
                )
                continue
            left, right = fn(a[key]), fn(b[key])
            for field in sorted(left.keys() | right.keys()):
                if field not in left or field not in right:
                    issues.append(
                        dict(
                            name=key,
                            field=field,
                            missing="source" if field not in left else "target",
                            reason="missing_limit",
                        )
                    )
                    continue
                x = left[field]
                y = right[field]
                delta = max(abs(u - v) for u, v in zip(x, y))
                tol = num(d["atol"][field], 0)
                row = dict(name=key, field=field, source=x, target=y, max_abs=delta, atol=tol)
                comparisons.append(row)
                if delta > tol:
                    issues.append(row)
    totals = {
        side: math.fsum(num(p["kg"], 0) for g in d[side]["groups"].values() for p in seq(g))
        for side in ("source", "target")
    }
    return dict(findings=issues, compared=comparisons, declared_mass_kg=totals)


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
