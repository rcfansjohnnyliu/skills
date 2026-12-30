"""M2 capability scopes with desktop status bound to the selected receipts."""
from pathlib import Path

from ..capabilities import registry
from .native import HOSTS, OPERATIONS, validate_receipt


_SCOPES = {
    "fusion": {
        "native_solid": "Named parametric prism.",
        "mesh_body": "Millimetre STL imported as a MeshBody.",
        "graphics_body": "Live CustomGraphics overlay. F3D persistence measured separately.",
        "native_surface": "Open native planar sheet.",
        "surface_patch": "Rectangular plane patch converted to a native sheet.",
        "hybrid_assembly": "Named parametric component and local mesh represented as separate occurrences.",
        "step_export": "Host STEP export; scope from desktop receipt.",
    },
    "solidworks": {
        "native_solid": "Named parametric prism.",
        "mesh_body": "Millimetre STL imported as Mesh BREP.",
        "graphics_body": "Separate Graphics Body import; facets checked after saving and reopening.",
        "native_surface": "Open native planar sheet.",
        "surface_patch": "Rectangular plane patch converted to a native sheet.",
        "hybrid_assembly": "Saved SLDASM with native solid and analytical Mesh BREP references.",
        "step_export": "STEP export of the reopened native solid.",
    },
}


def capability_report(jobs=()):
    records = registry()
    receipts = {host: [] for host in HOSTS}
    for job in jobs:
        path = Path(job).resolve(strict=True)
        result = validate_receipt(path)
        receipts[result["target"]].append((str(path.parent / "result.json"), result))
    for host in HOSTS:
        for operation in OPERATIONS:
            row = records[host][operation]
            observed = []
            for path, result in receipts[host]:
                check = result["checks"].get(operation)
                observed.append({"receipt": path, "attempt_id": result["attempt_id"], "host_version": result["host_version"],
                                 "status": check["status"] if check else "not_verified",
                                 "detail": check["detail"] if check else result.get("detail", "no desktop observation")})
            row["m2"] = {"adapter_implemented": True, "scope": _SCOPES[host][operation],
                         "desktop_verified": any(item["status"] == "pass" for item in observed), "observations": observed}
            if host == "fusion" and operation == "graphics_body":
                row["m2"]["live_after_reopen_verified"] = any(
                    result["checks"].get(operation, {}).get("live_after_reopen", {}).get("entity_count", 0) > 0
                    and result["readback"] == "reopened_native"
                    for _, result in receipts[host]
                )
    return records
