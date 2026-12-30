"""CAD-independent geometry, placements, topology references and comparison tolerances."""
from copy import deepcopy
from dataclasses import dataclass

from .contracts import build_context, bundle_digest
from .errors import ContractError
from .frames import convert, quantity_kind
from .parameters import dependency_order, evaluate
from .validation import ANALYTIC_KINDS, ENTITY_KINDS, FRAMES, frame_graph, validate_context


@dataclass(frozen=True)
class TopologyReference:
    bundle_sha256: str
    entity_id: str
    artifact_sha256: str
    element_kind: str
    selector: int | str


@dataclass(frozen=True)
class GeometryTolerance:
    distance_mm: float
    angle_rad: float

    def __post_init__(self):
        for value, unit in ((self.distance_mm, "mm"), (self.angle_rad, "rad")):
            if convert(value, unit, unit) < 0:
                raise ContractError("invalid_tolerance", "/", "tolerances must be nonnegative")

    @classmethod
    def from_units(cls, distance, distance_unit, angle, angle_unit):
        return cls(convert(distance, distance_unit, "mm"), convert(angle, angle_unit, "rad"))

    def check(self, difference, unit):
        kind = quantity_kind(unit)
        if kind not in ("length", "angle"):
            raise ContractError("incompatible_unit", "/", "tolerance requires a length or an angle")
        target, limit = ("mm", self.distance_mm) if kind == "length" else ("rad", self.angle_rad)
        if difference is None:
            return "indeterminate"
        return "within" if abs(convert(difference, unit, target)) <= limit else "outside"


class GeometryEngine:
    def __init__(self, document, *, root=None, dependencies=None):
        self._root = root
        self._dependencies = deepcopy(dependencies)
        self._context = build_context(deepcopy(document), root, self._dependencies)
        self._frames = validate_context(self._context)
        self._model = self._context.indexes[self._context.primary].document.get("model")

    def _frame(self, frame, owner=None):
        return self._context.resolve(frame, FRAMES, owner=owner, whole=True)

    def _model_data(self):
        if self._model is None:
            raise ContractError("revision_required", "/kind", "operation requires an MDS revision")
        return self._model

    def transform(self, source_ref, target_ref):
        """Return source-to-target rigid placement in the frames' canonical units."""
        return self._frames.between(self._frame(source_ref)[0], self._frame(target_ref)[0])

    def point(self, point, source_ref, target_ref, *, input_unit="mm", output_unit="mm"):
        source_key, _, src = self._frame(source_ref)
        target_key, _, dst = self._frame(target_ref)
        src_unit, dst_unit = src["length_unit"], dst["length_unit"]
        if len(point) != 3:
            raise ContractError("invalid_transform", "/", "expected a three-vector")
        if src_unit == "relative" and (input_unit != "relative" or output_unit != "relative"):
            raise ContractError("missing_scale", "/records", "relative coordinates have no metric calibration")
        native = tuple(convert(value, input_unit, src_unit) for value in point)
        placed = self._frames.between(source_key, target_key).apply(native)
        return tuple(convert(value, dst_unit, output_unit) for value in placed)

    def entity(self, ref, *, for_analysis=True):
        kinds = ANALYTIC_KINDS if for_analysis else ENTITY_KINDS
        return deepcopy(self._context.resolve(ref, kinds, whole=True)[2])

    def topology(self, ref, element_kind, selector):
        key, kind, entity = self._context.resolve(ref, ANALYTIC_KINDS, whole=True)
        index = self._context.indexes[key[0]]
        if kind == "surface_patch" and element_kind == "face":
            domain = entity["domain"]
            if type(selector) is not int or selector not in domain.get("face_indices", ()):
                raise ContractError("invalid_topology_ref", "/records/domain", str(selector))
            mesh_key, _, mesh = self._context.resolve(domain["mesh_ref"], ("mesh_body",), owner=key[0], whole=True)
            return self._mesh_face(mesh_key, mesh, selector)
        if kind == "mesh_body" and element_kind == "face":
            return self._mesh_face(key, entity, selector)
        if kind in ("native_solid", "native_surface"):
            locator = entity["entity_locator"]
            expected = {"native_scope": locator["document_scope"], locator["anchor_kind"]: locator["anchor"]}
            if element_kind in expected and selector == expected[element_kind]:
                digest = index.asset(entity["asset_ref"])["sha256"]
                return TopologyReference(*key, digest, element_kind, selector)
        raise ContractError("invalid_topology_ref", "/records", f"{kind} has no declared {element_kind}/{selector}")

    def _mesh_face(self, key, mesh, selector):
        count = mesh["topology"].get("face_count")
        if type(selector) is not int or count is None or not 0 <= selector < count:
            raise ContractError("invalid_topology_ref", "/records/topology", str(selector))
        digest = self._context.indexes[key[0]].asset(mesh["asset_ref"])["sha256"]
        return TopologyReference(*key, digest, "face", selector)

    def composition(self, part_ref):
        """List typed representations and attach placements for analytic inputs."""
        key, _, part = self._context.resolve(part_ref, ("part",), whole=True)
        if "geometry_ref" not in part:
            return {"coverage_state": "unknown", "representations": []}
        hybrid_key, _, hybrid = self._context.resolve(part["geometry_ref"], ("hybrid_geometry",), owner=key[0], whole=True)
        part_frame = self._frame(part["frame_ref"], key[0])[0]
        result = deepcopy(hybrid)
        for item in result["representations"]:
            body_key, kind, body = self._context.resolve(item["ref"], ENTITY_KINDS, owner=hybrid_key[0], whole=True)
            index = self._context.indexes[body_key[0]]
            item["kind"] = kind
            item["bundle_sha256"] = body_key[0]
            if "asset_ref" in body:
                item["artifact_sha256"] = index.asset(body["asset_ref"])["sha256"]
            if kind in ANALYTIC_KINDS:
                frame = self._frame(body["frame_ref"], body_key[0])[0]
                item["to_part"] = self._frames.between(frame, part_frame)
        return result

    def compose_part(self, part_id, geometry_id, representations, *, revision_id,
                     coverage="unknown", active_analysis_ref=None, selected_native_solid_ref=None):
        """Create a validated revision with a new or revised representation set."""
        self._model_data()
        index = self._context.indexes[self._context.primary]
        self._context.resolve({"id": part_id}, ("part",), whole=True)
        revision = deepcopy(index.document)
        revision.pop("bundle_sha256", None)
        revision["revision_id"] = revision_id
        hybrid = {"id": geometry_id, "kind": "hybrid_geometry", "part_id": part_id,
                  "representations": deepcopy(representations), "coverage_state": coverage}
        for name, value in (("active_analysis_ref", active_analysis_ref),
                            ("selected_native_solid_ref", selected_native_solid_ref)):
            if value is not None:
                hybrid[name] = deepcopy(value)
        existing = index.nodes.get(geometry_id)
        if existing:
            kind, prior = existing
            if kind != "hybrid_geometry" or prior["part_id"] != part_id:
                raise ContractError("part_scope_mismatch", "/records", geometry_id)
            position = next(i for i, row in enumerate(revision["records"]) if row["id"] == geometry_id)
            revision["records"][position] = hybrid
        else:
            revision["records"].append(hybrid)
        part = next(row for row in revision["model"]["parts"] if row["id"] == part_id)
        part["geometry_ref"] = {"id": geometry_id}
        revision["bundle_sha256"] = bundle_digest(revision)
        validate_context(build_context(revision, self._root, self._dependencies))
        return revision

    def evaluate_parameters(self):
        return evaluate(self._model_data()["parameters"])

    def feature_order(self):
        edges = {feature["id"]: feature["depends_on"] for feature in self._model_data()["features"]}
        return dependency_order(edges, "/model/features")
