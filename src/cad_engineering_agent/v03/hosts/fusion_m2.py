"""Autodesk Fusion desktop M2 hybrid build, native reopen, and scoped STEP verify."""

from hashlib import sha256
from itertools import permutations, product
import json
import math
import os
from pathlib import Path
import re
import struct
from tempfile import NamedTemporaryFile


SCRIPT_NAME = "CadEngineeringAgentM2Fusion"
OPERATIONS = ("native_solid", "mesh_body", "graphics_body", "native_surface", "surface_patch", "hybrid_assembly",
              "step_export")
GROUP = "CAD Engineering Agent M2"


def install_script(destination):
    source = Path(__file__)
    folder = Path(destination).resolve() / SCRIPT_NAME
    files = {f"{SCRIPT_NAME}.py": source.read_bytes(),
             f"{SCRIPT_NAME}.manifest": source.with_name(f"{SCRIPT_NAME}.manifest").read_bytes()}
    if folder.is_dir() and all((folder / name).is_file() and (folder / name).read_bytes() == data
                               for name, data in files.items()):
        return folder
    folder.mkdir(parents=True)
    for name, data in files.items():
        (folder / name).write_bytes(data)
    return folder


def _digest(path):
    digest = sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def _verified_job(path):
    job = json.loads(path.read_text(encoding="utf-8"))
    fields = {"schema_version", "kind", "target", "attempt_id", "job_digest", "mesh_file", "mesh_sha256",
              "solid", "surface", "operations"}
    if (not isinstance(job, dict) or set(job) != fields or job["schema_version"] != "0.3.0"
            or job["kind"] != "m2_native_job" or job["target"] != "fusion" or job["mesh_file"] != "input.stl"
            or job["operations"] != list(OPERATIONS)
            or not re.fullmatch(r"n-[0-9a-f]{24}:fusion:[1-3]", str(job["attempt_id"]))):
        raise ValueError("Unexpected Fusion M2 job shape")
    payload = path.with_name("job_payload.json").read_bytes()
    if sha256(payload).hexdigest() != job["job_digest"] or json.loads(payload) != {
        key: value for key, value in job.items() if key != "job_digest"
    }:
        raise ValueError("Issued job and signed JSON payload differ")
    for label, fields in (("solid", ("width_mm", "depth_mm", "height_mm")), ("surface", ("width_mm", "depth_mm"))):
        item = job[label]
        if not isinstance(item, dict) or set(item) != {*fields, "origin_mm"}:
            raise ValueError(f"Invalid {label} dimensions")
        if not isinstance(item["origin_mm"], list) or len(item["origin_mm"]) != 3:
            raise ValueError(f"Invalid {label} origin")
        if any(type(value) not in (int, float) or not -1e7 <= value <= 1e7 for value in item["origin_mm"]):
            raise ValueError(f"Invalid {label} origin")
        if any(type(item[key]) not in (int, float) or not 0 < item[key] <= 1e7 for key in fields):
            raise ValueError(f"Invalid {label} dimensions")
    mesh = path.with_name(job["mesh_file"])
    if mesh.is_symlink() or _digest(mesh) != job["mesh_sha256"]:
        raise ValueError("Input STL differs from the issued fingerprint")
    return job, mesh


def _stl_summary(path):
    """Derive independent input bounds and triangle count from binary or ASCII STL."""
    contents = path.read_bytes()
    declared = struct.unpack_from("<I", contents, 80)[0] if len(contents) >= 84 else 0
    if declared and len(contents) == 84 + 50 * declared:
        triangles = (tuple(row[offset:offset + 3] for offset in (3, 6, 9))
                     for row in struct.iter_unpack("<12fH", contents[84:]))
    else:
        vertices = [tuple(map(float, row.split()[1:])) for row in contents.decode("ascii").splitlines()
                    if row.strip().lower().startswith("vertex ")]
        if len(vertices) % 3:
            raise ValueError("Input STL has incomplete triangles")
        triangles = (tuple(vertices[i:i + 3]) for i in range(0, len(vertices), 3))
    return _triangle_summary(triangles)


def _triangle_summary(triangles):
    lower, upper = [math.inf] * 3, [-math.inf] * 3
    total, nonzero = 0, []
    for triangle in triangles:
        total += 1
        if not all(len(row) == 3 and all(map(math.isfinite, row)) for row in triangle):
            raise ValueError("Triangle mesh contains an invalid coordinate")
        first, second, third = triangle
        a, b = ([p[i] - first[i] for i in range(3)] for p in (second, third))
        cross = (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
        if not any(cross):
            continue
        for row in triangle:
            for axis, value in enumerate(row):
                lower[axis] = min(lower[axis], value)
                upper[axis] = max(upper[axis], value)
        nonzero.append(triangle)
    if not nonzero:
        raise ValueError("Triangle mesh has no nonzero-area faces")
    return total, [*lower, *upper], nonzero


def _mesh_summary(mesh):
    coordinates = mesh.nodeCoordinatesAsDouble
    indices = mesh.triangleNodeIndices
    triangles = (tuple(tuple(value * 10 for value in coordinates[i * 3:i * 3 + 3]) for i in indices[start:start + 3])
                 for start in range(0, len(indices), 3))
    return _triangle_summary(triangles)


def _geometry_delta(first, second, tolerance=2e-4):
    if len(first) != len(second):
        return None

    def cell(face):
        centroid = [sum(point[axis] for point in face) / 3 for axis in range(3)]
        return tuple(math.floor(value / tolerance) for value in centroid)

    bins = {}
    for face in second:
        bins.setdefault(cell(face), []).append(face)
    largest = 0.0
    for face in first:
        bucket = cell(face)
        distances = []
        for neighbor in product(*(range(value - 1, value + 2) for value in bucket)):
            for index, candidate in enumerate(bins.get(neighbor, ())):
                distance = min(max(math.dist(a, b) for a, b in zip(face, ordered)) for ordered in permutations(candidate))
                if distance <= tolerance:
                    distances.append((distance, neighbor, index))
        if not distances:
            return None
        distance, owner, index = min(distances)
        bins[owner].pop(index)
        largest = max(largest, distance)
    return largest


def _component(core, root, role, origin):
    matrix = core.Matrix3D.create()
    matrix.translation = core.Vector3D.create(*(coordinate / 10 for coordinate in origin))
    occurrence = root.occurrences.addNewComponent(matrix)
    if not occurrence:
        raise RuntimeError(f"Fusion could not create {role} occurrence")
    component = occurrence.component
    component.name = role
    if not component.attributes.add(GROUP, "role", role):
        raise RuntimeError(f"Fusion could not tag {role} component")
    return occurrence, component


def _profile(core, component, dims):
    point = core.Point3D.create
    sketch = component.sketches.add(component.xYConstructionPlane)
    sketch.sketchCurves.sketchLines.addTwoPointRectangle(point(0, 0, 0),
                                                       point(dims["width_mm"] / 10, dims["depth_mm"] / 10, 0))
    if sketch.profiles.count != 1:
        raise RuntimeError("Fusion could not form one rectangular profile")
    return sketch, sketch.profiles.item(0)


def _build(core, fusion, design, job, mesh_path):
    design.designType = fusion.DesignTypes.ParametricDesignType
    root = design.rootComponent
    _, solid = _component(core, root, "Editable solid", job["solid"]["origin_mm"])
    sketch, profile = _profile(core, solid, job["solid"])
    extrudes = solid.features.extrudeFeatures
    operation = fusion.FeatureOperations.NewBodyFeatureOperation
    extrude_input = extrudes.createInput(profile, operation)
    extent = fusion.DistanceExtentDefinition.create(core.ValueInput.createByReal(job["solid"]["height_mm"] / 10))
    if not extrude_input.setOneSideExtent(extent, fusion.ExtentDirections.PositiveExtentDirection):
        raise RuntimeError("Fusion could not define the solid extrusion")
    if not extrudes.add(extrude_input):
        raise RuntimeError("Fusion could not create the solid extrusion")
    sketch.isLightBulbOn = False

    _, surface = _component(core, root, "Editable surface", job["surface"]["origin_mm"])
    sketch, profile = _profile(core, surface, job["surface"])
    patches = surface.features.patchFeatures
    patch = patches.add(patches.createInput(profile, operation))
    if not patch or patch.bodies.count != 1 or patch.bodies.item(0).isSolid:
        raise RuntimeError("Fusion did not create an open native Patch body")
    sketch.isLightBulbOn = False

    _, scanned = _component(core, root, "Observed mesh", (0, 0, 0))
    imported = scanned.meshBodies.add(str(mesh_path), fusion.MeshUnits.MillimeterMeshUnit)
    if not imported or imported.count != 1:
        raise RuntimeError("Fusion could not import one native mesh body")
    body = imported.item(0)
    body.name = "Observed scan"
    body.isLightBulbOn = True
    return solid, body


def _graphics(fusion, root, mesh):
    data = mesh.displayMesh
    group = root.customGraphicsGroups.add()
    coords = fusion.CustomGraphicsCoordinates.create(list(data.nodeCoordinatesAsFloat))
    item = group.addMesh(coords, list(data.nodeIndices), [], [])
    if not item or not item.isValid:
        raise RuntimeError("Fusion could not create one display-only CustomGraphicsMesh")
    item.name = "Observed scan overlay"
    item.isSelectable = False
    return {"entity_count": group.count, "entity_type": item.objectType, "selectable": item.isSelectable}


def _bounds(body):
    box = body.preciseBoundingBox
    return [value * 10 for point in (box.minPoint, box.maxPoint) for value in point.asArray()]


def _mesh_bounds(body):
    box = body.boundingBox
    return [value * 10 for point in (box.minPoint, box.maxPoint) for value in point.asArray()]


def _close_enough(actual, expected, tolerance=1e-4):
    return len(actual) == len(expected) and all(abs(a - b) <= tolerance for a, b in zip(actual, expected))


def _expected_bounds(dimensions):
    start = dimensions["origin_mm"]
    sides = [dimensions["width_mm"], dimensions["depth_mm"], dimensions.get("height_mm", 0)]
    return [*start, *(a + b for a, b in zip(start, sides))]


def _mark(success, detail, **metrics):
    return {"status": "pass" if success else "fail", "detail": detail, **metrics}


def _occurrences(root):
    result = {}
    for index in range(root.occurrences.count):
        occurrence = root.occurrences.item(index)
        attribute = occurrence.component.attributes.itemByName(GROUP, "role")
        if attribute:
            result[attribute.value] = occurrence
    return result


def _readback(core, fusion, design, job, mesh_expectation, live_graphics):
    root = design.rootComponent
    roles = _occurrences(root)
    solid = roles.get("Editable solid")
    surface = roles.get("Editable surface")
    mesh = roles.get("Observed mesh")
    checks = {}
    if solid and solid.bRepBodies.count == 1:
        component = solid.component
        body = solid.bRepBodies.item(0)
        box = _bounds(body)
        volume = body.volume * 1000
        dimensions = job["solid"]
        volume_expected = dimensions["width_mm"] * dimensions["depth_mm"] * dimensions["height_mm"]
        parametric = component.sketches.count == component.features.extrudeFeatures.count == 1
        extent_mm = None
        if parametric:
            feature = component.features.extrudeFeatures.item(0)
            extent = fusion.DistanceExtentDefinition.cast(feature.extentOne)
            extent_mm = extent.distance.value * 10 if extent and extent.distance else None
            parametric = bool(feature.healthState == fusion.FeatureHealthStates.HealthyFeatureHealthState and
                              extent_mm is not None and abs(extent_mm - dimensions["height_mm"]) <= 1e-4)
        checks["native_solid"] = _mark(body.isSolid and parametric and _close_enough(box, _expected_bounds(dimensions))
                                        and math.isclose(volume, volume_expected, abs_tol=1e-5, rel_tol=1e-6),
                                        "Reopened F3D solid, editable sketch/extrude, local feature extent and world bounds",
                                        bounds_mm=box, volume_mm3=volume, extrusion_depth_mm=extent_mm,
                                        editable_parametric_feature=parametric)
    else:
        checks["native_solid"] = _mark(False, "Expected exactly one BRep body in the solid occurrence")

    if surface and surface.bRepBodies.count == 1:
        body = surface.bRepBodies.item(0)
        box = _bounds(body)
        dimensions = job["surface"]
        area = body.area * 100
        planar = body.faces.count == 1 and bool(core.Plane.cast(body.faces.item(0).geometry))
        count = surface.component.features.patchFeatures.count
        expected_area = dimensions["width_mm"] * dimensions["depth_mm"]
        checks["native_surface"] = _mark(not body.isSolid and planar and math.isclose(area, expected_area, abs_tol=1e-5)
                                          and _close_enough(box, _expected_bounds(dimensions)),
                                          "Reopened F3D open planar BRep with measured area and world bounds",
                                          is_solid=body.isSolid, area_mm2=area, bounds_mm=box)
        checks["surface_patch"] = _mark(planar and count == 1 and checks["native_surface"]["status"] == "pass",
                                         "Reopened editable Fusion Patch feature and its planar BRep boundary",
                                         patch_features=count, planar=planar, area_mm2=area)
    else:
        checks["native_surface"] = _mark(False, "Expected one open BRep body in the surface occurrence")
        checks["surface_patch"] = _mark(False, "Expected a native rectangular Patch feature")

    mesh_body = None
    if mesh and mesh.component.meshBodies.count == 1:
        body = mesh.component.meshBodies.item(0)
        mesh_body = body
        triangles = body.displayMesh.triangleCount
        box = _mesh_bounds(body)
        source_count, source_box, source_triangles = mesh_expectation
        native_count, _, native_triangles = _mesh_summary(body.mesh)
        delta = _geometry_delta(source_triangles, native_triangles)
        checks["mesh_body"] = _mark(body.isVisible and triangles == len(source_triangles)
                                    and delta is not None and delta <= 2e-4 and _close_enough(box, source_box, 2e-4),
                                    "Reopened visible MeshBody; topology and geometry compared to nonzero-area STL triangles",
                                    visible=body.isVisible, source_triangle_count=source_count,
                                    source_zero_area_triangles=source_count - len(source_triangles),
                                    native_triangle_count=native_count, display_triangle_count=triangles,
                                    maximum_corresponding_vertex_delta_mm=delta, bounds_mm=box)
    else:
        checks["mesh_body"] = _mark(False, "Expected exactly one native Fusion MeshBody in the observation occurrence")

    reopened_graphics = root.customGraphicsGroups.count
    live_after_reopen = None
    if mesh_body is not None:
        try:
            live_after_reopen = _graphics(fusion, root, mesh_body)
        except Exception as error:
            live_after_reopen = {"error": f"{type(error).__name__}: {error}"}
    checks["graphics_body"] = (  # Custom graphics can be created live but may not survive the native archive.
        _mark(True, "Display-only CustomGraphicsMesh was present after native reopen", live_graphics=live_graphics,
              reopened_groups=reopened_graphics, live_after_reopen=live_after_reopen) if live_graphics and reopened_graphics else
        {"status": "not_verified", "detail": "The reopened archive did not preserve the display-only overlay. Live creation is measured separately.",
         "live_graphics": live_graphics, "reopened_groups": reopened_graphics, "live_after_reopen": live_after_reopen}
    )
    children = root.occurrences.count
    checks["hybrid_assembly"] = _mark(children == len(roles) == 3 and all(
        checks[name]["status"] == "pass" for name in ("native_solid", "native_surface", "mesh_body")),
        "Same reopened F3D contains separately typed editable solid, open surface and visible observed mesh occurrences",
        occurrence_count=children, roles=sorted(roles))
    return checks


def _open_design(app, options):
    document = app.importManager.importToNewDocument(options)
    if not document:
        raise RuntimeError("Fusion did not reopen the artifact")
    design = document.products.itemByProductType("DesignProductType")
    if not design:
        document.close(False)
        raise RuntimeError("Reopened artifact had no Fusion Design product")
    return document, design


def _step_check(app, path, specification):
    options = app.importManager.createSTEPImportOptions(str(path))
    doc, design = _open_design(app, options)
    try:
        root = design.rootComponent
        bodies = [root.bRepBodies.item(i) for i in range(root.bRepBodies.count)]
        for index in range(root.allOccurrences.count):
            component = root.allOccurrences.item(index)
            bodies.extend(component.bRepBodies.item(i) for i in range(component.bRepBodies.count))
        solid = [body for body in bodies if body.isSolid]
        if len(solid) != 1:
            return _mark(False, "Reopened STEP did not contain one solid")
        box = _bounds(solid[0])
        dimensions = [box[index + 3] - box[index] for index in range(3)]
        expected = [specification[key] for key in ("width_mm", "depth_mm", "height_mm")]
        volume = solid[0].volume * 1000
        return _mark(_close_enough(dimensions, expected) and math.isclose(volume, math.prod(expected), rel_tol=1e-6),
                     "Reopened STEP and independently measured the exported native-solid subset",
                     export_scope="native_solid_only", extents_mm=dimensions, volume_mm3=volume)
    finally:
        doc.close(False)


def _artifact(path, kind):
    return {"relative_path": path.name, "kind": kind, "sha256": _digest(path)}


def _publish(path, result):
    blob = (json.dumps(result, ensure_ascii=False, allow_nan=False, indent=2) + "\n").encode("utf-8")
    with NamedTemporaryFile(dir=path.parent, delete=False) as stream:
        temporary = Path(stream.name)
        stream.write(blob)
    try:
        os.link(temporary, path)
    finally:
        temporary.unlink(missing_ok=True)


def process_job(job_path, app, core, fusion):
    path = Path(job_path).resolve(strict=True)
    job, mesh_path = _verified_job(path)
    folder = path.parent
    archive, step, result_path = (folder / name for name in ("model.f3d", "solid.step", "result.json"))
    if any(item.exists() or item.is_symlink() for item in (archive, step, result_path)):
        raise FileExistsError("Fusion M2 attempt already has outputs")
    with (folder / ".host.lock").open("x", encoding="utf-8") as lock:
        lock.write(job["job_digest"] + "\n")
    result = {key: job[key] for key in ("target", "attempt_id", "job_digest")}
    result.update(host_version=app.version, status="failed", readback="not_reopened", checks={}, artifacts=[], diagnostics=[])
    doc, reopened = None, None
    try:
        mesh_expected = _stl_summary(mesh_path)
        doc = app.documents.add(core.DocumentTypes.FusionDesignDocumentType)
        design = doc.products.itemByProductType("DesignProductType")
        solid, mesh = _build(core, fusion, design, job, mesh_path)
        live_graphics = None
        try:
            live_graphics = _graphics(fusion, design.rootComponent, mesh)
        except Exception as error:
            result["diagnostics"].append(f"Custom graphics: {type(error).__name__}: {error}")
        exporter = design.exportManager
        if not exporter.execute(exporter.createFusionArchiveExportOptions(str(archive))) or not archive.is_file():
            raise RuntimeError("Fusion failed to save local F3D")
        try:
            if not exporter.execute(exporter.createSTEPExportOptions(str(step), solid)) or not step.is_file():
                raise RuntimeError("Fusion did not create the solid STEP")
        except Exception as error:
            result["diagnostics"].append(f"STEP export: {type(error).__name__}: {error}")
        reopened, native = _open_design(app, app.importManager.createFusionArchiveImportOptions(str(archive)))
        result["readback"] = "reopened_native"
        result["checks"].update(_readback(core, fusion, native, job, mesh_expected, live_graphics))
        result["artifacts"].append(_artifact(archive, "native"))
        if step.is_file() and step.stat().st_size:
            result["artifacts"].append(_artifact(step, "step"))
            try:
                result["checks"]["step_export"] = _step_check(app, step, job["solid"])
            except Exception as error:
                result["checks"]["step_export"] = _mark(False, f"STEP reopen error: {type(error).__name__}: {error}")
        statuses = [item["status"] for item in result["checks"].values()]
        if statuses.count("pass") == len(OPERATIONS):
            result["status"] = "ok"
        elif "pass" in statuses:
            result["status"] = "partial"
    except Exception as error:
        result["diagnostics"].append(f"{type(error).__name__}: {error}")
    finally:
        for document in (reopened, doc):
            if document:
                try:
                    document.close(False)
                except Exception as error:
                    result["diagnostics"].append(f"Closing attempt document: {type(error).__name__}: {error}")
    for operation in OPERATIONS:
        result["checks"].setdefault(operation, {"status": "not_verified", "detail": "No corresponding reopen evidence"})
    _publish(result_path, result)
    return result


def run(_context):
    import adsk.core as core
    import adsk.fusion as fusion

    app = core.Application.get()
    ui = app.userInterface
    try:
        picker = ui.createFileDialog()
        picker.title = "Select the M2 Fusion native job"
        picker.filter = "M2 job (*.json)"
        if picker.showOpen() == core.DialogResults.DialogOK:
            result = process_job(picker.filename, app, core, fusion)
            ui.messageBox(f"Fusion M2 attempt: {result['status']}\nSee result.json.")
    except Exception as error:
        ui.messageBox(f"Fusion M2 attempt failed to start:\n{type(error).__name__}: {error}")
