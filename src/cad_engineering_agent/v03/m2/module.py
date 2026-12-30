"""Run each research, mesh or image module as a sealed MDS result bundle."""
from copy import deepcopy
from hashlib import sha256
from importlib import import_module
from importlib.resources import files
from pathlib import Path
import platform
from tempfile import NamedTemporaryFile

from jsonschema import Draft202012Validator
from jsonschema.exceptions import best_match

from .. import SCHEMA_VERSION
from ..bundles import asset_file, file_sha256, publish_file, relative_asset_path
from ..contracts import build_context, bundle_digest, canonical_bytes, load_bundle, parse, validate_bundle
from ..errors import ContractError
from ..evidence import EvidenceManager
from ..migrations import new_revision


MODULES = ("research", "mesh", "image")
_STRING = {"type": "string", "minLength": 1}
_OBJECT = {"type": "object"}
_ID = {"$ref": "#/$defs/id"}
_MEDIA = {".pdf": "application/pdf", ".json": "application/json", ".stl": "model/stl", ".obj": "model/obj",
          ".ply": "application/ply", ".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg",
          ".txt": "text/plain", ".html": "text/html", ".csv": "text/csv", ".mp4": "video/mp4"}


def _request_validator():
    mds = parse(files("cad_engineering_agent.v03").joinpath("schemas", "mds-0.3.0.schema.json").read_text(encoding="utf-8"))
    properties = {
        "schema_version": {"const": SCHEMA_VERSION}, "kind": {"const": "module_request"},
        "contract_version": {"const": SCHEMA_VERSION}, "request_id": _ID, "run_id": _ID,
        "module": {"enum": list(MODULES)}, "profile_id": _ID, "seed": {"type": "integer", "minimum": 0},
        "objective": {"type": "object", "properties": {"part_scope": _STRING,
                        "desired_outputs": {"type": "array", "items": _STRING, "uniqueItems": True}},
                      "required": ["part_scope", "desired_outputs"], "additionalProperties": False},
        "baseline_revision_ref": {"$ref": "#/$defs/reference"},
        "input_assets": {"type": "array", "items": {"$ref": "#/$defs/asset"}},
        "input_bundle_refs": {"type": "array", "uniqueItems": True,
                              "items": {"type": "object", "properties": {"bundle_sha256": {"$ref": "#/$defs/digest"}},
                                        "required": ["bundle_sha256"], "additionalProperties": False}},
        "constraints": _OBJECT, "options": _OBJECT,
        "policy": {"type": "object", "properties": {
            "network_allowed": {"type": "boolean"}, "budgets": {"type": "object", "additionalProperties": {
                "type": "number", "exclusiveMinimum": 0}}},
            "required": ["network_allowed", "budgets"], "additionalProperties": False},
    }
    schema = {"$schema": mds["$schema"], "$defs": mds["$defs"], "type": "object", "properties": properties,
              "required": [k for k in properties if k not in ("run_id", "seed", "baseline_revision_ref")],
              "additionalProperties": False}
    Draft202012Validator.check_schema(schema)
    return Draft202012Validator(schema)


REQUEST_VALIDATOR = _request_validator()


def request_document(module, part_scope, inputs, root, *, options=None, network=False, budgets=None, request_id=None):
    """Create a portable request with byte-verified local inputs."""
    root = Path(root).resolve()
    assets = []
    for index, filename in enumerate(inputs, 1):
        path = Path(filename).resolve(strict=True)
        if not path.is_file() or not path.is_relative_to(root):
            raise ContractError("unsafe_asset_path", "/input_assets", str(path))
        relative = path.relative_to(root).as_posix()
        relative_asset_path(relative)
        assets.append({"id": f"input-{index}", "relative_path": relative, "sha256": file_sha256(path),
                       "byte_length": path.stat().st_size, "role": "source",
                       "media_type": _MEDIA.get(path.suffix.lower(), "application/octet-stream")})
    document = {
        "schema_version": SCHEMA_VERSION, "kind": "module_request", "contract_version": SCHEMA_VERSION,
        "request_id": request_id or f"{module}-request", "module": module, "profile_id": "m2-default",
        "objective": {"part_scope": part_scope, "desired_outputs": []}, "input_assets": assets, "input_bundle_refs": [],
        "constraints": {}, "policy": {"network_allowed": network, "budgets": budgets or {}}, "options": options or {},
    }
    validate_request(document)
    return document


def validate_request(document):
    error = best_match(REQUEST_VALIDATOR.iter_errors(document))
    if error:
        path = "/" + "/".join(map(str, error.absolute_path))
        raise ContractError("module_request_schema", path, error.message)
    canonical_bytes(document)
    if document["policy"]["network_allowed"] and document["module"] != "research":
        raise ContractError("network_policy", "/policy/network_allowed", "only research may use network")
    return document


def write_once(path, value):
    """Atomically publish JSON within its directory and never replace an earlier receipt."""
    path = Path(path)
    payload = canonical_bytes(value) + b"\n"
    with NamedTemporaryFile(dir=path.parent, delete=False) as stream:
        temporary = Path(stream.name)
        stream.write(payload)
    try:
        publish_file(temporary, path)
    finally:
        temporary.unlink(missing_ok=True)


# Module-specific auxiliary records are separate assets. Shared MDS records stay closed.
_OUTPUT = {
    "research": {
        "evidence_library_ref": "asset", "sources_report_ref": "asset", "claim_refs": ("evidence_reference",),
        "unresolved_queries": "sequence", "candidate_refs": "references",
    },
    "mesh": {
        "mesh_analysis_ref": "asset", "input_mesh_refs": ("mesh_body",), "derived_mesh_refs": ("mesh_body",),
        "frame_refs": ("coordinate_frame",), "surface_patch_refs": ("surface_patch",),
        "feature_candidate_refs": "references", "geometry_description_ref": "asset", "unobserved_regions": "sequence",
    },
    "image": {
        "camera_model_refs": ("camera_model",), "keypoint_set_refs": "references", "frame_refs": ("coordinate_frame",),
        "geometry_estimate_refs": "references", "scale_state": "scale", "visibility_report_ref": "asset",
        "uncertainty_refs": ("parameter_uncertainty",),
    },
}


def validate_result(document, root, *, dependencies=None):
    validate_bundle(document, root=root, dependencies=dependencies)
    if document["kind"] != "module_result":
        raise ContractError("module_result_required", "/kind", "expected module result bundle")
    if document["status"] in ("blocked", "failed") and not document["output"]:
        if not document["diagnostics"]:
            raise ContractError("module_output", "/diagnostics", "blocked or failed result requires a reason")
        return document
    context = build_context(document, root, dependencies)
    local = context.indexes[context.primary]
    output = document["output"]

    def reference(value, kinds=None, *, asset=False):
        if not isinstance(value, dict):
            raise ContractError("module_output", "/output", "expected an object reference")
        if set(value) == {"asset_id"} and (asset or kinds is None):
            local.asset(value, ("report", "derived", "source", "calibration", "mesh"))
        elif not asset and "id" in value and set(value) <= {"id", "bundle_sha256", "pointer"}:
            context.resolve(value, kinds, whole=kinds is not None)
        else:
            raise ContractError("module_output", "/output", "reference has the wrong shape")

    for key, kind in _OUTPUT[document["module"]].items():
        if key not in output:
            raise ContractError("module_output", "/output", f"missing {key}")
        value = output[key]
        if kind == "asset":
            reference(value, asset=True)
        elif kind == "scale":
            if value not in ("metric", "relative", "unknown"):
                raise ContractError("module_output", f"/output/{key}", "unknown scale state")
        elif not isinstance(value, list):
            raise ContractError("module_output", f"/output/{key}", "expected a list")
        elif kind != "sequence":
            for item in value:
                reference(item, kind if isinstance(kind, tuple) else None)
    return document


class ModuleContext:
    def __init__(self, request, input_root, output, *, dependencies=None):
        self.request = deepcopy(validate_request(request))
        self.request_digest = sha256(canonical_bytes(self.request)).hexdigest()
        self.output = Path(output).resolve()
        self.root = self.output / "work"
        self.dependencies = dependencies or {}
        self.assets = {}
        self.input_root = Path(input_root).resolve()
        for asset in self.request["input_assets"]:
            if asset["id"] in self.assets:
                raise ContractError("duplicate_id", "/input_assets", asset["id"])
            asset_file(self.input_root, asset)
            self.assets[asset["id"]] = asset
        initial = new_revision(self.request["objective"]["part_scope"], self.request["request_id"])
        initial["dependencies"] = [ref["bundle_sha256"] for ref in self.request["input_bundle_refs"]]
        self.manager = EvidenceManager(initial, self.output, dependencies=self.dependencies)
        self.diagnostics = []

    def existing(self):
        manifest = self.output / "manifest.json"
        if not manifest.is_file():
            return None
        result = validate_result(load_bundle(manifest, dependencies=self.dependencies), self.output, dependencies=self.dependencies)
        if result["request_digest"] != self.request_digest:
            raise ContractError("operation_conflict", "/request_digest", "use a new result directory for changed input")
        return result

    def input_asset(self, ref):
        identifier = ref.get("asset_id", ref.get("id")) if isinstance(ref, dict) else ref
        if not isinstance(identifier, str) or identifier not in self.assets:
            raise ContractError("unresolved_reference", "/input_assets", str(identifier))
        return deepcopy(self.assets[identifier])

    def input_path(self, ref):
        return asset_file(self.input_root, self.input_asset(ref))

    def add_asset(self, path, *, media_type, role):
        return self.manager.register_asset(Path(path), media_type=media_type, role=role)

    def write_json(self, name, data, *, role="report"):
        if len(relative_asset_path(name).parts) != 1:
            raise ContractError("unsafe_asset_path", "/output", name)
        self.root.mkdir(parents=True, exist_ok=True)
        item = self.root / name
        try:
            write_once(item, data)
        except FileExistsError:
            if item.read_bytes() != canonical_bytes(data) + b"\n":
                raise ContractError("operation_conflict", "/output", name)
        return self.add_asset(item, media_type="application/json", role=role)

    def add_record(self, record):
        return self.manager.add_record(record)

    def register_source(self, identifier, **kwargs):
        return self.manager.register_source(identifier, **kwargs)

    def diagnostic(self, code, message, *, severity="warning", retryable=False, ref=None):
        item = {"code": code, "message": message, "severity": severity, "retryable": retryable}
        if ref is not None:
            item["ref"] = ref
        self.diagnostics.append(item)

    def finish(self, output, *, status="ok", checks=()):
        environment = self.write_json("environment.json", {"python": platform.python_version(),
                                      "platform": platform.system(), "agent_version": "0.3.0-m2"})
        validation = self.write_json("validation.json", {"method": "module self-check", "checks": list(checks)})
        state = self.manager.seal()
        final = {
            "schema_version": SCHEMA_VERSION, "kind": "module_result", "contract_version": SCHEMA_VERSION,
            "request_id": self.request["request_id"], "module": self.request["module"],
            "producer": {**state["producer"], "name": "cad-agent-m2", "version": "0.3.0-m2", "environment_ref": environment},
            "request_digest": self.request_digest, "dependencies": state["dependencies"],
            "assets": state["assets"], "records": state["records"], "output": deepcopy(output), "status": status,
            "diagnostics": deepcopy(self.diagnostics), "validation_ref": validation,
        }
        if final["output"]:
            final["output"]["m2_scope"] = self.request["objective"]["part_scope"]
        final["bundle_sha256"] = bundle_digest(final)
        validate_result(final, self.output, dependencies=self.dependencies)
        write_once(self.output / "manifest.json", final)
        return final


def run_module(request_path, output, *, dependencies=None):
    path = Path(request_path)
    context = ModuleContext(parse(path.read_text(encoding="utf-8")), path.parent, output, dependencies=dependencies)
    manifest = context.existing()
    if manifest is not None:
        return manifest
    context.root.mkdir(parents=True, exist_ok=True)
    lock = context.output / ".module.lock"
    with lock.open("x", encoding="utf-8") as stream:
        stream.write(context.request_digest)
    try:
        manifest = context.existing()
        if manifest is not None:
            return manifest
        worker = import_module(f"cad_engineering_agent.v03.{context.request['module']}")
        worker.run(deepcopy(context.request), context)
        manifest = context.existing()
        if manifest is None:
            raise ContractError("result_missing", "/output", "module did not publish a manifest")
        return manifest
    except (ContractError, OSError, ImportError, ValueError) as error:
        if not (context.output / "manifest.json").exists():
            context.diagnostic(getattr(error, "code", "module_failed"), str(error), severity="error")
            return context.finish({}, status="failed")
        raise
    finally:
        lock.unlink()
