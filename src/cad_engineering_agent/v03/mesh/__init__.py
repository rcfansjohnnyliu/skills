"""M2 local mesh analysis with topology, evidence, and bounded surface candidates."""

import math


def _number(options, key, default, *, upper=None, zero=False):
    result = options.get(key, default)
    if type(result) not in (int, float) or not math.isfinite(result) or result < 0 or (not zero and result == 0):
        raise ValueError(f"{key} requires a {'nonnegative' if zero else 'positive'} finite value")
    if upper is not None and result > upper:
        raise ValueError(f"{key} must not exceed {upper}")
    return float(result)


def _reference(identifier):
    return {"id": identifier}


def _topology_fields(report):
    return {key: report[key] for key in ("component_count", "watertight", "orientable", "self_intersection", "face_count")}


def _frame(identifier, unit, evidence, *, parent=None, rotation=None, origin=None):
    record = {"id": identifier, "kind": "coordinate_frame", "axes_convention": "right_handed_xyz", "length_unit": unit,
              "rotation_parent_from_child": rotation or [[1, 0, 0], [0, 1, 0], [0, 0, 1]],
              "translation_parent_from_child": origin or [0, 0, 0], "scale_state": "relative" if unit == "relative" else "metric",
              "evidence_refs": [evidence], "uncertainty_refs": []}
    if parent:
        record["parent_ref"] = parent
    return record


def _entity_parameters(patch):
    source = patch.parameters
    if patch.kind == "plane":
        return {"point": source["origin"], "normal": source["normal"]}
    if patch.kind == "cylinder":
        return {"axis_point": source["axis_origin"], "axis_direction": source["axis_direction"],
                "axial_interval": source["axial_bounds"], "radius": source["radius"]}
    # The frozen sampled Surface Patch schema reserves an empty parameters object.
    # The mesh analysis asset records the exact payload reference instead.
    return {}


def _one(request, context, ref, ordinal, options, *, unit, tolerance, weld, minimum, limit, max_faces):
    from pathlib import Path

    import numpy as np
    import open3d as o3d
    import scipy

    from .analytic import _normal, fit_analytic
    from .spline import fit_spline
    from .topology import UNITS, load_mesh, repair, topology, write_ply

    tag = f"mesh-{ordinal}"
    input_record = context.input_asset(ref)
    source = context.input_path(ref)
    raw, digest = load_mesh(source)
    if digest != input_record["sha256"]:
        raise ValueError("Input mesh does not match the request fingerprint")
    if len(raw.triangles) > max_faces:
        raise ValueError(f"Input exceeds triangle budget ({max_faces}); separate observed regions first")
    input_unit = options.get("declared_units", "relative")
    metadata = options.get("sources", {}).get(input_record["id"], {})
    origin_kind = metadata.get("origin_kind", "unknown")
    if origin_kind not in ("unknown", "scan", "cad_export", "derived"):
        raise ValueError("Mesh source origin_kind is invalid")
    locator = {"kind": "legacy_note", "text": str(Path(input_record["relative_path"]).as_posix())}
    if metadata.get("url"):
        locator = {"kind": "url_locator", "uri": metadata["url"]}
    evidence = context.register_source(f"{tag}-observation", source_kind="mesh_observation",
                                       source_key=metadata.get("source_key", f"sha256:{digest}"), locator=locator,
                                       path=source, media_type=input_record["media_type"],
                                       source_revision=metadata.get("revision"))
    source_frame = context.add_record(_frame(f"{tag}-source-frame", unit, evidence))
    raw_topology = topology(raw)
    scaled = o3d.geometry.TriangleMesh(raw)
    scaled.scale(UNITS[input_unit], center=[0, 0, 0])
    working, lineage = repair(scaled, merge_epsilon=weld, error_limit=tolerance / 4)
    conditioned_topology = topology(working)
    vertices = np.asarray(working.vertices)
    faces = np.asarray(working.triangles)
    raw_ref = _reference(f"{tag}-raw")
    work_ref = _reference(f"{tag}-conditioned")
    raw_asset = context.add_asset(source, media_type=input_record["media_type"], role="mesh")
    conditioned_file = context.root / f"{tag}-conditioned.ply"
    write_ply(conditioned_file, working)
    conditioned_asset = context.add_asset(conditioned_file, media_type="application/ply", role="mesh")

    center = vertices.mean(axis=0)
    _, eigenvalues, vectors = np.linalg.svd(vertices - center, full_matrices=False)
    x, y = map(_normal, vectors[:2])
    axes = np.stack((x, y, np.cross(x, y)), axis=1)
    pca_frame = context.add_record(_frame(f"{tag}-pca-candidate", unit, evidence, parent=source_frame,
                                          rotation=axes.tolist(), origin=center.tolist()))
    patches, remaining, areas = fit_analytic(vertices, faces, tolerance=tolerance, min_area_fraction=minimum,
                                             max_patches=limit, seed=request.get("seed", 0) + ordinal)
    rng = np.random.default_rng(request.get("seed", 0) + ordinal)
    if options.get("fit_spline", True) and len(remaining):
        dominant_analytic = max((areas[p.indices].sum() for p in patches), default=0) / areas.sum()
        whole = fit_spline(vertices, faces, np.arange(len(faces)), tolerance=tolerance, rng=rng) if dominant_analytic < 0.70 else None
        candidate = whole or fit_spline(vertices, faces, remaining, tolerance=tolerance, rng=rng)
        if candidate is not None:
            patches = [candidate] if whole else [*patches, candidate]
            remaining = np.empty(0, dtype=int)

    diagnostics = []
    if unit == "relative":
        diagnostics.append("Scale is undeclared. Geometry and tolerances are in relative coordinates.")
    if not conditioned_topology["watertight"]:
        diagnostics.append("Boundary or invalid topology prevents a closed-solid inference. Open regions were retained.")
    if len(remaining):
        diagnostics.append("Some observed faces did not meet the configured surface-fit bound.")
    if lineage["weld"] == "tolerance_weld_rejected":
        diagnostics.append("Tolerance weld was rejected. The exact-cleanup branch was retained.")

    context.add_record({"id": raw_ref["id"], "kind": "mesh_body", "asset_ref": raw_asset, "format": source.suffix.lower()[1:],
                        "frame_ref": source_frame, "vertex_unit": input_unit, "topology": _topology_fields(raw_topology),
                        "origin_kind": origin_kind, "derived_from_refs": [evidence]})
    context.add_record({"id": work_ref["id"], "kind": "mesh_body", "asset_ref": conditioned_asset, "format": "ply",
                        "frame_ref": source_frame, "vertex_unit": unit, "topology": _topology_fields(conditioned_topology),
                        "origin_kind": "derived", "derived_from_refs": [raw_ref]})
    patch_refs, feature_refs, patch_reports = [], [], []
    total_area = areas.sum()
    complete_oriented = conditioned_topology["watertight"] and conditioned_topology["component_count"] == 1
    triangles = vertices[faces]
    oriented_volume = float(np.sum(triangles[:, 0] * np.cross(triangles[:, 1], triangles[:, 2])) / 6)
    for index, patch in enumerate(patches, 1):
        identifier = f"{tag}-patch-{index}"
        selected = patch.indices.tolist()
        spline_ref = None
        if patch.kind == "sampled":
            spline_ref = context.write_json(f"{identifier}-spline.json", patch.parameters, role="derived")
        patch_ref = context.add_record({
            "id": identifier, "kind": "surface_patch", "frame_ref": source_frame, "model_kind": patch.kind,
            "parameters": _entity_parameters(patch), "domain": {"description": "Observed supporting mesh triangles",
                                                                             "mesh_ref": work_ref, "face_indices": selected},
            "evidence_refs": [evidence], "uncertainty_refs": [],
            "fit": {"method": patch.method, "sample_count": len(selected) * 3,
                    "residuals": {"unit": unit, **{key: patch.residuals[key] for key in ("rms", "p95", "maximum")}}},
        })
        patch_refs.append(patch_ref)
        if patch.kind == "cylinder" and complete_oriented and oriented_volume:
            normals = np.cross(triangles[selected, 1] - triangles[selected, 0], triangles[selected, 2] - triangles[selected, 0])
            points = triangles[selected].mean(axis=1) - patch.parameters["axis_origin"]
            axis = np.asarray(patch.parameters["axis_direction"])
            radial = points - (points @ axis)[:, None] * axis
            signed = np.sum(normals * radial, axis=1) * np.sign(oriented_volume)
            if np.mean(signed < 0) >= 0.95:
                patch.parameters["hole_or_boss"] = "inward_cylindrical_wall_candidate"
            elif np.mean(signed > 0) >= 0.95:
                patch.parameters["hole_or_boss"] = "outward_cylindrical_wall_candidate"
        patch_report = {"patch_ref": patch_ref, "kind": patch.kind, "parameters": patch.parameters,
                        "residuals": patch.residuals, "area": float(areas[selected].sum()),
                        "coverage_fraction": float(areas[selected].sum() / total_area)}
        if spline_ref:
            patch_report["spline_payload_ref"] = spline_ref
        patch_reports.append(patch_report)
        if patch.kind in ("plane", "cylinder"):
            feature = {"patch_ref": patch_ref, "frame_ref": source_frame, "observations": [evidence],
                       "feature_kind": f"{patch.kind}_surface_candidate", "parameters": patch.parameters,
                       "qualification": "observed_patch_only", "scale_state": "metric" if unit == "mm" else "relative",
                       "through_hole_verified": False}
            feature_refs.append(context.write_json(f"{identifier}-candidate.json", feature, role="derived"))

    unobserved = []
    if not conditioned_topology["watertight"]:
        unobserved.append({"mesh_ref": work_ref, "kind": "outside_observed_open_boundary", "physical_extent": "unknown",
                           "boundary_edge_count": conditioned_topology["boundary_edge_count"]})
    if len(remaining):
        unobserved.append({"mesh_ref": work_ref, "kind": "observed_unmodeled_faces", "face_indices": remaining.tolist(),
                           "coverage_fraction": float(areas[remaining].sum() / total_area)})
    # Even a closed scan mesh cannot establish visibility of the physical object from triangle topology alone.
    hybrid = context.write_json(f"{tag}-hybrid.json", {"kind": "mesh_hybrid_description",
                                "part_scope": request["objective"]["part_scope"],
                                "representations": [{"ref": raw_ref, "role": "reference"},
                                                    {"ref": work_ref, "role": "primary_analysis"},
                                                    *({"ref": item, "role": "candidate"} for item in patch_refs)],
                                "active_analysis_ref": work_ref, "coverage_state": "partial" if unobserved else "unknown"},
                                role="derived")
    report = {"source": {"input_asset_id": input_record["id"], "sha256": digest, "unit": input_unit,
                         "origin_kind": origin_kind, "provenance": metadata},
              "versions": {"open3d": o3d.__version__, "numpy": np.__version__, "scipy": scipy.__version__},
              "source_topology": raw_topology, "conditioned_topology": conditioned_topology,
              "conditioning": lineage, "analysis_unit": unit, "tolerance": tolerance,
              "frame_candidate_singular_values": eigenvalues.tolist(), "frame_candidate_qualification": "PCA, not a physical datum",
              "patches": patch_reports, "unobserved_regions": unobserved,
              "observed_area": float(total_area), "unmodeled_observed_area": float(areas[remaining].sum()),
              "diagnostics": diagnostics, "hybrid_geometry_ref": hybrid}
    for diagnostic in diagnostics:
        context.diagnostic("mesh_analysis_limitation", diagnostic, ref=work_ref)
    return {"report": report, "raw": raw_ref, "derived": work_ref, "frame": [source_frame, pca_frame],
            "patches": patch_refs, "candidates": feature_refs, "hybrid": hybrid, "unknown": unobserved}


def run(request, context):
    options = request["options"]
    refs = options.get("mesh_refs", [row["id"] for row in request["input_assets"]])
    if not isinstance(refs, list) or not refs:
        raise ValueError("mesh_refs must identify one or more local input meshes")
    normalized = [context.input_asset(ref)["id"] for ref in refs]
    if len(normalized) != len(set(normalized)):
        raise ValueError("mesh_refs contains duplicate input assets")
    units = options.get("declared_units", "relative")
    if units not in ("mm", "cm", "m", "in", "relative"):
        raise ValueError("declared_units must be mm, cm, m, in or relative")
    policy = options.get("fit_policy", {})
    if not isinstance(policy, dict):
        raise ValueError("fit_policy must be an object")
    tolerance = _number(policy, "tolerance", 0.5 if units != "relative" else 0.001)
    repair_limits = policy.get("repair_limits", {})
    if not isinstance(repair_limits, dict):
        raise ValueError("repair_limits must be an object")
    weld = _number(repair_limits, "weld_epsilon", 0.0, upper=tolerance / 4, zero=True)
    minimum = _number(policy, "minimum_patch_area_fraction", 0.04, upper=1.0)
    limit = policy.get("max_patches", 6)
    if type(limit) is not int or not 1 <= limit <= 16:
        raise ValueError("max_patches must be an integer from 1 through 16")
    max_faces = int(_number(request["policy"]["budgets"], "max_faces", 100_000, upper=500_000))
    if not isinstance(options.get("sources", {}), dict) or type(options.get("fit_spline", True)) is not bool:
        raise ValueError("sources must be an object and fit_spline must be a boolean")
    unit = "relative" if units == "relative" else "mm"
    completed = [_one(request, context, ref, index, options, unit=unit, tolerance=tolerance, weld=weld,
                      minimum=minimum, limit=limit, max_faces=max_faces) for index, ref in enumerate(refs, 1)]
    unknown = [entry for item in completed for entry in item["unknown"]]
    report = context.write_json("mesh-analysis.json", {"meshes": [item["report"] for item in completed]})
    patch_refs = [entry for item in completed for entry in item["patches"]]
    frames = [entry for item in completed for entry in item["frame"]]
    feature_refs = [entry for item in completed for entry in item["candidates"]]
    description = context.write_json("geometry-description.json", {
        "geometry_refs": [item["hybrid"] for item in completed], "frame_refs": frames,
        "candidate_refs": feature_refs, "surface_patch_refs": patch_refs,
        "scale_state": "relative" if unit == "relative" else "metric",
        "unobserved_regions": unknown, "source": report,
    }, role="derived")
    context.finish({"mesh_analysis_ref": report, "input_mesh_refs": [item["raw"] for item in completed],
                    "derived_mesh_refs": [item["derived"] for item in completed], "frame_refs": frames,
                    "surface_patch_refs": patch_refs, "feature_candidate_refs": feature_refs,
                    "geometry_description_ref": description, "unobserved_regions": unknown},
                   status="partial" if unknown or unit == "relative" else "ok",
                   checks=[{"metric": "continuous_supported_patch_error", "status": "pass" if patch_refs else "not_verified",
                            "threshold": tolerance, "unit": unit},
                           {"metric": "source_observability", "status": "not_verified",
                            "detail": "Original scan coverage metadata does not prove physical completeness."}])
