"""Exact V0.2 CAD bridge and import of freshly verified native readback records."""
from copy import deepcopy
from pathlib import Path

from .. import mds
from ..workflow import Workflow
from .bundles import asset_file, file_sha256
from .capabilities import require
from .contracts import bundle_digest, parse, validate_bundle
from .errors import ContractError
from .migrations import project_legacy


def prepare_desktop(document, workspace, target="both"):
    model = project_legacy(document)
    operations = ("native_solid", "solid_assembly") if model["occurrences"] else ("native_solid",)
    require(target, operations)
    workflow = Workflow(Path(workspace))
    run = workflow.start(model, target=target)
    return {"run_id": run["id"], "jobs": {target: str(workflow.job(run["id"], target)) for target in run["native"]}}


def adopt_desktop(document, workspace, run_id):
    """Bind both checked host measurements to V0.3 records in a new revision."""
    model = project_legacy(document)
    root = Path(workspace).resolve()
    report = Workflow(root).verify(run_id, require_native=True)
    if report["mds_sha256"] != mds.digest(model):
        raise ContractError("digest_mismatch", "/lineage/source_digest", "native run measured a different model")
    result = deepcopy(document)
    result["revision_id"] = "native-" + run_id
    result.pop("bundle_sha256", None)
    hybrid_by_id = {r["id"]: r for r in result["records"] if r["kind"] == "hybrid_geometry"}
    parts_by_legacy = {part["legacy_id"]: part for part in result["model"]["parts"]}

    def register(identifier, candidate, role, media, digest=None):
        path = candidate.resolve(strict=True)
        if not path.is_relative_to(root):
            raise ContractError("unsafe_asset_path", "/assets", str(candidate))
        entry = {"id": identifier, "relative_path": path.relative_to(root).as_posix(), "media_type": media,
                 "role": role, "sha256": digest or file_sha256(path), "byte_length": path.stat().st_size}
        asset_file(root, entry)
        result["assets"].append(entry)
        return {"asset_id": identifier}

    for host, entry in report["native"].items():
        directory = Path(entry["directory"])
        read_path = directory / "result.json"
        raw = parse(read_path.read_text(encoding="utf-8"))
        if raw["readback"] != "reopened_native" or not raw.get("artifact_sha256"):
            raise ContractError("unverified_native_readback", "/native", host)
        read_ref = register(f"asset-{host}-readback", read_path, "readback", "application/json",
                            entry["verification"]["result_sha256"])
        native = {}
        for index, name in enumerate(raw["artifacts"], start=1):
            native[name] = register(f"asset-{host}-{index}", directory / name, "native", "application/octet-stream",
                                    raw["artifact_sha256"][name])
        part_files = sorted(name for name in native if name.casefold().endswith(".sldprt"))
        if host == "solidworks" and len(part_files) != len(model["parts"]):
            raise ContractError("unverified_native_readback", "/native", "SOLIDWORKS part artifact count differs")
        for index, legacy in enumerate(model["parts"], start=1):
            old_id = legacy["id"]
            part = parts_by_legacy[old_id]
            file = "model.f3d" if host == "fusion" else part_files[index - 1]
            features = raw["parts"][old_id].get("features", [])
            anchor = ({"anchor_kind": "named_feature", "anchor": features[-1]["name"]} if features else
                      {"anchor_kind": "occurrence_path", "anchor": "$root"})
            locator = {"document_scope": old_id, **anchor}
            record_id = f"{host}-solid-{index}"
            evidence_id = f"{host}-reopen-{index}"
            result["records"].extend(({
                "id": record_id, "kind": "native_solid", "part_id": part["id"], "frame_ref": part["frame_ref"],
                "asset_ref": native[file], "host": {"product": host, "release": raw["host_version"]},
                "entity_locator": locator, "build_mode": "parametric", "verification_state": "reopened_verified",
                "readback_ref": read_ref, "derived_from_refs": [{"id": evidence_id}],
            }, {
                "id": evidence_id, "kind": "evidence_reference", "source_kind": "native_readback", "asset_ref": read_ref,
                "source_key": raw["attempt_id"], "source_revision": report["mds_sha256"], "availability": "snapshot",
                "locator": {"kind": "native_entity", "artifact_sha256": raw["artifact_sha256"][file], "entity_locator": locator},
                "independence_group": raw["attempt_id"], "derived_from_refs": [],
                "claims": [{"subject_ref": {"id": record_id}, "relation": "supports", "scope": {"part_id": part["id"]}}],
            }))
            hybrid = hybrid_by_id[part["geometry_ref"]["id"]]
            hybrid["representations"].append({"ref": {"id": record_id}, "role": "candidate"})
    result["bundle_sha256"] = bundle_digest(result)
    return validate_bundle(result, root=root)
