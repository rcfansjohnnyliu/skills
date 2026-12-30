"""Semantic, provenance and topology validation beyond JSON Schema."""
from math import hypot, isfinite, sqrt

from .. import mds as legacy_mds
from .bundles import asset_file
from .errors import ContractError
from .frames import EPSILON, FrameGraph, Transform
from .parameters import dependency_order, evaluate


ENTITY_KINDS = frozenset(("native_solid", "native_surface", "mesh_body", "graphics_body", "surface_patch"))
ANALYTIC_KINDS = ENTITY_KINDS - {"graphics_body"}
EVIDENCE = ("evidence_reference",)
UNCERTAINTY = ("parameter_uncertainty",)
FRAMES = ("coordinate_frame",)
SUBJECTS = ("part", "parameter", "feature", "hybrid_geometry", "native_solid", "native_surface",
            "mesh_body", "surface_patch", "coordinate_frame", "camera_model")


def frame_graph(context):
    choices = {}
    for owner, index in context.indexes.items():
        for key, (kind, f) in index.nodes.items():
            if kind != "coordinate_frame":
                continue
            scale = f["scale_state"]
            if f["length_unit"] != ("mm" if scale == "metric" else "relative"):
                raise ContractError("incompatible_scale", "/records", key)
            parent = context.resolve(f["parent_ref"], FRAMES, owner=owner, whole=True)[0] if "parent_ref" in f else None
            choices[owner, key] = (parent, scale, Transform(f["rotation_parent_from_child"], f["translation_parent_from_child"]))
    return FrameGraph(choices)


def _unit_vector(values, name):
    if abs(hypot(*values) - 1) > EPSILON:
        raise ContractError("invalid_direction", "/records", name)


def _covariance(matrix, count):
    """Check PSD after normalizing variances to a unit-scale correlation matrix."""
    if len(matrix) != count or any(len(row) != count for row in matrix):
        raise ContractError("dimension_mismatch", "/records/values/matrix", "covariance dimensions")
    if any(matrix[i][i] < 0 for i in range(count)):
        raise ContractError("invalid_covariance", "/records/values/matrix", "negative variance")
    scales = [sqrt(matrix[i][i]) for i in range(count)]
    normalized = [[0.0] * count for _ in scales]
    for i in range(count):
        for j in range(count):
            if not scales[i] or not scales[j]:
                if matrix[i][j] != 0:
                    raise ContractError("invalid_covariance", "/records/values/matrix", "nonzero covariance at zero variance")
                continue
            # Divide in two steps to avoid underflow of tiny variance products.
            value = (matrix[i][j] / scales[i]) / scales[j]
            if abs(value) > 1 + EPSILON:
                raise ContractError("invalid_covariance", "/records/values/matrix", "covariance exceeds variance bound")
            normalized[i][j] = value
    for i in range(count):
        for j in range(i):
            if abs(normalized[i][j] - normalized[j][i]) > EPSILON:
                raise ContractError("invalid_covariance", "/records/values/matrix", "covariance must be symmetric")
    for i in range(count):
        pivot = normalized[i][i]
        if pivot < -EPSILON or (pivot <= EPSILON and any(abs(normalized[i][j]) > EPSILON for j in range(i+1, count))):
            raise ContractError("invalid_covariance", "/records/values/matrix", "covariance is not positive semidefinite")
        if pivot > EPSILON:
            for j in range(i+1, count):
                for k in range(i+1, count):
                    normalized[j][k] -= normalized[j][i] * normalized[i][k] / pivot


def _uncertainty(record, resolve):
    units = record["component_units"]
    subjects = [resolve(ref, SUBJECTS) for ref in record["subject_refs"]]
    count = len(units)
    if len(subjects) != count or ("estimate" in record and len(record["estimate"]) != count):
        raise ContractError("dimension_mismatch", "/records/component_units", record["id"])
    for (_, kind, _), ref, unit in zip(subjects, record["subject_refs"], units, strict=True):
        if kind == "parameter":
            base = {name: value for name, value in ref.items() if name != "pointer"}
            if unit != resolve(base, ("parameter",), whole=True)[2]["unit"]:
                raise ContractError("incompatible_unit", "/records/component_units", record["id"])
    representation = record["representation"]
    values = record.get("values")
    if representation in ("interval", "expanded_interval"):
        lower, upper = values["lower"], values["upper"]
        if len(lower) != count or len(upper) != count or any(a > b for a, b in zip(lower, upper)):
            raise ContractError("invalid_interval", "/records/values", record["id"])
    elif representation == "standard_deviation" and len(values["sigma"]) != count:
        raise ContractError("dimension_mismatch", "/records/values", record["id"])
    elif representation == "covariance":
        _covariance(values["matrix"], count)


def _hybrid(record, resolve, part_ids):
    identity = record["part_id"]
    if part_ids is not None and identity not in part_ids:
        raise ContractError("unresolved_reference", "/records/part_id", identity)
    representations = {}
    for item in record["representations"]:
        key, kind, target = resolve(item["ref"], ENTITY_KINDS, whole=True)
        role = item["role"]
        if key in representations:
            raise ContractError("duplicate_id", "/records/representations", key[1])
        if (role == "display") != (kind == "graphics_body"):
            raise ContractError("display_is_not_geometry", "/records/representations", key[1])
        if target.get("part_id", identity) != identity:
            raise ContractError("part_scope_mismatch", "/records/representations", key[1])
        representations[key] = role
    if sum(role == "primary_analysis" for role in representations.values()) > 1:
        raise ContractError("ambiguous_hybrid", "/records/representations", record["id"])
    for field, kinds, roles in (
        ("active_analysis_ref", ANALYTIC_KINDS, {"primary_analysis", "candidate"}),
        ("selected_native_solid_ref", ("native_solid",), {"primary_analysis", "candidate", "reference"}),
    ):
        if field in record and representations.get(resolve(record[field], kinds, whole=True)[0]) not in roles:
            raise ContractError("hybrid_selection_invalid", f"/records/{field}", record["id"])


def _native(record, index):
    asset = index.asset(record["asset_ref"], ("native",))
    suffixes = (".f3d",) if record["host"]["product"] == "fusion" else (".sldprt", ".sldasm")
    if not asset["relative_path"].casefold().endswith(suffixes):
        raise ContractError("native_asset_mismatch", "/records/asset_ref", record["id"])
    if "readback_ref" not in record:
        return
    report_asset = index.asset(record["readback_ref"], ("readback",))
    if record.get("verification_state") != "reopened_verified":
        return
    from .contracts import parse
    report = parse(asset_file(index.root, report_asset).read_text(encoding="utf-8"))
    mapping = report.get("artifact_sha256")
    readings = report.get("parts")
    scope = record["entity_locator"]["document_scope"]
    measured = readings.get(scope) if isinstance(readings, dict) else None
    attempt = report.get("attempt_id")
    digest = report.get("mds_sha256")
    if (report.get("readback") != "reopened_native" or report.get("target") != record["host"]["product"]
        or report.get("host_version") != record["host"]["release"] or not isinstance(attempt, str) or not attempt
        or not isinstance(digest, str) or len(digest) != 64 or any(c not in "0123456789abcdef" for c in digest)
        or not isinstance(mapping, dict) or list(mapping.values()).count(asset["sha256"]) != 1
        or not isinstance(measured, dict) or type(measured.get("solid_count")) is not int or measured["solid_count"] < 1
        or "error" in report):
        raise ContractError("unverified_native_readback", "/records/readback_ref", record["id"])
    lineage = index.document.get("lineage", {})
    if lineage.get("source_version") == "0.1" and digest != lineage["source_digest"]:
        raise ContractError("digest_mismatch", "/records/readback_ref", record["id"])
    if record["host"]["product"] == "solidworks":
        part_files = sorted(name for name in mapping if name.casefold().endswith(".sldprt"))
        bound = report.get("part_artifacts", {})
        linked = bound.get(scope) if isinstance(bound, dict) else None
        if not linked:
            part_ids = [p["id"] for p in lineage.get("source_mds", {}).get("parts", [])]
            if len(part_ids) == len(part_files) and scope in part_ids:
                linked = part_files[part_ids.index(scope)]
            elif len(part_files) == len(readings) == 1:
                linked = part_files[0]
        if not isinstance(linked, str) or linked not in part_files or mapping[linked] != asset["sha256"]:
            raise ContractError("unverified_native_readback", "/records/readback_ref", "part file is not bound to scope")


def _surface(record, resolve, frame):
    kind, parameters, domain = record["model_kind"], record["parameters"], record["domain"]
    if kind == "plane":
        _unit_vector(parameters["normal"], record["id"])
    elif kind in ("cylinder", "cone"):
        _unit_vector(parameters["axis_direction"], record["id"])
        low, high = parameters["axial_interval"]
        if low >= high:
            raise ContractError("invalid_interval", "/records/parameters", record["id"])
    if "mesh_ref" in domain:
        _, _, mesh = resolve(domain["mesh_ref"], ("mesh_body",), whole=True)
        _face_indices(mesh, domain.get("face_indices", []))
    elif kind == "sampled" or "face_indices" in domain:
        raise ContractError("missing_topology_asset", "/records/domain", record["id"])
    if record["fit"]["residuals"]["unit"] != frame["length_unit"]:
        raise ContractError("incompatible_unit", "/records/fit/residuals", record["id"])


def _face_indices(mesh, indices):
    count = mesh["topology"].get("face_count")
    if indices and (count is None or any(index >= count for index in indices)):
        raise ContractError("invalid_topology_ref", "/records/domain/face_indices", mesh["id"])


def _validate_record(record, index, context, part_ids):
    def resolve(ref, kinds=None, *, whole=False):
        return context.resolve(ref, kinds, owner=index.key, whole=whole)

    for field, kinds in (("evidence_refs", EVIDENCE), ("uncertainty_refs", UNCERTAINTY),
                         ("supporting_refs", EVIDENCE), ("opposing_refs", EVIDENCE)):
        for ref in record.get(field, ()):
            resolve(ref, kinds, whole=True)
    if "confidence_ref" in record:
        resolve(record["confidence_ref"], ("geometry_confidence",), whole=True)
    kind = record["kind"]
    if "part_id" in record and part_ids is not None and record["part_id"] not in part_ids:
        raise ContractError("unresolved_reference", "/records/part_id", record["part_id"])
    frame = resolve(record["frame_ref"], FRAMES, whole=True)[2] if "frame_ref" in record else None
    for ref in record.get("derived_from_refs", ()):
        resolve(ref, EVIDENCE if kind == "evidence_reference" else
                (*ANALYTIC_KINDS, "evidence_reference"), whole=True)
    if kind == "hybrid_geometry":
        _hybrid(record, resolve, part_ids)
    elif kind in ("native_solid", "native_surface"):
        _native(record, index)
        if frame["scale_state"] != "metric":
            raise ContractError("missing_scale", "/records/frame_ref", record["id"])
    elif kind == "mesh_body":
        index.asset(record["asset_ref"], ("mesh",))
        if (record["vertex_unit"] == "relative") != (frame["scale_state"] == "relative"):
            raise ContractError("incompatible_scale", "/records/vertex_unit", record["id"])
        if "analysis_report_ref" in record:
            index.asset(record["analysis_report_ref"], ("report",))
    elif kind == "graphics_body":
        index.asset(record["asset_ref"], ("graphics",))
        for ref in record["rendered_from_refs"]:
            resolve(ref, ANALYTIC_KINDS, whole=True)
        if "view_ref" in record:
            resolve(record["view_ref"], ("camera_model", "coordinate_frame"), whole=True)
    elif kind == "surface_patch":
        _surface(record, resolve, frame)
    elif kind == "camera_model":
        image = index.asset(record["image_asset_ref"], ("source", "derived", "calibration"))
        if not image["media_type"].startswith("image/"):
            raise ContractError("asset_role_mismatch", "/records/image_asset_ref", image["id"])
        if "camera_frame_ref" in record:
            _, _, optical = resolve(record["camera_frame_ref"], FRAMES, whole=True)
            if optical["axes_convention"] != "camera_optical":
                raise ContractError("invalid_camera_frame", "/records/camera_frame_ref", optical["id"])
        if "calibration_ref" in record:
            resolve(record["calibration_ref"], EVIDENCE, whole=True)
        if "pixel_transform_raw_to_observed" in record:
            a, b, c = record["pixel_transform_raw_to_observed"]
            det = a[0]*(b[1]*c[2]-b[2]*c[1]) - a[1]*(b[0]*c[2]-b[2]*c[0]) + a[2]*(b[0]*c[1]-b[1]*c[0])
            if not isfinite(det) or not det:
                raise ContractError("invalid_transform", "/records/pixel_transform_raw_to_observed", record["id"])
    elif kind == "geometry_confidence":
        resolve(record["subject_ref"], SUBJECTS)
        if record["assessment"] == "supported" and not record["supporting_refs"]:
            raise ContractError("missing_evidence", "/records/supporting_refs", record["id"])
        if "calibrated_score" in record:
            index.asset(record["calibrated_score"]["calibration_dataset_ref"], ("calibration",))
    elif kind == "evidence_reference":
        _evidence(record, index, resolve)
    elif kind == "parameter_uncertainty":
        _uncertainty(record, resolve)


def _evidence(record, index, resolve):
    asset = None
    if "asset_ref" in record:
        asset = index.asset(record["asset_ref"], ("source", "readback", "calibration", "native", "mesh", "derived"))
    locator = record["locator"]
    kind = locator["kind"]
    if kind == "image_region":
        image = index.asset(locator["image_ref"], ("source", "derived", "calibration"))
        if not image["media_type"].startswith("image/"):
            raise ContractError("asset_role_mismatch", "/records/locator/image_ref", image["id"])
        x0, y0, x1, y1 = locator["pixels"]
        if min(x0,y0) < 0 or x0 > x1 or y0 > y1:
            raise ContractError("invalid_image_region", "/records/locator/pixels", record["id"])
    elif kind == "mesh_selection":
        resolve(locator["mesh_ref"], ("mesh_body",), whole=True)
        index.asset(locator["indices_ref"], ("derived", "report"))
    elif kind == "native_entity" and not any(
        item["role"] == "native" and item["sha256"] == locator["artifact_sha256"]
        for item in index.assets.values()
    ):
        raise ContractError("unresolved_reference", "/records/locator/artifact_sha256", record["id"])
    if asset is not None and kind == "image_region" and asset["id"] != locator["image_ref"]["asset_id"]:
        raise ContractError("asset_scope_mismatch", "/records/locator/image_ref", record["id"])
    for claim in record["claims"]:
        scope = claim["scope"]
        if ("product_id" in scope) != ("product_version" in scope):
            raise ContractError("incomplete_product_scope", "/records/claims/scope", record["id"])
        _, subject_kind, subject = resolve(claim["subject_ref"], SUBJECTS)
        if "pointer" not in claim["subject_ref"] and "part_id" in scope:
            part_id = subject["id"] if subject_kind == "part" else subject.get("part_id")
            if part_id is not None and scope["part_id"] != part_id:
                raise ContractError("part_scope_mismatch", "/records/claims/scope", record["id"])
    for ref in record["derived_from_refs"]:
        _, _, source = resolve(ref, EVIDENCE, whole=True)
        if source["independence_group"] != record["independence_group"]:
            raise ContractError("independence_mismatch", "/records/independence_group", record["id"])


def validate_model(index, context, global_frames):
    model = index.document.get("model")
    if model is None:
        return
    owner = index.key
    parts = {p["id"]: p for p in model["parts"]}
    parameters = {p["id"]: p for p in model["parameters"]}
    for part in parts.values():
        context.resolve(part["frame_ref"], FRAMES, owner=owner, whole=True)
        if "geometry_ref" in part:
            geometry_key, _, geometry = context.resolve(part["geometry_ref"], ("hybrid_geometry",), owner=owner, whole=True)
            if geometry["part_id"] != part["id"]:
                raise ContractError("part_scope_mismatch", "/model/parts", part["id"])
            placement = context.resolve(part["frame_ref"], FRAMES, owner=owner, whole=True)[0]
            for item in geometry["representations"]:
                body_key, kind, body = context.resolve(item["ref"], ENTITY_KINDS, owner=geometry_key[0], whole=True)
                if kind in ANALYTIC_KINDS:
                    body_frame = context.resolve(body["frame_ref"], FRAMES, owner=body_key[0], whole=True)[0]
                    global_frames.between(body_frame, placement)
    for occurrence in model["occurrences"]:
        if occurrence["part_id"] not in parts:
            raise ContractError("unresolved_reference", "/model/occurrences", occurrence["part_id"])
        frame_key = context.resolve(occurrence["frame_ref"], FRAMES, owner=owner, whole=True)[0]
        global_frames.to_global(frame_key, metric=True)
    for parameter in parameters.values():
        if parameter["part_id"] not in parts:
            raise ContractError("unresolved_reference", "/model/parameters", parameter["part_id"])
        for field, kinds in (("evidence_refs", EVIDENCE), ("uncertainty_refs", UNCERTAINTY)):
            for ref in parameter[field]:
                source_key, _, source = context.resolve(ref, kinds, owner=owner, whole=True)
                subjects = source["subject_refs"] if field == "uncertainty_refs" else [
                    claim["subject_ref"] for claim in source["claims"]
                ]
                if not any(context.resolve(item, owner=source_key[0])[0] == (owner, parameter["id"]) for item in subjects):
                    raise ContractError("subject_mismatch", f"/model/parameters/{field}", parameter["id"])
    evaluate(model["parameters"])
    dependency_order({f["id"]: f["depends_on"] for f in model["features"]}, "/model/features")
    for feature in model["features"]:
        if feature["part_id"] not in parts or any(
            name not in parameters or parameters[name]["part_id"] != feature["part_id"]
            for name in feature["parameter_ids"]
        ):
            raise ContractError("part_scope_mismatch", "/model/features", feature["id"])
    for conflict in model["evidence_conflicts"]:
        target = context.resolve(conflict["parameter_ref"], ("parameter",), owner=owner, whole=True)[0]
        cited = [context.resolve(ref, EVIDENCE, owner=owner, whole=True) for ref in conflict["evidence_refs"]]
        if len({key for key,_,_ in cited}) < 2:
            raise ContractError("invalid_conflict", "/model/evidence_conflicts", conflict["id"])
        scoped = []
        for key, _, source in cited:
            claims = [c["scope"] for c in source["claims"] if c["relation"] != "context" and
                      context.resolve(c["subject_ref"], owner=key[0])[0] == target]
            if not claims:
                raise ContractError("invalid_conflict", "/model/evidence_conflicts", "evidence must address this parameter")
            if all("product_id" in scope for scope in claims):
                scoped.append({(scope["product_id"], scope["product_version"]) for scope in claims})
        if scoped and not set.intersection(*scoped):
            raise ContractError("invalid_conflict", "/model/evidence_conflicts", "product scopes do not overlap")


def validate_context(context):
    frames = frame_graph(context)
    groups_by_digest = {}
    for index in context.indexes.values():
        model = index.document.get("model")
        lineage = index.document.get("lineage", {})
        if lineage.get("source_version") == "0.1" and "source_mds" in lineage:
            try:
                actual = legacy_mds.digest(legacy_mds.validate(lineage["source_mds"]))
            except ValueError as exc:
                raise ContractError("legacy_dialect_unresolved", "/lineage/source_mds", str(exc)) from exc
            if actual != lineage["source_digest"]:
                raise ContractError("digest_mismatch", "/lineage/source_digest", actual)
        part_ids = {p["id"] for p in model["parts"]} if model is not None else None
        for record in index.document["records"]:
            _validate_record(record, index, context, part_ids)
            if record["kind"] == "evidence_reference" and "asset_ref" in record:
                digest = index.asset(record["asset_ref"])["sha256"]
                group = record["independence_group"]
                if groups_by_digest.setdefault(digest, group) != group:
                    raise ContractError("independence_mismatch", "/records/independence_group", record["id"])
        groups = {item["id"]: [ref["id"] for ref in item["derived_from_refs"] if "bundle_sha256" not in ref]
                  for item in index.document["records"] if item["kind"] == "evidence_reference"}
        dependency_order(groups, "/records/derived_from_refs")
        if "environment_ref" in index.document["producer"]:
            index.asset(index.document["producer"]["environment_ref"], ("report",))
        if index.document["kind"] == "module_result":
            index.asset(index.document["validation_ref"], ("report",))
            for diagnostic in index.document["diagnostics"]:
                if "ref" in diagnostic:
                    context.resolve(diagnostic["ref"], owner=index.key)
        validate_model(index, context, frames)
    return frames
