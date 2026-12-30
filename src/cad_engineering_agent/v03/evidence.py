"""Preserve source bytes and record explicit, revision-scoped engineering evidence."""
from copy import deepcopy
from hashlib import sha256
from pathlib import Path
import re
from shutil import copyfileobj
from tempfile import NamedTemporaryFile

from .bundles import asset_file, file_sha256, publish_file
from .contracts import build_context, bundle_digest, validate_bundle
from .errors import ContractError
from .validation import EVIDENCE, UNCERTAINTY


_ASSET_ROLES = ("source", "native", "mesh", "graphics", "readback", "calibration", "report", "derived")


class EvidenceManager:
    """Work on a private revision copy and publish an immutable validated snapshot."""

    def __init__(self, document, root, *, dependencies=None):
        self.root = Path(root).resolve()
        self._dependencies = deepcopy(dependencies)
        validate_bundle(document, root=self.root, dependencies=self._dependencies)
        if document["kind"] != "mds_revision":
            raise ContractError("revision_required", "/kind", "evidence manager requires an MDS revision")
        self._document = deepcopy(document)
        self._document.pop("bundle_sha256", None)

    def _edit(self, operation):
        candidate = deepcopy(self._document)
        result = operation(candidate)
        validate_bundle(candidate, root=self.root, dependencies=self._dependencies)
        self._document = candidate
        return deepcopy(result)

    def seal(self):
        result = deepcopy(self._document)
        result["bundle_sha256"] = bundle_digest(result)
        return validate_bundle(result, root=self.root, dependencies=self._dependencies)

    def _store(self, path, media_type, role):
        if role not in _ASSET_ROLES:
            raise ContractError("asset_role_mismatch", "/assets/role", role)
        path = Path(path)
        directory = self.root / "assets"
        if not directory.resolve().is_relative_to(self.root):
            raise ContractError("unsafe_asset_path", "/assets", "asset directory leaves the bundle")
        directory.mkdir(parents=True, exist_ok=True)
        suffix = path.suffix.lower() if role in {"native", "mesh", "graphics"} else ""
        if suffix and not re.fullmatch(r"\.[a-z0-9]{1,12}", suffix):
            raise ContractError("unsafe_asset_path", "/assets", "invalid artifact suffix")
        temporary = None
        try:
            with path.open("rb") as source, NamedTemporaryFile(dir=directory, delete=False) as target:
                temporary = Path(target.name)
                copyfileobj(source, target)
            digest = file_sha256(temporary)
            token = sha256(f"{role}\0{media_type}\0{suffix}\0{digest}".encode()).hexdigest()
            relative = f"assets/{token}{suffix}"
            entry = {
                "id": f"asset-{token[:56]}", "media_type": media_type, "relative_path": relative,
                "sha256": digest, "byte_length": temporary.stat().st_size, "role": role,
            }
            try:
                publish_file(temporary, self.root / relative)
            except FileExistsError:
                pass
            asset_file(self.root, entry)
            return entry
        finally:
            if temporary is not None:
                temporary.unlink(missing_ok=True)

    @staticmethod
    def _asset_entry(document, entry):
        existing = next((asset for asset in document["assets"] if asset["id"] == entry["id"]), None)
        if existing is None:
            document["assets"].append(entry)
        elif existing != entry:
            raise ContractError("duplicate_id", "/assets", entry["id"])
        return {"asset_id": entry["id"]}

    def register_asset(self, path, *, media_type, role):
        entry = self._store(path, media_type, role)
        return self._edit(lambda document: self._asset_entry(document, entry))

    def add_record(self, record):
        return self._edit(lambda document: document["records"].append(deepcopy(record)) or {"id": record["id"]})

    def register_source(self, identifier, *, source_kind, source_key, locator, path=None,
                        media_type="application/octet-stream", source_revision=None,
                        observed_at=None, derived_from=None, independence_group=None,
                        unavailable=False, declared_status=None):
        if path is not None and unavailable:
            raise ContractError("invalid_source", "/records", "unavailable source cannot have a snapshot")
        parent_refs = list(derived_from or ())
        entry = self._store(path, media_type, "source") if path is not None else None
        if parent_refs:
            context = build_context(self._document, self.root, self._dependencies)
            groups = {context.resolve(ref, EVIDENCE, whole=True)[2]["independence_group"] for ref in parent_refs}
            if len(groups) != 1 or (independence_group is not None and independence_group not in groups):
                raise ContractError("independence_mismatch", "/records", identifier)
            independence_group = groups.pop()
        elif entry:
            matching_assets = {asset["id"] for asset in self._document["assets"] if asset["sha256"] == entry["sha256"]}
            prior = next((source["independence_group"] for source in self._document["records"]
                          if source["kind"] == "evidence_reference" and
                          source.get("asset_ref", {}).get("asset_id") in matching_assets), None)
            independence_group = independence_group or prior or f"sha256:{entry['sha256']}"
        else:
            independence_group = independence_group or f"locator:{source_key}"

        def operation(document):
            record = {
                "kind": "evidence_reference", "id": identifier, "source_kind": source_kind, "source_key": source_key,
                "availability": "snapshot" if entry else ("unavailable" if unavailable else "locator_only"),
                "locator": deepcopy(locator), "independence_group": independence_group,
                "derived_from_refs": deepcopy(parent_refs), "claims": [],
            }
            for field, value in (("source_revision", source_revision), ("observed_at", observed_at),
                                 ("declared_status", declared_status)):
                if value is not None:
                    record[field] = value
            if entry:
                record["asset_ref"] = self._asset_entry(document, entry)
            document["records"].append(record)
            return {"id": identifier}

        return self._edit(operation)

    @staticmethod
    def _local(items, identifier):
        for item in items:
            if item["id"] == identifier:
                return item
        raise ContractError("unresolved_reference", "/model", identifier)

    def cite_parameter(self, parameter_id, evidence_id, *, relation, product_id=None, product_version=None,
                       location=None, conditions=None):
        if (product_id is None) != (product_version is None):
            raise ContractError("incomplete_product_scope", "/records/claims/scope", "provide product and version together")

        def operation(document):
            parameter = self._local(document["model"]["parameters"], parameter_id)
            evidence = self._local(document["records"], evidence_id)
            if evidence["kind"] != "evidence_reference":
                raise ContractError("reference_kind_mismatch", "/records", evidence_id)
            scope = {"part_id": parameter["part_id"]}
            for key, value in (("product_id", product_id), ("product_version", product_version),
                               ("location", location), ("conditions", conditions)):
                if value is not None:
                    scope[key] = value
            claim = {"subject_ref": {"id": parameter_id}, "relation": relation, "scope": scope}
            if claim not in evidence["claims"]:
                evidence["claims"].append(claim)
            ref = {"id": evidence_id}
            if ref not in parameter["evidence_refs"]:
                parameter["evidence_refs"].append(ref)

        self._edit(operation)

    def add_uncertainty(self, record):
        def operation(document):
            if record.get("kind") != "parameter_uncertainty":
                raise ContractError("reference_kind_mismatch", "/records", "parameter_uncertainty required")
            document["records"].append(deepcopy(record))
            ref = {"id": record["id"]}
            local_subjects = {item["id"] for item in record["subject_refs"] if "bundle_sha256" not in item}
            for parameter in document["model"]["parameters"]:
                if parameter["id"] in local_subjects:
                    parameter["uncertainty_refs"].append(ref)
            return ref

        return self._edit(operation)

    def record_conflict(self, identifier, parameter_id, evidence_refs, *, reason):
        conflict = {"id": identifier, "parameter_ref": {"id": parameter_id}, "evidence_refs": list(evidence_refs),
                    "reason": reason, "status": "unresolved"}
        return self._edit(lambda document: document["model"]["evidence_conflicts"].append(deepcopy(conflict)) or conflict)

    def resolve_conflict(self, identifier, explanation):
        def operation(document):
            conflict = self._local(document["model"]["evidence_conflicts"], identifier)
            if conflict["status"] != "unresolved":
                raise ContractError("already_resolved", "/model/evidence_conflicts", identifier)
            conflict.update(status="resolved", resolution=explanation)
            return conflict

        return self._edit(operation)

    def provenance(self, parameter_id, *, product_id=None, product_version=None):
        if (product_id is None) != (product_version is None):
            raise ContractError("incomplete_product_scope", "/records/claims/scope", "provide product and version together")
        context = build_context(self._document, self.root, self._dependencies)
        key, _, parameter = context.resolve({"id": parameter_id}, ("parameter",), whole=True)
        evidence = []
        matched = set()
        for ref in parameter["evidence_refs"]:
            source_key, _, source = context.resolve(ref, EVIDENCE, whole=True)
            claims = [
                claim for claim in source["claims"]
                if context.resolve(claim["subject_ref"], owner=source_key[0])[0] == key
                and (product_id is None or (claim["scope"].get("product_id"), claim["scope"].get("product_version"))
                     == (product_id, product_version))
            ]
            if product_id is None or claims:
                matched.add(source_key)
                asset = context.indexes[source_key[0]].asset(source["asset_ref"]) if "asset_ref" in source else None
                evidence.append({"source": source, "asset": asset, "matching_claims": claims})
        model = self._document["model"]
        return deepcopy({
            "parameter": parameter,
            "evidence": evidence,
            "uncertainty": [context.resolve(ref, UNCERTAINTY, whole=True)[2] for ref in parameter["uncertainty_refs"]],
            "confidence": [record for record in self._document["records"] if record["kind"] == "geometry_confidence"
                           and context.resolve(record["subject_ref"])[0] == key],
            "conflicts": [conflict for conflict in model["evidence_conflicts"]
                          if context.resolve(conflict["parameter_ref"])[0] == key
                          and (product_id is None or all(context.resolve(ref)[0] in matched for ref in conflict["evidence_refs"]))],
        })
