"""Preserve a three-source reconstruction candidate with explicit spatial status."""
from pathlib import Path

from ..bundles import BundleInput
from ..contracts import bundle_digest, parse, validate_bundle
from ..engine import GeometryEngine
from ..errors import ContractError
from ..evidence import EvidenceManager
from ..migrations import new_revision
from .module import MODULES, validate_result, write_once


def _pin(ref, digest):
    return {"bundle_sha256": digest, **ref}


def join_candidates(manifests, output, *, dependencies=None):
    """Assemble compatible candidates and retain image or metrology uncertainty."""
    output = Path(output).resolve()
    stored = dict(dependencies or {})
    documents = {}
    for file in manifests:
        path = Path(file).resolve(strict=True)
        document = parse(path.read_text(encoding="utf-8"))
        digest = bundle_digest(document)
        if document.get("module") in documents:
            raise ContractError("duplicate_module", "/module", document["module"])
        documents[document.get("module")] = (document, path.parent, digest)
        stored[digest] = BundleInput(document, path.parent)
    if set(documents) != set(MODULES):
        raise ContractError("missing_module", "/module", "one result from each track is required")
    for document, root, _ in documents.values():
        validate_result(document, root, dependencies=stored)
        if document["status"] in ("blocked", "failed"):
            raise ContractError("module_unavailable", "/module", document["module"])
    scopes = [document["output"].get("m2_scope") for document, _, _ in documents.values()]
    if not all(isinstance(scope, str) and scope.strip() for scope in scopes) or len({s.casefold() for s in scopes}) != 1:
        raise ContractError("scope_mismatch", "/output/m2_scope", "result scopes differ or are unspecified")
    mesh, _, mesh_digest = documents["mesh"]
    image, _, image_digest = documents["image"]
    research, _, research_digest = documents["research"]
    mesh_refs = mesh["output"]["derived_mesh_refs"] or mesh["output"]["input_mesh_refs"]
    if not mesh_refs:
        raise ContractError("geometry_required", "/output", "no analytic scan mesh is available")
    mesh_ref = _pin(mesh_refs[0], mesh_digest)
    engine = GeometryEngine(mesh, root=documents["mesh"][1], dependencies=stored)
    body = engine.entity(mesh_refs[0])
    frame_ref = _pin(body["frame_ref"], mesh_digest)
    part_id = body.get("part_id", "m2-part")
    # Only combine patches whose placements are already comparable inside Track B's frame tree.
    representations = [{"ref": mesh_ref, "role": "primary_analysis"}]
    for ref in mesh["output"]["surface_patch_refs"]:
        patch = engine.entity(ref)
        if patch.get("part_id", part_id) != part_id:
            continue
        try:
            engine.transform(patch["frame_ref"], body["frame_ref"])
        except ContractError as exc:
            if exc.code != "disconnected_frames":
                raise
            continue
        representations.append({"ref": _pin(ref, mesh_digest), "role": "candidate"})
    revision = new_revision(scopes[0], "m2-joint-" + mesh_digest[:16])
    revision["dependencies"] = sorted(digest for _, _, digest in documents.values())
    revision["model"]["parts"].append({"id": part_id, "frame_ref": frame_ref, "geometry_ref": {"id": "m2-geometry"}})
    revision["records"].append({"id": "m2-geometry", "kind": "hybrid_geometry", "part_id": part_id,
                                "coverage_state": "partial", "representations": representations,
                                "active_analysis_ref": mesh_ref})
    evidence = [_pin(ref, research_digest) for ref in research["output"]["claim_refs"]]
    revision["records"].append({"id": "m2-provisional", "kind": "geometry_confidence", "assessment": "provisional",
                                "subject_ref": {"id": part_id}, "supporting_refs": evidence, "opposing_refs": [],
                                "coverage": {"observed_regions": ["analysis mesh and eligible fitted patches"],
                                             "unobserved_regions": ["cross-sensor registration", "editable dimensions"]},
                                "method": {"id": "common-scope-and-frame", "version": "1"},
                                "reasons": ["Product scope aligns. The relation between camera and scan frames remains unverified."]})
    manager = EvidenceManager(revision, output, dependencies=stored)
    output.mkdir(parents=True, exist_ok=True)
    report_file = output / "joint-report.json"
    report = {"status": "partial", "scope": scopes[0], "research_bundle": research_digest,
              "mesh_bundle": mesh_digest, "image_bundle": image_digest, "scan_geometry": mesh_ref,
              "camera_refs": [_pin(ref, image_digest) for ref in image["output"]["camera_model_refs"]],
              "image_scale_state": image["output"]["scale_state"], "scan_unit": body["vertex_unit"],
              "spatial_registration": "not_verified", "metric_dimensions_selected": 0,
              "next_gate": "G1 scope and scale review", "fit_patch_count": len(representations) - 1}
    write_once(report_file, report)
    manager.register_asset(report_file, media_type="application/json", role="report")
    sealed = manager.seal()
    validate_bundle(sealed, root=output, dependencies=stored)
    write_once(output / "manifest.json", sealed)
    return {"bundle_sha256": sealed["bundle_sha256"], **report}
