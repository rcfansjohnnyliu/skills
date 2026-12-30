"""Offline checker for normalized evidence. No device or network access."""

import json


import sys

from pathlib import Path


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def seq(x, size=None):
    require(
        isinstance(x, list) and x and (size is None or len(x) == size), "empty list or wrong length"
    )
    return x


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


def check(d):
    checks = ["frame", "start_bounds", "ik", "goal_bounds", "collision_free", "path", "timing"]
    rows, unknown, bad = [], [], []
    stages = seq(d["stages"])
    names([s["stage"] for s in stages])
    for stage in stages:
        name = stage["stage"]
        raw = stage.get("attached", [])
        require(isinstance(raw, list), "attached must be a list")
        attached = names(raw) if raw else []
        require(isinstance(stage.get("blocking_pairs", []), list), "blocking_pairs must be a list")
        waypoint = stage.get("first_collision_index")
        if waypoint is not None:
            count = stage["waypoints"]
            require(
                stage.get("collision_free") is False
                and type(count) is int
                and type(waypoint) is int
                and 0 <= waypoint < count,
                "invalid first collision index",
            )
        pairs = []
        for pair in stage.get("blocking_pairs", []):
            seq(pair, 2)
            pairs.append(names(pair))
        require(
            not pairs or stage.get("collision_free") is False,
            "blocking pair conflicts with collision status",
        )
        for key in checks:
            state = stage.get(key)
            event = dict(stage=name, check=key)
            if state is None:
                unknown.append(event)
            elif not flag(state):
                if key == "collision_free":
                    event.update(blocking_pairs=pairs, attached=attached)
                    if waypoint is not None:
                        event.update(first_collision_index=waypoint, waypoints=count)
                bad.append(event)
        rows.append({"stage": name, "attached": attached})
    return dict(
        findings=bad, first_observed_failure=bad[0] if bad else None, unknown=unknown, scenes=rows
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
