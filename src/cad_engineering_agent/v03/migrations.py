"""Loss-aware migration from the frozen V0.2 dialect and exact old-host projection."""
from copy import deepcopy
from hashlib import sha256
import math

from .. import mds as legacy_mds
from . import SCHEMA_VERSION
from .contracts import bundle_digest, validate_bundle
from .errors import ContractError


MIGRATOR_VERSION = "v020-to-mds030/1"


def new_revision(name: str, revision_id: str, *, created_at=None) -> dict:
    return {
        "schema_version": SCHEMA_VERSION, "kind": "mds_revision", "revision_id": revision_id,
        "producer": {"name": "cad-engineering-agent-m1", "version": SCHEMA_VERSION, "created_at": created_at},
        "dependencies": [], "assets": [], "records": [],
        "model": {"name": name, "parts": [], "occurrences": [], "parameters": [], "features": [],
                  "evidence_conflicts": []},
    }


def frame_record(identifier, parent=None, *, translation=(0, 0, 0),
                 rotation=((1, 0, 0), (0, 1, 0), (0, 0, 1)), scale="metric", axes="right_handed_xyz"):
    frame = {
        "id": identifier, "kind": "coordinate_frame", "axes_convention": axes,
        "length_unit": "mm" if scale == "metric" else "relative", "scale_state": scale,
        "rotation_parent_from_child": [list(row) for row in rotation],
        "translation_parent_from_child": list(translation), "evidence_refs": [], "uncertainty_refs": [],
    }
    if parent is not None:
        frame["parent_ref"] = {"id": parent} if isinstance(parent, str) else deepcopy(parent)
    return frame


def _identifier(prefix, old):
    value = prefix + "-" + old
    if len(value) <= 64:
        return value
    return prefix + "-" + sha256(old.encode()).hexdigest()[:32]


def _driver_fields(part):
    """Yield stable local JSON Pointers for dimensional inputs, never derived intent."""
    def profile(data, path):
        for field in ("width", "depth", "diameter"):
            if field in data:
                yield f"{path}/{field}", data[field]
        for row, xy in enumerate(data.get("vertices", ())):
            for column, value in enumerate(xy):
                yield f"{path}/vertices/{row}/{column}", value

    def holes(data, path):
        for index, hole in enumerate(data):
            for field in ("diameter", "end_diameter"):
                if field in hole:
                    yield f"{path}/{index}/{field}", hole[field]
            for axis, coordinate in enumerate(hole["center"]):
                yield f"{path}/{index}/center/{axis}", coordinate

    yield "/height", part["height"]
    yield from profile(part["profile"], "/profile")
    yield from holes(part["holes"], "/holes")
    if "edge_finish" in part:
        yield "/edge_finish/size", part["edge_finish"]["size"]
    for index, section in enumerate(part.get("axial_features", ())):
        anchor = f"/axial_features/{index}"
        yield anchor + "/height", section["height"]
        yield from profile(section["profile"], anchor + "/profile")
        yield from holes(section["holes"], anchor + "/holes")


def migrate_legacy(document: dict, *, expected_sha256: str | None = None) -> dict:
    """Lift the audited 0.1 wire dialect without creating new evidence or geometry."""
    if not isinstance(document, dict) or document.get("schema_version") != "0.1":
        raise ContractError("unsupported_schema_version", "/schema_version", "V0.2 wire dialect is 0.1")
    try:
        legacy = legacy_mds.validate(document)
        fingerprint = legacy_mds.digest(legacy)
    except ValueError as exc:
        raise ContractError("legacy_dialect_unresolved", "/", str(exc)) from exc
    if expected_sha256 is not None and fingerprint != expected_sha256:
        raise ContractError("digest_mismatch", "/lineage/source_digest", fingerprint)
    revision = new_revision(legacy["name"], "migrated-" + fingerprint[:24])
    records, model = revision["records"], revision["model"]
    records.append(frame_record("legacy_world"))
    evidence_ids = [f"legacy_evidence_{index+1}" for index in range(len(legacy["evidence"]))]
    part_ids = {part["id"]: _identifier("part", part["id"]) for part in legacy["parts"]}
    for item, identifier in zip(legacy["evidence"], evidence_ids, strict=True):
        records.append({
            "id": identifier, "kind": "evidence_reference", "source_kind": "legacy", "source_key": item["source"],
            "availability": "locator_only", "locator": {"kind": "legacy_note", "text": item["note"]},
            "independence_group": "legacy-" + sha256(item["source"].encode()).hexdigest()[:24],
            "derived_from_refs": [], "declared_status": item["status"],
            "claims": [{"subject_ref": {"id": p}, "relation": "context", "scope": {"part_id": p}}
                       for p in part_ids.values()],
        })
    for index, part in enumerate(legacy["parts"], start=1):
        part_id = part_ids[part["id"]]
        geom, frame = f"legacy_geometry_{index}", f"legacy_part_frame_{index}"
        records.extend((frame_record(frame, "legacy_world"), {
            "id": geom, "kind": "hybrid_geometry", "part_id": part_id, "representations": [],
            "coverage_state": "unknown",
        }))
        model["parts"].append({"id": part_id, "legacy_id": part["id"], "frame_ref": {"id": frame},
                               "geometry_ref": {"id": geom}})
        mapped = []
        for driver_index, (path, value) in enumerate(_driver_fields(part), start=1):
            key = f"legacy_parameter_{index}_{driver_index}"
            uncertain = f"legacy_uncertainty_{index}_{driver_index}"
            model["parameters"].append({
                "id": key, "part_id": part_id, "path": path, "unit": "mm", "state": "known", "value": value,
                "declared_origin": "legacy", "depends_on": [], "evidence_refs": [],
                "uncertainty_refs": [{"id": uncertain}],
            })
            records.append({"id": uncertain, "kind": "parameter_uncertainty", "subject_refs": [{"id": key}],
                            "component_units": ["mm"], "method": "legacy input migration",
                            "representation": "unknown", "evidence_refs": [],
                            "reason": "The source has no parameter-level uncertainty."})
            mapped.append((path, key))
        sections = part.get("axial_features", [])
        if sections:
            for section_index, section in enumerate(sections):
                feature_id = f"legacy_feature_{index}_{section_index+1}"
                dependency = [f"legacy_feature_{index}_{section_index}"] if section_index else []
                model["features"].append({
                    "id": feature_id, "part_id": part_id, "feature_kind": section["kind"],
                    "depends_on": dependency, "parameter_ids": [
                        key for path, key in mapped if path.startswith(f"/axial_features/{section_index}/")
                    ],
                })
        else:
            model["features"].append({
                "id": f"legacy_feature_{index}_1", "part_id": part_id, "depends_on": [],
                "feature_kind": "end_revolve" if "edge_finish" in part else "profile_extrusion",
                "parameter_ids": [key for _, key in mapped],
            })
    for index, occurrence in enumerate(legacy["occurrences"], start=1):
        angle = math.radians(occurrence["rotation_deg"])
        c, s = math.cos(angle), math.sin(angle)
        frame = f"legacy_occurrence_frame_{index}"
        records.append(frame_record(frame, "legacy_world", translation=occurrence["translation"],
                                    rotation=((c, -s, 0), (s, c, 0), (0, 0, 1))))
        model["occurrences"].append({"id": _identifier("occ", occurrence["id"]), "legacy_id": occurrence["id"],
                                     "part_id": part_ids[occurrence["part"]], "frame_ref": {"id": frame}})
    revision["lineage"] = {
        "source_version": "0.1", "source_digest": fingerprint, "migrator_version": MIGRATOR_VERSION,
        "source_mds": deepcopy(legacy),
        "disposition": [
            {"path": "/parts", "status": "exact", "reason": "Dimensional edit intent and the canonical source retained."},
            {"path": "/occurrences", "status": "exact", "reason": "Degrees mapped to a right-handed Z rotation."},
            {"path": "/evidence", "status": "unmapped",
             "reason": "Legacy source notes are contextual; snapshot bytes and parameter linkage are unknown."},
        ],
    }
    revision["bundle_sha256"] = bundle_digest(revision)
    return validate_bundle(revision)


def project_legacy(document: dict) -> dict:
    """Return the unchanged equivalent V0.2 CAD job model, or decline the loss."""
    if not isinstance(document, dict) or document.get("schema_version") != SCHEMA_VERSION:
        raise ContractError("unsupported_schema_version", "/schema_version", "legacy projection expects 0.3.0")
    lineage = document.get("lineage", {})
    if not isinstance(lineage, dict) or lineage.get("migrator_version") != MIGRATOR_VERSION:
        raise ContractError("lossy_projection", "/lineage", "no approved exact legacy mapping")
    expected = migrate_legacy(lineage.get("source_mds"), expected_sha256=lineage.get("source_digest"))
    actual = {k: v for k, v in document.items() if k != "bundle_sha256"}
    declared = {k: v for k, v in expected.items() if k != "bundle_sha256"}
    if actual != declared:
        raise ContractError("lossy_projection", "/", "M1 projects only a geometry-equivalent migrated revision")
    validate_bundle(document)
    return deepcopy(expected["lineage"]["source_mds"])


def migrate_document(document: dict, *, root=None, dependencies=None, expected_sha256=None) -> dict:
    """Dispatch by the wire version, preserving an already-current valid bundle."""
    version = document.get("schema_version") if isinstance(document, dict) else None
    if version == "0.1":
        return migrate_legacy(document, expected_sha256=expected_sha256)
    if version == SCHEMA_VERSION:
        if expected_sha256 is not None and bundle_digest(document) != expected_sha256:
            raise ContractError("digest_mismatch", "/bundle_sha256", expected_sha256)
        return validate_bundle(deepcopy(document), root=root, dependencies=dependencies)
    raise ContractError("unsupported_schema_version", "/schema_version", str(version))


def classify_native_history(report: dict, saved_artifact_hashes_match: bool) -> str:
    """Classify existing evidence. The current-readback case still requires host checks."""
    if not saved_artifact_hashes_match:
        return "not_verified"
    if not report.get("artifact_sha256"):
        return "legacy_partial_verification"
    return "host_hashes_present" if report.get("readback") == "reopened_native" else "not_verified"
