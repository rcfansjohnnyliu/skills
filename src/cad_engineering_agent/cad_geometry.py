"""Compare reopened native parts in the common MDS local coordinate frame."""

import math
from .shapes import moments


TARGETS = ("fusion", "solidworks")
LINEAR_TOLERANCE_MM = 1e-4
VOLUME_ABS_TOLERANCE_MM3 = 1e-5
VOLUME_REL_TOLERANCE = 1e-6


def expected_parts(model: dict, geometry: dict) -> dict:
    """Compute independent centroids, hole geometry and driving dimensions."""
    result = {}
    for part in model["parts"]:
        part_id, height = part["id"], part["height"]
        expected = geometry["parts"][part_id]
        volume = expected["volume_mm3"]
        holes = [{"center_mm": item["center"], "diameter_mm": item["diameter"]} for item in part["holes"]]
        solid_area = volume / height
        fractions = [(math.pi * (hole["diameter_mm"] / 2) ** 2) / solid_area for hole in holes]
        centroid = [-math.fsum(fraction * hole["center_mm"][axis]
                               for fraction, hole in zip(fractions, holes)) for axis in (0, 1)]
        dimensions = {key: value for key, value in part["profile"].items() if key not in ("kind", "vertices")}
        advanced = "axial_features" in part
        center = [*centroid, height / 2]
        if advanced or part["profile"]["kind"] == "polygon" or "edge_finish" in part:
            _, mx, my, mz = moments(part)
            center = [value / volume for value in (mx,my,mz)]
        if part["profile"]["kind"] == "polygon":
            bounds = expected["bounds_mm"]
            dimensions = {"width": bounds[3]-bounds[0], "depth": bounds[4]-bounds[1]}
        result[part_id] = {
            **expected, "centroid_mm": center, "holes": holes, "solid_count": 1,
            "dimensions_mm": {**dimensions, "height": height},
        }
        if advanced:
            depths = {}
            for section in part["axial_features"]:
                depths[f"MDS Section {section['id']}"] = section["height"]
                for index, _ in enumerate(h for h in section["holes"] if "end_diameter" in h):
                    depths[f"MDS Taper {section['id']} {index+1}"] = section["height"]
            result[part_id]["section_depths_mm"] = depths
        if "edge_finish" in part:
            result[part_id]["revolve"] = True
    return result


def _scalar(value):
    if type(value) not in (float, int) or not math.isfinite(value):
        raise ValueError("Native measurement must be a finite number")
    return value


def _delta(left, right, tolerance: float, relative: float):
    if isinstance(left, list):
        if not isinstance(right, list) or len(left) != len(right):
            raise ValueError(f"Native measurement needs {len(left)} coordinates")
        errors = [_delta(first, second, tolerance, relative) for first, second in zip(left, right)]
        return [value for value, _ in errors], all(passed for _, passed in errors)
    difference = _scalar(right) - _scalar(left)
    if not math.isfinite(difference):
        raise ValueError("Native measurement difference is outside representable range")
    return difference, math.isclose(left, right, abs_tol=tolerance, rel_tol=relative)


def _metric(expected, actual: dict, tolerance=LINEAR_TOLERANCE_MM, relative=0.0):
    row = {"expected": expected, "tolerance": tolerance}
    if relative:
        row["relative_tolerance"] = relative
    for target in TARGETS:
        if target not in actual:
            row[target] = None
            continue
        value = actual[target]
        try:
            difference, passed = _delta(expected, value, tolerance, relative)
            row[target] = {"value": value, "delta": difference, "passed": passed}
        except (ValueError, OverflowError) as exc:
            row[target] = {"value": value, "passed": False, "error": str(exc)}
    row.update(cross_cad_delta=None, cross_cad_passed=None)
    if all(row[target] is not None and "delta" in row[target] for target in TARGETS):
        try:
            delta, passed = _delta(actual["fusion"], actual["solidworks"], tolerance, relative)
            row.update(cross_cad_delta=delta, cross_cad_passed=passed)
        except (ValueError, OverflowError) as exc:
            row.update(cross_cad_passed=False, cross_cad_error=str(exc))
    return row


def _failed(row):
    return row["cross_cad_passed"] is False or any(
        row[target] is not None and not row[target]["passed"] for target in TARGETS
    )


def _hole_matches(expected, observed):
    """Find a one-to-one in-tolerance assignment before showing nearest mismatches."""
    preference = []
    eligible = []
    for hole in expected:
        order = sorted(range(len(observed)), key=lambda i: (
            math.dist(observed[i]["center_mm"], hole["center_mm"]),
            abs(observed[i]["diameter_mm"] - hole["diameter_mm"]),
        ))
        preference.append(order)
        eligible.append([
            index for index in order
            if all(abs(actual - nominal) <= LINEAR_TOLERANCE_MM
                   for actual, nominal in zip(observed[index]["center_mm"], hole["center_mm"]))
            and abs(observed[index]["diameter_mm"] - hole["diameter_mm"]) <= LINEAR_TOLERANCE_MM
        ])

    by_expected = {}
    by_observed = {}
    for expected_index in range(len(expected)):
        queue = [expected_index]
        predecessor = {}
        available = None
        for source in queue:
            for candidate in eligible[source]:
                if candidate in predecessor:
                    continue
                predecessor[candidate] = source
                if candidate not in by_observed:
                    available = candidate
                    break
                queue.append(by_observed[candidate])
            if available is not None:
                break
        while available is not None:
            source = predecessor[available]
            old = by_expected.get(source)
            by_expected[source] = available
            by_observed[available] = source
            available = old

    unused = set(range(len(observed))) - by_observed.keys()
    for expected_index, order in enumerate(preference):
        if expected_index in by_expected:
            continue
        nearest = next((candidate for candidate in order if candidate in unused), None)
        if nearest is not None:
            by_expected[expected_index] = nearest
            unused.remove(nearest)
    return {source: observed[candidate] for source, candidate in by_expected.items()}


def _hole_list(part):
    rows = part.get("holes")
    if not isinstance(rows, list):
        raise ValueError("Native hole readback must be a list")
    for row in rows:
        if not isinstance(row, dict):
            raise ValueError("Native hole readback requires geometry objects")
        center = row.get("center_mm")
        if not isinstance(center, list) or len(center) != 2:
            raise ValueError("Native hole center requires two local XY coordinates")
        for component in center:
            _scalar(component)
        if _scalar(row.get("diameter_mm")) <= 0:
            raise ValueError("Native hole diameter must be positive")
    return rows


def _fusion_features(reference, part):
    features = part.get("features")
    valid_rows = isinstance(features, list) and all(
        isinstance(row, dict) and isinstance(row.get("name"), str) and row["name"].strip()
        for row in features
    )
    kinds = [row.get("kind") for row in features] if valid_rows else []
    dimensions = part.get("dimensions_mm")
    dimensions = dimensions if isinstance(dimensions, dict) else {}
    measured = {}
    for key, value in reference["dimensions_mm"].items():
        try:
            difference, passed = _delta(value, dimensions.get(key), LINEAR_TOLERANCE_MM, 0.0)
        except (ValueError, OverflowError):
            difference, passed = None, False
        measured[key] = {"expected_mm": value, "actual_mm": dimensions.get(key),
                         "delta_mm": difference, "passed": passed}
    sequence = ["revolve"] if reference.get("revolve") else ["sketch", "extrude"]
    return {"passed": kinds == sequence and all(row["passed"] for row in measured.values()),
            "observed": features, "dimensions": measured}


def compare_cad_geometry(model: dict, geometry: dict, readings: dict) -> dict:
    """Compare two independently reopened native models and the MDS predictions."""
    reference = expected_parts(model, geometry)
    hosts = {}
    parts = {}
    problems = []
    missing = []
    for target in TARGETS:
        reading = readings.get(target) or {}
        native_parts = reading.get("parts")
        metadata = {key: reading.get(key) for key in
                    ("host_version", "result_sha256", "artifacts", "measurement_version", "readback", "errors")}
        if reading and not reading.get("passed") and not native_parts:
            hosts[target] = {"status": "failed", **metadata}
            problems.append(f"{target}: native attempt did not produce verifiable measurements")
        elif reading.get("measurement_version") != "0.2" or reading.get("readback") != "reopened_native":
            hosts[target] = {"status": "not_verified", **metadata}
            missing.append(target)
        elif (not isinstance(native_parts, dict) or native_parts.keys() != reference.keys()
              or not all(isinstance(value, dict) for value in native_parts.values())):
            hosts[target] = {"status": "failed", **metadata}
            problems.append(f"{target}: part IDs differ from MDS")
        else:
            hosts[target] = {"status": "measured" if reading.get("passed") else "failed", **metadata}
            parts[target] = native_parts
            if not reading.get("passed"):
                problems.append(f"{target}: native integrity or baseline measurement failed")

    metrics = {}
    for part_id, expected in reference.items():
        observations = {target: value[part_id] for target, value in parts.items()}
        rows = {}
        for field in ("bounds_mm", "volume_mm3", "centroid_mm", "solid_count"):
            values = {target: actual.get(field) for target, actual in observations.items()}
            if field == "solid_count":
                values = {target: value if type(value) is int else None for target, value in values.items()}
                rows[field] = _metric(expected[field], values, 0.0)
            elif field == "volume_mm3":
                rows[field] = _metric(expected[field], values, VOLUME_ABS_TOLERANCE_MM3, VOLUME_REL_TOLERANCE)
            else:
                rows[field] = _metric(expected[field], values)
        if "section_depths_mm" in expected:
            depths = {}
            for name, reference_depth in expected["section_depths_mm"].items():
                row = _metric(reference_depth, {
                    target: actual.get("section_depths_mm", {}).get(name) for target, actual in observations.items()
                })
                depths[name] = row
                if _failed(row):
                    problems.append(f"{part_id}/{name}: native feature depth differs")
            problems.extend(f"{part_id}/{key}: measurement differs" for key, row in rows.items() if _failed(row))
            if any(set(actual.get("section_depths_mm", {})) != set(depths) for actual in observations.values()):
                problems.append(f"{part_id}: native feature names differ")
            rows["section_depths_mm"] = depths
            rows["axial_holes_measurement"] = "use native STL comparison for axial hole stations"
            metrics[part_id] = rows
            continue
        observed_holes = {}
        counts = {}
        for target, actual in observations.items():
            try:
                candidate = _hole_list(actual)
                counts[target] = len(candidate)
                observed_holes[target] = _hole_matches(expected["holes"], candidate)
            except (ValueError, OverflowError) as exc:
                problems.append(f"{target}/{part_id}: {exc}")
        rows["hole_count"] = _metric(len(expected["holes"]), counts, 0.0)
        if "fusion" in observations:
            rows["fusion_features"] = _fusion_features(expected, observations["fusion"])
            if not rows["fusion_features"]["passed"]:
                problems.append(f"fusion/{part_id}: reopened parametric features or driving dimensions differ")
        if expected.get("revolve") and "solidworks" in observations:
            features = observations["solidworks"].get("features", [])
            if features != [{"name": "MDS End Revolve", "kind": "revolve"}]:
                problems.append(f"solidworks/{part_id}: native revolve missing after reopen")
        problems.extend(f"{part_id}/{key}: measurement differs" for key, row in rows.items()
                        if key != "fusion_features" and _failed(row))
        rows["holes"] = []
        for index, hole in enumerate(expected["holes"]):
            row = {key: _metric(value, {target: actual[index][key] for target, actual in observed_holes.items()
                                       if index in actual}) for key, value in hole.items()}
            if any(_failed(metric) for metric in row.values()):
                problems.append(f"{part_id}/holes/{index}: measurement differs")
            rows["holes"].append(row)
        metrics[part_id] = rows

    status = "failed" if problems else "not_verified" if missing else "passed"
    return {"status": status, "passed": status == "passed", "frame": "part-local XY with extrusion along +Z",
            "hosts": hosts, "parts": metrics, "missing_native_readback": missing, "problems": problems}
