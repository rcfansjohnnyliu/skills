"""Native Fusion script and installer. The copied script only needs Fusion's Python API."""

import hashlib
import json
import math
import os
from pathlib import Path
import re
import tempfile


SCRIPT_NAME = "CadEngineeringAgentFusion"
ATTRIBUTE_GROUP = "CAD Engineering Agent MDS"
ARCHIVE_NAME = "model.f3d"
RESULT_NAME = "result.json"
CLAIM_NAME = "fusion.claim"
MEASUREMENT_VERSION = "0.2"


def install_script(destination: Path) -> Path:
    """Create an importable Scripts and Add-Ins bundle inside destination."""
    source = Path(__file__)
    script = source.read_bytes()
    manifest = source.with_name(f"{SCRIPT_NAME}.manifest").read_bytes()
    bundle = Path(destination).resolve() / SCRIPT_NAME
    if bundle.is_dir():
        script_path = bundle / f"{SCRIPT_NAME}.py"
        manifest_path = bundle / f"{SCRIPT_NAME}.manifest"
        if (script_path.is_file() and script_path.read_bytes() == script
                and manifest_path.is_file() and manifest_path.read_bytes() == manifest):
            return bundle
        raise FileExistsError(f"Fusion bundle already exists with different contents: {bundle}")
    bundle.mkdir(parents=True)
    (bundle / f"{SCRIPT_NAME}.py").write_bytes(script)
    (bundle / f"{SCRIPT_NAME}.manifest").write_bytes(manifest)
    return bundle


def _load_job(path):
    job = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(job, dict) or job.get("schema_version") != "0.1" or job.get("target") != "fusion":
        raise ValueError("Select a Fusion V0.1 native job JSON file.")
    digest, mds = job.get("mds_sha256"), job.get("mds")
    if not isinstance(digest, str) or not re.fullmatch(r"[0-9a-f]{64}", digest):
        raise ValueError("Fusion job has an invalid MDS digest.")
    if not isinstance(mds, dict) or mds.get("schema_version") != "0.1" or mds.get("units") != "mm":
        raise ValueError("Fusion job requires a V0.1 MDS in millimetres.")
    payload = json.dumps(mds, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)
    if hashlib.sha256(payload.encode("utf-8")).hexdigest() != digest:
        raise ValueError("Fusion job MDS digest does not match its contents.")
    attempt_id = job.get("attempt_id")
    if "attempt_id" in job and (not isinstance(attempt_id, str) or not attempt_id):
        raise ValueError("Fusion job has an invalid attempt identifier.")
    return digest, mds, attempt_id


def _transform(core, specification):
    matrix = core.Matrix3D.create()
    if not matrix.setToRotation(
        math.radians(specification.get("rotation_deg", 0.0) % 360.0),
        core.Vector3D.create(0, 0, 1),
        core.Point3D.create(0, 0, 0),
    ):
        raise RuntimeError("Fusion could not initialize an occurrence rotation.")
    matrix.translation = core.Vector3D.create(*(value / 10.0 for value in specification["translation"]))
    return matrix


def _profile_sketch(core, component, profile, holes, label):
    sketch = component.sketches.add(component.xYConstructionPlane)
    sketch.name = label
    curves = sketch.sketchCurves
    kind = profile["kind"]
    point = core.Point3D.create
    if kind == "rectangle":
        half_width = profile["width"] / 20.0
        half_depth = profile["depth"] / 20.0
        curves.sketchLines.addTwoPointRectangle(point(-half_width, -half_depth, 0), point(half_width, half_depth, 0))
    elif kind == "circle":
        curves.sketchCircles.addByCenterRadius(point(0, 0, 0), profile["diameter"] / 20.0)
    elif kind == "polygon":
        points = [point(x/10.0, y/10.0, 0) for x,y in profile["vertices"]]
        for start, end in zip(points, points[1:]+points[:1]):
            curves.sketchLines.addByTwoPoints(start, end)
    else:
        raise ValueError(f"Unsupported Fusion profile: {kind}")
    for hole in holes:
        x, y = hole["center"]
        curves.sketchCircles.addByCenterRadius(point(x / 10.0, y / 10.0, 0), hole["diameter"] / 20.0)

    profiles = sketch.profiles
    candidates = (profiles.item(index) for index in range(profiles.count))
    selected = [candidate for candidate in candidates if candidate.profileLoops.count == len(holes) + 1]
    if len(selected) != 1 or profiles.count != len(holes) + 1:
        raise RuntimeError(f"Fusion did not produce the required closed outer profile and openings for {label}.")
    return sketch, selected[0]


def _extrude(core, fusion, component, profile, height, operation, name, *, offset=0, taper=None):
    extrudes = component.features.extrudeFeatures
    extrusion = extrudes.createInput(profile, operation)
    distance = core.ValueInput.createByReal(height / 10.0)
    extent = fusion.DistanceExtentDefinition.create(distance)
    args = (extent, fusion.ExtentDirections.PositiveExtentDirection)
    if taper is not None:
        args += (core.ValueInput.createByReal(taper),)
    if not extrusion or not extrusion.setOneSideExtent(*args):
        raise RuntimeError(f"Fusion could not define the extrusion for {name}.")
    if offset:
        extrusion.startExtent = fusion.OffsetStartDefinition.create(core.ValueInput.createByReal(offset/10))
    feature = extrudes.add(extrusion)
    if not feature or feature.bodies.count != 1:
        raise RuntimeError(f"Fusion did not create one body for {name}.")
    feature.name = name
    return feature


def _part_feature(core, fusion, component, part):
    part_id = part["id"]
    if not component.attributes.add(ATTRIBUTE_GROUP, "part", part_id):
        raise RuntimeError(f"Fusion could not store the identity of part {part_id}.")
    if "axial_features" in part:
        _section_features(core, fusion, component, part)
        return
    if "edge_finish" in part:
        _revolve_end(core, fusion, component, part)
        return
    sketch, profile = _profile_sketch(core, component, part["profile"], part.get("holes", []), f"{part_id} profile")
    feature = _extrude(core, fusion, component, profile, part["height"],
                       fusion.FeatureOperations.NewBodyFeatureOperation, f"{part_id} extrusion")
    feature.bodies.item(0).name = part_id
    sketch.isLightBulbOn = False


def _revolve_end(core, fusion, component, part):
    finish, height = part["edge_finish"], part["height"]
    radius, size = part["profile"]["diameter"]/2, finish["size"]
    bore = radius-size
    shoulder = height-size
    sketch = component.sketches.add(component.xZConstructionPlane)
    sketch.name = "MDS Radial Profile"

    def point(radial, z):
        if finish["end"] == "lower":
            z = height-z
        return sketch.modelToSketchSpace(core.Point3D.create(radial/10, 0, z/10))

    lines = sketch.sketchCurves.sketchLines
    for a, b in [((0,0),(radius,0)), ((radius,0),(radius,shoulder)), ((bore,height),(0,height)),
                 ((0,height),(0,0))]:
        lines.addByTwoPoints(point(*a), point(*b))
    if finish["kind"] == "fillet":
        diagonal = size/math.sqrt(2)
        sketch.sketchCurves.sketchArcs.addByThreePoints(
            point(radius, shoulder), point(bore+diagonal, shoulder+diagonal), point(bore, height),
        )
    else:
        lines.addByTwoPoints(point(radius, shoulder), point(bore, height))
    revolves = component.features.revolveFeatures
    definition = revolves.createInput(sketch.profiles.item(0), component.zConstructionAxis,
                                      fusion.FeatureOperations.NewBodyFeatureOperation)
    if not definition.setAngleExtent(False, core.ValueInput.createByReal(math.tau)):
        raise RuntimeError("Fusion could not configure the end-finish revolve")
    feature = revolves.add(definition)
    if not feature or feature.bodies.count != 1:
        raise RuntimeError("Fusion did not create the end-finish revolve")
    feature.name = "MDS End Revolve"
    sketch.isLightBulbOn = False


def _section_features(core, fusion, component, part):
    level = 0
    operations = fusion.FeatureOperations
    for section in part["axial_features"]:
        key, height = section["id"], section["height"]
        plain = [hole for hole in section["holes"] if "end_diameter" not in hole]
        sketch, profile = _profile_sketch(core, component, section["profile"], plain, f"{key} profile")
        _extrude(core, fusion, component, profile, height, operations.NewBodyFeatureOperation
                 if not level else operations.JoinFeatureOperation, f"MDS Section {key}", offset=level)
        sketch.isLightBulbOn = False
        for index, hole in enumerate(hole for hole in section["holes"] if "end_diameter" in hole):
            cutter = component.sketches.add(component.xYConstructionPlane)
            label = f"MDS Taper {key} {index+1}"
            cutter.name = f"{label} profile"
            x,y = hole["center"]
            cutter.sketchCurves.sketchCircles.addByCenterRadius(core.Point3D.create(x/10,y/10,0), hole["diameter"]/20)
            angle = math.atan((hole["end_diameter"]-hole["diameter"])/(2*height))
            _extrude(core, fusion, component, cutter.profiles.item(0), height,
                     operations.CutFeatureOperation, label, offset=level, taper=angle)
            cutter.isLightBulbOn = False
        level += height


def _build_model(core, fusion, design, mds):
    design.designType = fusion.DesignTypes.ParametricDesignType
    root = design.rootComponent
    if not root.attributes.add(ATTRIBUTE_GROUP, "design", mds["name"]):
        raise RuntimeError("Fusion could not store the MDS design name.")
    instances = mds["occurrences"]
    if not instances:
        _part_feature(core, fusion, root, mds["parts"][0])
        return

    parts = {part["id"]: part for part in mds["parts"]}
    components = {}
    for specification in instances:
        part_id = specification["part"]
        matrix = _transform(core, specification)
        if part_id in components:
            occurrence = root.occurrences.addExistingComponent(components[part_id], matrix)
        else:
            occurrence = root.occurrences.addNewComponent(matrix)
            if occurrence:
                component = occurrence.component
                component.name = part_id
                _part_feature(core, fusion, component, parts[part_id])
                components[part_id] = component
        if not occurrence:
            raise RuntimeError(f"Fusion could not create occurrence {specification['id']}.")
        if not occurrence.attributes.add(ATTRIBUTE_GROUP, "occurrence", specification["id"]):
            raise RuntimeError(f"Fusion could not store the identity of occurrence {specification['id']}.")


def _required_attribute(native, kind):
    attribute = native.attributes.itemByName(ATTRIBUTE_GROUP, kind)
    if not attribute or not attribute.value:
        raise RuntimeError(f"Reopened Fusion archive is missing an MDS {kind} identifier.")
    return attribute.value


def _items(collection):
    return (collection.item(index) for index in range(collection.count))


def _axial(direction):
    return math.hypot(direction.x, direction.y) <= 1e-8 and math.isclose(abs(direction.z), 1, abs_tol=1e-8)


def _end_loops(core, face):
    outer = None
    holes = {}
    for loop in _items(face.loops):
        edges = list(_items(loop.edges))
        if loop.isOuter and len(edges) >= 3 and all(core.Line3D.cast(edge.geometry) for edge in edges):
            outer = ("straight_profile", len(edges))
            continue
        if len(edges) != 1:
            raise RuntimeError("Fusion end face has a loop outside the supported rectangle/circle profiles.")
        edge = edges[0]
        adjacent = [(side.tempId, cylinder) for side in _items(edge.faces)
                    if (cylinder := core.Cylinder.cast(side.geometry)) is not None]
        if len(adjacent) != 1 or not _axial(adjacent[0][1].axis):
            raise RuntimeError("Fusion end face is missing the axial cylinder adjacent to a round loop.")
        face_id, cylinder = adjacent[0]
        if loop.isOuter:
            outer = ("circle", face_id, cylinder.radius * 20.0)
        else:
            holes[face_id] = {"center_mm": [cylinder.origin.x * 10.0, cylinder.origin.y * 10.0],
                              "diameter_mm": cylinder.radius * 20.0}
    if outer is None:
        raise RuntimeError("Fusion end face is missing its outer loop.")
    return outer, holes


def _read_profile(core, body, bounds_mm):
    cap_faces = []
    for face in _items(body.faces):
        plane = core.Plane.cast(face.geometry)
        if plane is not None and _axial(plane.normal):
            cap_faces.append((face.pointOnFace.z * 10.0, face))
    if len(cap_faces) != 2:
        raise RuntimeError("Fusion extrusion did not reopen with two planar end faces.")
    cap_faces.sort(key=lambda cap: cap[0])
    if any(not math.isclose(measured, expected, abs_tol=1e-5, rel_tol=0)
           for (measured, _), expected in zip(cap_faces, (bounds_mm[2], bounds_mm[5]))):
        raise RuntimeError("Fusion end faces do not coincide with the Z extents of the solid.")
    (first_outer, first_holes), (second_outer, second_holes) = (
        _end_loops(core, face) for _, face in cap_faces
    )
    # An inner loop on each cap must join the same cylinder, proving a through hole.
    if first_outer != second_outer or first_holes.keys() != second_holes.keys():
        raise RuntimeError("Fusion end faces do not share their profile and through-hole cylinders.")
    if first_outer[0] == "circle":
        dimensions = {"diameter": first_outer[2]}
    else:
        dimensions = {"width": bounds_mm[3] - bounds_mm[0], "depth": bounds_mm[4] - bounds_mm[1]}
    holes = sorted(first_holes.values(), key=lambda hole: (*hole["center_mm"], hole["diameter_mm"]))
    return dimensions, holes


def _read_features(fusion, component):
    sketches, extrudes = component.sketches, component.features.extrudeFeatures
    if sketches.count != 1 or extrudes.count != 1:
        raise RuntimeError("Reopened Fusion part must retain one sketch and one extrusion.")
    sketch, extrude = sketches.item(0), extrudes.item(0)
    healthy = fusion.FeatureHealthStates.HealthyFeatureHealthState
    if sketch.healthState != healthy or extrude.healthState != healthy or extrude.isSuppressed:
        raise RuntimeError("Reopened Fusion sketch or extrusion is unhealthy or suppressed.")
    extent = fusion.DistanceExtentDefinition.cast(extrude.extentOne)
    if not extent or not extent.distance:
        raise RuntimeError("Reopened Fusion extrusion does not retain a parametric distance.")
    features = [{"name": sketch.name, "kind": "sketch"}, {"name": extrude.name, "kind": "extrude"}]
    return features, extent.distance.value * 10.0


def _read_part(core, fusion, component, part_id, *, axial=False, radial=False):
    bodies = component.bRepBodies
    if bodies.count != 1 or component.occurrences.count:
        raise RuntimeError(f"Reopened Fusion part {part_id} must have one body and no child occurrences.")
    body = bodies.item(0)
    if not body.isSolid:
        raise RuntimeError(f"Reopened Fusion body {part_id} is not solid.")
    bounds = body.preciseBoundingBox
    bounds_mm = [value * 10.0 for point in (bounds.minPoint, bounds.maxPoint) for value in point.asArray()]
    volume_mm3 = body.volume * 1000.0
    physical = body.getPhysicalProperties(fusion.CalculationAccuracy.VeryHighCalculationAccuracy)
    centroid_mm = [value * 10.0 for value in physical.centerOfMass.asArray()]
    if volume_mm3 <= 0 or not all(map(math.isfinite, (*bounds_mm, volume_mm3, *centroid_mm))):
        raise RuntimeError(f"Reopened Fusion part {part_id} returned invalid solid measurements.")
    report = {"bounds_mm": bounds_mm, "volume_mm3": volume_mm3, "centroid_mm": centroid_mm, "solid_count": bodies.count}
    if axial:
        report.update(_read_sections(fusion, component))
    elif radial:
        revolves = component.features.revolveFeatures
        if revolves.count != 1 or revolves.item(0).healthState != fusion.FeatureHealthStates.HealthyFeatureHealthState:
            raise RuntimeError("Reopened Fusion part has no healthy native revolve")
        report.update(holes=[], features=[{"name": revolves.item(0).name, "kind": "revolve"}],
                      dimensions_mm={"diameter": bounds_mm[3]-bounds_mm[0], "height": bounds_mm[5]-bounds_mm[2]})
    else:
        dimensions, holes = _read_profile(core, body, bounds_mm)
        features, dimensions["height"] = _read_features(fusion, component)
        report.update(holes=holes, features=features, dimensions_mm=dimensions)
    return report


def _read_sections(fusion, component):
    sections = {}
    features = []
    for extrude in _items(component.features.extrudeFeatures):
        if extrude.isSuppressed or extrude.healthState != fusion.FeatureHealthStates.HealthyFeatureHealthState:
            raise RuntimeError(f"Unhealthy axial Fusion feature {extrude.name}")
        extent = fusion.DistanceExtentDefinition.cast(extrude.extentOne)
        if not extent:
            raise RuntimeError(f"Missing editable distance for {extrude.name}")
        sections[extrude.name] = extent.distance.value*10.0
        features.append({"name": extrude.name, "kind": "extrude"})
    return {"holes": [], "features": features, "section_depths_mm": sections}


def _read_occurrence(occurrence, part_id):
    transform = occurrence.transform2
    radians = math.atan2(transform.getCell(1, 0), transform.getCell(0, 0))
    cosine, sine = math.cos(radians), math.sin(radians)
    planar = ((cosine, -sine, 0), (sine, cosine, 0), (0, 0, 1))
    if any(not math.isclose(transform.getCell(row, column), value, abs_tol=1e-8)
           for row, values in enumerate(planar) for column, value in enumerate(values)):
        raise RuntimeError("Reopened Fusion occurrence has an unexpected non-Z rotation or scale.")
    translation_mm = [value * 10.0 for value in transform.translation.asArray()]
    if not all(map(math.isfinite, translation_mm)):
        raise RuntimeError("Reopened Fusion occurrence returned an invalid translation.")
    return {"part": part_id, "translation_mm": translation_mm, "rotation_deg": math.degrees(radians)}


def _read_model(core, fusion, design, mds):
    root = design.rootComponent
    if not mds["occurrences"]:
        part_id = _required_attribute(root, "part")
        definition = mds["parts"][0]
        return {part_id: _read_part(core, fusion, root, part_id, axial="axial_features" in definition,
                                    radial="edge_finish" in definition)}, {}

    if root.bRepBodies.count:
        raise RuntimeError("Reopened Fusion assembly has unexpected bodies in its root component.")
    parts, instances = {}, {}
    for index in range(root.occurrences.count):
        occurrence = root.occurrences.item(index)
        component = occurrence.component
        part_id = _required_attribute(component, "part")
        occurrence_id = _required_attribute(occurrence, "occurrence")
        if occurrence_id in instances:
            raise RuntimeError(f"Reopened Fusion archive contains duplicate occurrences with id {occurrence_id}.")
        definition = next(part for part in mds["parts"] if part["id"] == part_id)
        measurement = _read_part(core, fusion, component, part_id, axial="axial_features" in definition,
                                 radial="edge_finish" in definition)
        if part_id in parts and parts[part_id] != measurement:
            raise RuntimeError(f"Reopened Fusion part {part_id} has conflicting native measurements.")
        parts[part_id] = measurement
        instances[occurrence_id] = _read_occurrence(occurrence, part_id)
    return parts, instances


def _build_archive(app, core, fusion, mds, archive, *, surface=None):
    doc = app.documents.add(core.DocumentTypes.FusionDesignDocumentType)
    if not doc:
        raise RuntimeError("Fusion could not open a new design document.")
    reopened = None
    try:
        design = doc.products.itemByProductType("DesignProductType")
        if not design:
            raise RuntimeError("Fusion's new document did not contain a Design product.")
        _build_model(core, fusion, design, mds)
        export = design.exportManager
        options = export.createFusionArchiveExportOptions(str(archive))
        if not options or not export.execute(options) or not archive.is_file() or archive.stat().st_size == 0:
            raise RuntimeError("Fusion failed to write the F3D archive.")

        manager = app.importManager
        options = manager.createFusionArchiveImportOptions(str(archive))
        if not options:
            raise RuntimeError("Fusion could not prepare the F3D archive for readback.")
        reopened = manager.importToNewDocument(options)
        reopened_design = reopened.products.itemByProductType("DesignProductType") if reopened else None
        if not reopened_design:
            raise RuntimeError("Fusion did not reopen the F3D archive as a Design product.")
        readings = _read_model(core, fusion, reopened_design, mds)
        if surface is not None:
            exporter = reopened_design.exportManager
            options = exporter.createSTLExportOptions(reopened_design.rootComponent, str(surface))
            options.isBinaryFormat = True
            options.surfaceDeviation = 0.001
            options.normalDeviation = math.radians(4)
            if not exporter.execute(options) or not surface.is_file() or not surface.stat().st_size:
                raise RuntimeError("Fusion did not export the reopened body's STL")
        return readings
    finally:
        try:
            if reopened and not reopened.close(False):
                raise RuntimeError("Fusion could not close the temporary reopened design.")
        finally:
            if not doc.close(False):
                raise RuntimeError("Fusion could not close its temporary construction document.")


def _publish_result(path, result):
    contents = json.dumps(result, ensure_ascii=False, allow_nan=False, indent=2) + "\n"
    stream = tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent, delete=False)
    temporary = Path(stream.name)
    try:
        with stream:
            stream.write(contents)
        os.replace(temporary, path)
    finally:
        temporary.unlink(missing_ok=True)


def _revise_archive(app, core, fusion, mds, archive, revision):
    source = Path(revision["path"]).resolve(strict=True)
    if source.suffix.lower() != ".f3d" or _archive_sha256(source) != revision["sha256"]:
        raise ValueError("Fusion native revision source artifact differs from the verified file")
    manager = app.importManager
    doc = manager.importToNewDocument(manager.createFusionArchiveImportOptions(str(source)))
    if not doc:
        raise RuntimeError("Fusion could not open the verified native revision source")
    part_id = mds["parts"][0]["id"]
    try:
        design = doc.products.itemByProductType("DesignProductType")
        before = _read_model(core, fusion, design, mds)[0][part_id]
        if not math.isclose(before["dimensions_mm"]["height"], revision["before_height_mm"], abs_tol=1e-4):
            raise RuntimeError("Fusion source extrusion differs from the baseline MDS")
        extrusion = design.rootComponent.features.extrudeFeatures.item(0)
        extent = fusion.DistanceExtentDefinition.cast(extrusion.extentOne)
        extent.distance.expression = f"{mds['parts'][0]['height']:.17g} mm"
        if not design.computeAll():
            raise RuntimeError("Fusion failed to recompute the revised native timeline")
        exporter = design.exportManager
        if not exporter.execute(exporter.createFusionArchiveExportOptions(str(archive))):
            raise RuntimeError("Fusion failed to export the updated native part")
    finally:
        doc.close(False)
    reopened = manager.importToNewDocument(manager.createFusionArchiveImportOptions(str(archive)))
    if not reopened:
        raise RuntimeError("Fusion could not reopen the updated native archive")
    try:
        design = reopened.products.itemByProductType("DesignProductType")
        parts, occurrences = _read_model(core, fusion, design, mds)
        after = parts[part_id]
        if before["features"] != after["features"]:
            raise RuntimeError("Fusion feature list changed during the dimension edit")
        update = {
            "source_sha256": revision["sha256"], "feature": after["features"][-1]["name"],
            "before_height_mm": before["dimensions_mm"]["height"],
            "after_height_mm": after["dimensions_mm"]["height"],
            "before_geometry": before, "after_geometry": after,
        }
        return parts, occurrences, update
    finally:
        reopened.close(False)


def _archive_sha256(archive):
    digest = hashlib.sha256()
    with archive.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def process_job(job_path, app, core, fusion):
    """Execute a CLI-generated native job exactly once per attempt directory."""
    job_path = Path(job_path).resolve(strict=True)
    digest, mds, attempt_id = _load_job(job_path)
    folder = job_path.parent
    archive, result_path = folder / ARCHIVE_NAME, folder / RESULT_NAME
    if any(path.exists() or path.is_symlink() for path in (archive, result_path)):
        raise FileExistsError("Fusion attempt already has an archive or result. Prepare a new attempt.")
    try:
        with (folder / CLAIM_NAME).open("x", encoding="utf-8") as claim:
            claim.write(f"{digest}\n")
    except FileExistsError as exc:
        raise FileExistsError("Fusion attempt was already claimed. Prepare a new attempt if it did not finish.") from exc

    result = {"target": "fusion", "mds_sha256": digest}
    if attempt_id is not None:
        result["attempt_id"] = attempt_id
    try:
        options = json.loads(job_path.read_text(encoding="utf-8"))
        revision = options.get("revision")
        if revision is None:
            if options.get("export_surface"):
                surface = folder / "mesh.stl"
                if surface.exists() or surface.is_symlink():
                    raise FileExistsError("Fusion STL already exists")
                parts, occurrences = _build_archive(app, core, fusion, mds, archive, surface=surface)
                result["surface_sha256"] = _archive_sha256(surface)
            else:
                parts, occurrences = _build_archive(app, core, fusion, mds, archive)
        else:
            parts, occurrences, update = _revise_archive(app, core, fusion, mds, archive, revision)
            result["parameter_update"] = update
        result.update(
            host_version=app.version, artifacts=[ARCHIVE_NAME], artifact_sha256={ARCHIVE_NAME: _archive_sha256(archive)},
            parts=parts, occurrences=occurrences, measurement_version=MEASUREMENT_VERSION, readback="reopened_native",
        )
    except Exception as exc:
        result["error"] = f"{type(exc).__name__}: {exc}"
    _publish_result(result_path, result)
    return result


def run(_context):
    """Entry point called inside Fusion by Scripts and Add-Ins."""
    import adsk.core as core
    import adsk.fusion as fusion

    app = core.Application.get()
    ui = app.userInterface
    try:
        picker = ui.createFileDialog()
        picker.title = "Select a CAD Engineering Agent Fusion job"
        picker.filter = "JSON job files (*.json)"
        picker.isMultiSelectEnabled = False
        if picker.showOpen() != core.DialogResults.DialogOK:
            return
        result = process_job(picker.filename, app, core, fusion)
        if "error" in result:
            ui.messageBox(f"Fusion job failed. See result.json in the attempt directory.\n\n{result['error']}")
        else:
            ui.messageBox(f"Fusion archive and native measurements created in:\n{Path(picker.filename).parent}")
    except Exception as exc:
        ui.messageBox(f"Cannot run Fusion job.\n\n{type(exc).__name__}: {exc}")
