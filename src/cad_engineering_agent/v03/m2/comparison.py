"""Compare the shape measurements available on both reopened desktop models."""
from math import isfinite

from ..errors import ContractError
from .native import HOSTS


def _available(result, operation, key):
    measured = result["checks"].get(operation, {})
    if measured.get("status") != "pass":
        return None
    return measured.get(key)


def _metric(first, second, tolerance):
    if first is None or second is None:
        return {"status": "not_verified", "fusion": first, "solidworks": second, "tolerance": tolerance}
    if not isinstance(first, list):
        first, second = [first], [second]
    try:
        delta = [abs(a - b) for a, b in zip(first, second, strict=True)]
    except (ValueError, TypeError) as exc:
        raise ContractError("measurement_incompatible", "/native", "incompatible desktop measurement") from exc
    if not delta or not all(isfinite(number) for number in delta):
        raise ContractError("measurement_incompatible", "/native", "nonfinite desktop measurement")
    maximum = max(delta)
    return {"status": "pass" if maximum <= tolerance else "fail", "fusion": first, "solidworks": second,
            "max_abs_difference": maximum, "tolerance": tolerance}


def compare_native(queue, run_id):
    status = queue.verify(run_id)
    if set(status["targets"]) != set(HOSTS):
        raise ContractError("missing_host", "/targets", "comparison requires both host targets")
    receipts = []
    for host in HOSTS:
        if status["targets"][host]["status"] == "pending":
            raise ContractError("missing_host", "/targets", host)
        receipts.append(queue.collect(run_id, host))
    fusion, solidworks = receipts
    bounds = _available(fusion, "native_solid", "bounds_mm")
    spans = [upper - lower for lower, upper in zip(bounds[:3], bounds[3:], strict=True)] if bounds else None
    metrics = {
        "solid_extent_mm": _metric(spans, _available(solidworks, "native_solid", "extent_mm"), 0.0001),
        "surface_patch_area_mm2": _metric(_available(fusion, "surface_patch", "area_mm2"),
                                          _available(solidworks, "surface_patch", "area_mm2"), 0.001),
    }
    mesh = {
        "fusion": fusion["checks"].get("mesh_body"),
        "solidworks": solidworks["checks"].get("mesh_body"),
        "qualification": "Host-specific comparison to signed input. Facet counts and sampling scopes can differ.",
    }
    if any(item["status"] == "fail" for item in metrics.values()):
        outcome = "failed"
    elif any(item["status"] != "pass" for item in metrics.values()) or status["g3"] != "verified":
        outcome = "partial"
    else:
        outcome = "ok"
    return {"status": outcome, "verification": status, "metrics": metrics, "mesh": mesh,
            "step_scope": "Native solid subset preserved for each host."}
