"""Read and validate the Mechanical Design Schema V0.1 interchange format."""

import hashlib
import json
import math
import re
from pathlib import Path

from . import shapes


SCHEMA_VERSION = "0.1"
DEFAULT_TOLERANCE_MM = 1e-6
_ID = re.compile(r"[A-Za-z][A-Za-z0-9_-]{0,63}")
_WINDOWS_RESERVED = {"CON", "PRN", "AUX", "NUL"} | {
    f"{prefix}{index}" for prefix in ("COM", "LPT") for index in range(1, 10)
}


def _fields(value, path, required, optional=()):
    if not isinstance(value, dict):
        raise ValueError(f"{path}: expected an object")
    missing = set(required) - value.keys()
    if missing:
        raise ValueError(f"{path}: missing fields {', '.join(sorted(missing))}")
    extra = value.keys() - set(required) - set(optional)
    if extra:
        raise ValueError(f"{path}: unknown fields {', '.join(sorted(map(str, extra)))}")
    return value


def _array(value, path, size=None):
    if not isinstance(value, list):
        raise ValueError(f"{path}: expected an array")
    if size is not None and len(value) != size:
        raise ValueError(f"{path}: expected {size} entries")
    return value


def _text(value, path):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{path}: expected non-blank text")
    try:
        value.encode("utf-8")
    except UnicodeEncodeError as exc:
        raise ValueError(f"{path}: contains an invalid Unicode character") from exc
    return value


def _identifier(value, path):
    if not isinstance(value, str) or _ID.fullmatch(value) is None:
        raise ValueError(f"{path}: expected an ASCII letter followed by up to 63 letters, digits, '_' or '-'")
    if value.upper() in _WINDOWS_RESERVED:
        raise ValueError(f"{path}: {value!r} is a reserved Windows device name")
    return value


def _number(value, path):
    if type(value) not in (int, float):
        raise ValueError(f"{path}: expected a finite number")
    try:
        number = float(value)
    except OverflowError as exc:
        raise ValueError(f"{path}: expected a finite number") from exc
    if not math.isfinite(number):
        raise ValueError(f"{path}: expected a finite number")
    return number if number != 0 else 0.0


def _dimension(value, path):
    dimension = _number(value, path)
    if dimension <= 0:
        raise ValueError(f"{path}: expected a positive dimension in millimeters")
    return dimension


def _vector(value, path, size):
    return [_number(coordinate, f"{path}[{index}]") for index, coordinate in enumerate(_array(value, path, size))]


def _profile(value, path):
    if not isinstance(value, dict):
        raise ValueError(f"{path}: expected an object")
    kind = value.get("kind")
    if kind == "rectangle":
        dimensions = ("width", "depth")
    elif kind == "circle":
        dimensions = ("diameter",)
    elif kind == "polygon":
        _fields(value, path, ("kind", "vertices"))
        points = [_vector(item, f"{path}.vertices[{index}]", 2)
                  for index, item in enumerate(_array(value["vertices"], f"{path}.vertices"))]
        if not 3 <= len(points) <= 32:
            raise ValueError(f"{path}.vertices: expected 3–32 straight-edge vertices")
        return {"kind": kind, "vertices": shapes.check_polygon(points)}
    else:
        raise ValueError(f"{path}.kind: expected 'rectangle', 'circle' or 'polygon'")
    _fields(value, path, ("kind", *dimensions))
    return {"kind": kind, **{name: _dimension(value[name], f"{path}.{name}") for name in dimensions}}


def _hole(value, path, profile, previous_holes, *, allow_taper=False):
    _fields(value, path, ("center", "diameter"), ("end_diameter",) if allow_taper else ())
    center = _vector(value["center"], f"{path}.center", 2)
    diameter = _dimension(value["diameter"], f"{path}.diameter")
    end = _dimension(value.get("end_diameter", diameter), f"{path}.end_diameter")
    radius = max(diameter, end) / 2
    if radius == 0:
        raise ValueError(f"{path}.diameter: radius is too small to represent")
    if shapes.clearance(profile, center) <= radius:
        raise ValueError(f"{path}: through hole must lie strictly inside the profile")
    for index, other in enumerate(previous_holes):
        if math.dist(center, other["center"]) <= radius + max(other["diameter"], other.get("end_diameter", 0)) / 2:
            raise ValueError(f"{path}: through hole cannot touch or overlap hole {index}")
    result = {"center": center, "diameter": diameter}
    if end != diameter:
        result["end_diameter"] = end
    return result


def _part(value, path):
    _fields(value, path, ("id", "profile", "height"), ("holes", "axial_features", "feature_intent", "edge_finish"))
    identifier = _identifier(value["id"], f"{path}.id")
    profile = _profile(value["profile"], f"{path}.profile")
    height = _dimension(value["height"], f"{path}.height")
    holes = []
    for index, hole in enumerate(_array(value.get("holes", []), f"{path}.holes")):
        holes.append(_hole(hole, f"{path}.holes[{index}]", profile, holes))
    part = {"id": identifier, "profile": profile, "height": height, "holes": holes}
    if "axial_features" in value:
        bands = _bands(value["axial_features"], f"{path}.axial_features")
        if holes or bands[0]["profile"] != profile or not math.isclose(
            height, math.fsum(row["height"] for row in bands), rel_tol=0, abs_tol=1e-8,
        ):
            raise ValueError(f"{path}: bands must match the base profile and overall height, and own their holes")
        part.update(axial_features=bands, feature_intent=shapes.intents(bands))
    if "feature_intent" in value and value["feature_intent"] != part.get("feature_intent"):
        raise ValueError(f"{path}: feature_intent differs from the geometry-derived semantics")
    if "edge_finish" in value:
        finish = _fields(value["edge_finish"], f"{path}.edge_finish", ("kind", "size", "end"))
        size = _dimension(finish["size"], f"{path}.edge_finish.size")
        if (profile["kind"] != "circle" or holes or "axial_features" in part or
            finish["kind"] not in ("fillet", "chamfer") or finish["end"] not in ("upper", "lower") or
            size >= min(height, profile["diameter"]/2)):
            raise ValueError(f"{path}: external end finish requires a simple cylinder and a size below its height and radius")
        part["edge_finish"] = {**finish, "size": size}
    return part


def _bands(value, path):
    rows = _array(value, path)
    if not 2 <= len(rows) <= 32:
        raise ValueError(f"{path}: expected 2–32 ordered sections")
    result = []
    for index, item in enumerate(rows):
        key = f"{path}[{index}]"
        _fields(item, key, ("id", "kind", "depends_on", "profile", "height", "holes"))
        expected = [result[-1]["id"]] if result else []
        if item["depends_on"] != expected or item["kind"] != "section_extrusion":
            raise ValueError(f"{key}: section must depend exactly on its preceding section")
        profile = _profile(item["profile"], f"{key}.profile")
        if result and result[0]["profile"] != profile and (
            result[0]["profile"]["kind"] == "polygon" or profile["kind"] == "polygon"
        ):
            raise ValueError(f"{key}: polygonal sections must share a common outline")
        holes = []
        for hole_index, hole in enumerate(_array(item["holes"], f"{key}.holes")):
            holes.append(_hole(hole, f"{key}.holes[{hole_index}]", profile, holes, allow_taper=True))
        result.append({"id": _identifier(item["id"], f"{key}.id"), "kind": item["kind"],
                       "depends_on": expected, "profile": profile,
                       "height": _dimension(item["height"], f"{key}.height"), "holes": holes})
    _unique_ids(result, "section")
    return result


def _occurrence(value, path, part_ids):
    _fields(value, path, ("id", "part", "translation"), ("rotation_deg",))
    identifier = _identifier(value["id"], f"{path}.id")
    part_id = _identifier(value["part"], f"{path}.part")
    if part_id not in part_ids:
        raise ValueError(f"{path}.part: unknown part {part_id!r}")
    translation = _vector(value["translation"], f"{path}.translation", 3)
    rotation = _number(value.get("rotation_deg", 0), f"{path}.rotation_deg") % 360
    if rotation == 360:
        # Some tiny negative angles round to exactly 360 after modulo.
        rotation = 0.0
    return {"id": identifier, "part": part_id, "translation": translation, "rotation_deg": rotation}


def _unique_ids(items, namespace):
    seen = set()
    for item in items:
        identifier = item["id"]
        if identifier.lower() in seen:
            raise ValueError(f"duplicate {namespace} id {identifier!r}")
        seen.add(identifier.lower())
    return {item["id"] for item in items}


def _evidence(value, path):
    _fields(value, path, ("source", "note"), ("status",))
    status = value.get("status", "nominal")
    if status not in ("measured", "nominal", "estimated"):
        raise ValueError(f"{path}.status: expected 'measured', 'nominal' or 'estimated'")
    return {
        "source": _text(value["source"], f"{path}.source"),
        "note": _text(value["note"], f"{path}.note"),
        "status": status,
    }


def _checks(value, occurrence_ids):
    _fields(value, "$.checks", (), ("allow_overlap", "tolerance_mm"))
    tolerance = _number(value.get("tolerance_mm", DEFAULT_TOLERANCE_MM), "$.checks.tolerance_mm")
    if tolerance < 0:
        raise ValueError("$.checks.tolerance_mm: expected a nonnegative tolerance in millimeters")
    pairs = set()
    for index, pair in enumerate(_array(value.get("allow_overlap", []), "$.checks.allow_overlap")):
        path = f"$.checks.allow_overlap[{index}]"
        first, second = [_identifier(identifier, path) for identifier in _array(pair, path, 2)]
        if first == second or first not in occurrence_ids or second not in occurrence_ids:
            raise ValueError(f"{path}: expected two distinct existing occurrence ids")
        ordered = tuple(sorted((first, second)))
        if ordered in pairs:
            raise ValueError(f"{path}: duplicate overlap exception for {first!r} and {second!r}")
        pairs.add(ordered)
    return {"allow_overlap": [list(pair) for pair in sorted(pairs)], "tolerance_mm": tolerance}


def validate(data: object) -> dict:
    """Return an independent canonical copy, or raise ValueError for invalid MDS."""
    _fields(data, "$", ("schema_version", "name", "units", "parts", "occurrences"), ("evidence", "checks"))
    if data["schema_version"] != SCHEMA_VERSION:
        raise ValueError(f"$.schema_version: expected {SCHEMA_VERSION!r}")
    if data["units"] != "mm":
        raise ValueError("$.units: expected 'mm'")
    name = _text(data["name"], "$.name")
    parts = [_part(part, f"$.parts[{index}]") for index, part in enumerate(_array(data["parts"], "$.parts"))]
    if not parts:
        raise ValueError("$.parts: at least one part is required")
    part_ids = _unique_ids(parts, "part")
    occurrences = [
        _occurrence(item, f"$.occurrences[{index}]", part_ids)
        for index, item in enumerate(_array(data["occurrences"], "$.occurrences"))
    ]
    occurrence_ids = _unique_ids(occurrences, "occurrence")
    if occurrences or len(parts) > 1:
        unplaced = part_ids - {item["part"] for item in occurrences}
        if unplaced:
            raise ValueError(f"$.occurrences: no occurrence for parts {', '.join(sorted(unplaced))}")
    evidence = [
        _evidence(item, f"$.evidence[{index}]")
        for index, item in enumerate(_array(data.get("evidence", []), "$.evidence"))
    ]
    return {
        "schema_version": SCHEMA_VERSION, "name": name, "units": "mm",
        "parts": parts, "occurrences": occurrences, "evidence": evidence,
        "checks": _checks(data.get("checks", {}), occurrence_ids),
    }


def _unique_keys(pairs):
    obj = {}
    for key, value in pairs:
        if key in obj:
            raise ValueError(f"MDS JSON has a duplicate key {key!r}")
        obj[key] = value
    return obj


def _reject_constant(token):
    raise ValueError(f"MDS JSON requires finite numbers, received {token}")


def parse(text: str) -> dict:
    """Parse JSON text and return validated, canonical MDS."""
    data = json.loads(text.removeprefix("\ufeff"), object_pairs_hook=_unique_keys, parse_constant=_reject_constant)
    return validate(data)


def load(path: str | Path) -> dict:
    """Read an MDS JSON file encoded as UTF-8, with an optional BOM."""
    return parse(Path(path).read_text(encoding="utf-8"))


def digest(data: object) -> str:
    """Return the SHA-256 hex digest of the canonical MDS JSON bytes."""
    canonical = json.dumps(validate(data), ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()
