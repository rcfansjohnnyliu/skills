"""Analytic part verification and conservative assembly envelope checks."""

import math
from itertools import combinations

from .mds import validate
from . import shapes


def _positive_finite(number):
    return number > 0 and math.isfinite(number)


def _xy_extents(profile, rotation):
    if profile["kind"] == "circle":
        radius = profile["diameter"] / 2
        return radius, radius
    x = profile["width"] / 2
    y = profile["depth"] / 2
    if rotation % 90 == 0:
        return (x, y) if rotation % 180 == 0 else (y, x)
    radians = math.radians(rotation)
    cos = abs(math.cos(radians))
    sin = abs(math.sin(radians))
    return x * cos + y * sin, x * sin + y * cos


def _bounds(part, translation, rotation):
    x, y, z = translation
    envelopes = []
    for _, section in shapes.intervals(part):
        profile = section["profile"]
        if profile["kind"] == "polygon":
            theta = math.radians(rotation)
            c, s = math.cos(theta), math.sin(theta)
            axes = list(zip(*[(c*a-s*b, s*a+c*b) for a,b in profile["vertices"]]))
            envelopes.append([min(axes[0]), min(axes[1]), max(axes[0]), max(axes[1])])
        else:
            ex, ey = _xy_extents(profile, rotation)
            envelopes.append([-ex, -ey, ex, ey])
    low = [x + min(row[0] for row in envelopes), y + min(row[1] for row in envelopes), z]
    high = [x + max(row[2] for row in envelopes), y + max(row[3] for row in envelopes), z + part["height"]]
    if all(_positive_finite(end - start) for start, end in zip(low, high)):
        return low + high
    return None


def _circle_area(diameter):
    radius = diameter / 2
    return radius * radius * math.pi


def _volume(part):
    profile = part["profile"]
    if "axial_features" in part or profile["kind"] == "polygon" or "edge_finish" in part:
        try:
            volume = shapes.moments(part)[0]
        except (ValueError, OverflowError):
            return None
        return volume if _positive_finite(volume) else None
    if profile["kind"] == "rectangle":
        outline_area = profile["width"] * profile["depth"]
    else:
        outline_area = _circle_area(profile["diameter"])
    openings_area = sum(_circle_area(hole["diameter"]) for hole in part["holes"])
    volume = (outline_area - openings_area) * part["height"]
    return volume if _positive_finite(volume) else None


def _overlap_candidates(occurrences, allowed_pairs, tolerance):
    ids_with_bounds = sorted(identifier for identifier, item in occurrences.items() if item["bounds_mm"] is not None)
    candidates = []
    for first, second in combinations(ids_with_bounds, 2):
        a = occurrences[first]["bounds_mm"]
        b = occurrences[second]["bounds_mm"]
        intersection = [min(a[axis + 3], b[axis + 3]) - max(a[axis], b[axis]) for axis in range(3)]
        if all(length > tolerance for length in intersection):
            candidates.append({
                "occurrences": [first, second],
                "penetration_mm": intersection,
                "allowed": (first, second) in allowed_pairs,
            })
    return candidates


def verify_geometry(data: object) -> dict:
    """Check finite part metrics and rotated assembly bounding boxes.

    Positive intersection lengths identify possible interference. Faces may
    touch. The check uses envelopes, so a reported pair may have no true
    solid intersection, for example when a component occupies a through hole.
    """
    model = validate(data)
    parts = {}
    definitions = {part["id"]: part for part in model["parts"]}
    errors = []
    for identifier, part in definitions.items():
        bounds = _bounds(part, [0.0, 0.0, 0.0], 0.0)
        volume = _volume(part)
        if bounds is None:
            errors.append(f"Part {identifier!r} has non-representable local bounds")
        if volume is None:
            errors.append(f"Could not compute a finite positive volume for part {identifier!r}")
        parts[identifier] = {"bounds_mm": bounds, "volume_mm3": volume}

    occurrences = {}
    for occurrence in model["occurrences"]:
        identifier = occurrence["id"]
        part_id = occurrence["part"]
        translation = occurrence["translation"]
        rotation = occurrence["rotation_deg"]
        bounds = _bounds(definitions[part_id], translation, rotation)
        if bounds is None:
            errors.append(f"Occurrence {identifier!r} has non-representable assembly bounds")
        occurrences[identifier] = {
            "part": part_id, "translation_mm": translation, "rotation_deg": rotation, "bounds_mm": bounds,
        }

    tolerance = model["checks"]["tolerance_mm"]
    allowed_pairs = {tuple(pair) for pair in model["checks"]["allow_overlap"]}
    candidates = _overlap_candidates(occurrences, allowed_pairs, tolerance)
    return {
        "passed": not errors and all(candidate["allowed"] for candidate in candidates),
        "parts": parts,
        "occurrences": occurrences,
        "checks": {"tolerance_mm": tolerance, "overlap_candidates": candidates, "errors": errors},
    }
