"""Per-operation host capability with separately scoped API, adapter and desktop evidence."""
from dataclasses import asdict, dataclass

from .errors import ContractError


_FUSION = "https://help.autodesk.com/cloudhelp/ENU/Fusion-360-API/files/"
_SW = "https://help.solidworks.com/2023/english/api/sldworksapi/"
_HOSTS = ("fusion", "solidworks")
_M1_RUN = "b9b710f9d1044ce8916209d195a68e36"
_V02_EDIT = "e1c378f456d54d928d3df17f2eba9ba7"
_V02_MESH = "7b9692b9052646b6b172e35b98976868"


@dataclass(frozen=True)
class Capability:
    theoretical: str
    adapter_implemented: bool
    desktop_verified: bool
    scope: str
    reference: str
    desktop_run: str | None = None
    desktop_version: str | None = None


def _entry(host, implemented, scope, reference, *, run=None, theory="documented"):
    release = {"fusion": "2704.1.36", "solidworks": "31.5.0"}[host] if run else None
    return Capability(theory, implemented, run is not None, scope, reference, run, release)


_REGISTRY = {
    "fusion": {
        "native_solid": _entry("fusion", True, "Parametric solid and native reopen in F3D.", _FUSION+"BRepGeometry_UM.htm", run=_M1_RUN),
        "native_surface": _entry("fusion", False, "Fusion Patch API, no MDS native surface delivery.", _FUSION+"fusion_PatchFeatures_add.htm"),
        "mesh_body": _entry("fusion", False, "MeshBody intake and round trip.", _FUSION+"fusion_MeshBodies_add.htm"),
        "graphics_body": _entry("fusion", False, "CustomGraphics display intake.", _FUSION+"fusion_CustomGraphicsGroup.htm"),
        "surface_patch": _entry("fusion", False, "Individual host surface creation, generic MDS patch binding pending.", _FUSION+"fusion_PatchFeatures_add.htm", theory="partial"),
        "hybrid_assembly": _entry("fusion", False, "Native and analysis/display representations with preserved roles.", _FUSION+"fusion_Component.htm", theory="partial"),
        "parametric_update": _entry("fusion", True, "Standalone simple extrusion height edit and reopen.", _FUSION+"fusion_ExtrudeFeature.htm", run=_V02_EDIT),
        "step_export": _entry("fusion", False, "STEP export API.", _FUSION+"fusion_ExportManager.htm"),
        "solid_assembly": _entry("fusion", True, "Flat native-solid occurrences within a single F3D archive.", _FUSION+"fusion_Component.htm", run=_M1_RUN),
        "stl_export": _entry("fusion", True, "Standalone native solid to binary STL.", _FUSION+"fusion_ExportManager.htm", run=_V02_MESH),
        "sketch_extrude_readback": _entry("fusion", True, "Named sketch/extrusion and basic dimensions in reopened report.", _FUSION+"fusion_ExtrudeFeature.htm", run=_M1_RUN),
        "separate_native_assembly_references": _entry("fusion", False, "Adapter delivers one F3D archive.", _FUSION+"fusion_ExportManager.htm", theory="partial"),
    },
    "solidworks": {
        "native_solid": _entry("solidworks", True, "Parametric solid and native SLDPRT reopen.", _SW+"SWObjectModel.pdf", run=_M1_RUN),
        "native_surface": _entry("solidworks", False, "Surface-body COM types, no MDS native surface delivery.", _SW+"SWObjectModel.pdf"),
        "mesh_body": _entry("solidworks", False, "Mesh intake depends on import mode; no adapter intake.",
                            "https://help.solidworks.com/2023/english/Solidworks/sldworks/t_import_mesh_files.htm"),
        "graphics_body": _entry("solidworks", False, "Host graphics body import mode; no adapter intake.",
                                "https://help.solidworks.com/2023/english/Solidworks/sldworks/t_import_mesh_files.htm"),
        "surface_patch": _entry("solidworks", False, "COM surface primitives, generic MDS patch binding pending.", _SW+"SWObjectModel.pdf", theory="partial"),
        "hybrid_assembly": _entry("solidworks", False, "Native and analysis/display representations with preserved roles.", _SW+"SWObjectModel.pdf", theory="partial"),
        "parametric_update": _entry("solidworks", True, "Standalone simple extrusion height edit and reopen.", _SW+"SWObjectModel.pdf", run=_V02_EDIT),
        "step_export": _entry("solidworks", False, "SaveAs STEP export API.",
                               "https://help.solidworks.com/2023/english/SolidWorks/sldworks/c_Step_Files.htm?id=18.15.29"),
        "solid_assembly": _entry("solidworks", True, "Flat native-solid occurrences in SLDASM with SLDPRT references.", _SW+"SWObjectModel.pdf", run=_M1_RUN),
        "stl_export": _entry("solidworks", True, "Standalone native solid to binary STL.", _SW+"SWObjectModel.pdf", run=_V02_MESH),
        "sketch_extrude_readback": _entry("solidworks", False, "Basic build report reads solids and holes; feature/dimension fields are absent.", _SW+"SWObjectModel.pdf"),
        "separate_native_assembly_references": _entry("solidworks", True, "SLDASM with separate SLDPRT files.", _SW+"SWObjectModel.pdf", run=_M1_RUN),
    },
}


def registry():
    return {host: {name: asdict(cap) for name, cap in table.items()} for host, table in _REGISTRY.items()}


def assess(target, operations, *, level="desktop"):
    if target not in (*_HOSTS, "both"):
        raise ContractError("unknown_host", "/target", repr(target))
    if level not in ("theory", "adapter", "desktop"):
        raise ContractError("invalid_capability_level", "/level", repr(level))
    requested = tuple(dict.fromkeys(operations))
    if any(name not in _REGISTRY["fusion"] for name in requested):
        raise ContractError("unknown_capability", "/operations", repr(requested))
    hosts = _HOSTS if target == "both" else (target,)
    available = {
        host: {name: asdict(_REGISTRY[host][name]) for name in requested}
        for host in hosts
    }
    def supported(cap):
        return {"theory": cap["theoretical"] == "documented", "adapter": cap["adapter_implemented"],
                "desktop": cap["desktop_verified"]}[level]

    missing = {host: [name for name, cap in table.items() if not supported(cap)] for host, table in available.items()}
    return {"supported": not any(missing.values()), "level": level, "missing": missing, "hosts": available}


def require(target, operations, *, level="adapter"):
    result = assess(target, operations, level=level)
    if not result["supported"]:
        raise ContractError("unsupported_capability", "/operations", str(result["missing"]))
    return result
