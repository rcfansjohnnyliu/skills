"""Recognize bounded prismatic geometry in a watertight Open3D triangle mesh."""

from collections import Counter, defaultdict
import hashlib
import json
import math
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from .geometry import verify_geometry
from .mds import SCHEMA_VERSION, validate
from .pose import recover_pose


_UNIT_SCALE_MM = {"mm": 1.0, "cm": 10.0, "m": 1000.0, "in": 25.4}
_MESH_TYPES = {".stl", ".ply", ".obj"}
_HEIGHT_FRACTIONS = (0.25, 0.5, 0.75)


def _file_digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def _open3d_read(o3d, path):
    with o3d.utility.VerbosityContextManager(o3d.utility.VerbosityLevel.Error):
        return o3d.io.read_triangle_mesh(str(path), enable_post_processing=False)


def _read_unicode_temp(o3d, alias):
    # The subprocess inherits the Unicode working directory through Python's
    # Windows process API. Only the ASCII basename reaches Open3D's file API.
    loader = """
import json
import sys
sys.path[:] = json.loads(sys.argv[2])
import numpy as np
import open3d as o3d
with o3d.utility.VerbosityContextManager(o3d.utility.VerbosityLevel.Error):
    mesh = o3d.io.read_triangle_mesh(sys.argv[1], enable_post_processing=False)
np.savez('arrays.npz', vertices=np.asarray(mesh.vertices), triangles=np.asarray(mesh.triangles))
"""
    import numpy as np

    try:
        process = subprocess.run(
            [sys.executable, "-B", "-c", loader, alias.name,
             json.dumps([os.path.abspath(path) for path in sys.path])],
            cwd=alias.parent, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=180,
        )
    except subprocess.TimeoutExpired as exc:
        raise RuntimeError("Open3D reader timed out while opening the mesh snapshot") from exc
    if process.returncode:
        diagnostic = (process.stderr.strip() or process.stdout.strip())[-1000:]
        raise RuntimeError(f"Open3D could not read the mesh snapshot: {diagnostic}")
    with np.load(alias.parent / "arrays.npz", allow_pickle=False) as values:
        return o3d.geometry.TriangleMesh(
            o3d.utility.Vector3dVector(values["vertices"]), o3d.utility.Vector3iVector(values["triangles"]),
        )


def _read_mesh(o3d, source, fingerprint):
    if os.name != "nt" or str(source).isascii():
        return _open3d_read(o3d, source)
    # Open3D 0.19 on Windows can reject non-ASCII file names (Open3D #7336).
    with tempfile.TemporaryDirectory(prefix="cad-agent-mesh-") as folder:
        alias = Path(folder) / f"mesh{source.suffix.lower()}"
        shutil.copyfile(source, alias)
        if _file_digest(alias) != fingerprint:
            raise ValueError("Mesh source changed while creating the reader snapshot")
        if str(alias).isascii():
            return _open3d_read(o3d, alias)
        return _read_unicode_temp(o3d, alias)


def analyze_mesh(path: str | Path, *, units: str = "mm", tolerance_mm: float = 0.1) -> dict:
    """Read a mesh and report fitted features and canonical candidate MDS, if supported.

    The source must describe a closed single solid. Fit in a recovered
    right-handed frame and report how the candidate is centered and posed.
    """
    if units not in _UNIT_SCALE_MM:
        raise ValueError("Mesh units must be mm, cm, m or in")
    if isinstance(tolerance_mm, bool) or not isinstance(tolerance_mm, (int, float)):
        raise ValueError("Mesh tolerance must be a positive finite number of millimeters")
    try:
        tolerance_mm = float(tolerance_mm)
    except OverflowError as exc:
        raise ValueError("Mesh tolerance must be a positive finite number of millimeters") from exc
    if not math.isfinite(tolerance_mm) or tolerance_mm <= 0:
        raise ValueError("Mesh tolerance must be a positive finite number of millimeters")
    source = Path(path).resolve(strict=True)
    if not source.is_file() or source.suffix.lower() not in _MESH_TYPES:
        raise ValueError("Mesh source must be an STL, PLY or OBJ file")
    try:
        import open3d as o3d
    except (ImportError, OSError) as exc:
        raise RuntimeError("Open3D is unavailable. Install cad-engineering-agent[reconstruction] "
                           "in a Python environment supported by Open3D 0.19") from exc

    fingerprint = _file_digest(source)
    mesh = _read_mesh(o3d, source, fingerprint)
    if _file_digest(source) != fingerprint:
        raise ValueError("Mesh source changed during reading")
    result = {
        "source": str(source), "source_sha256": fingerprint, "units": units,
        "tolerance_mm": float(tolerance_mm), "open3d_version": o3d.__version__,
        "recognized": False, "issues": [], "mds": None,
        "planes": [], "cylinders": [], "holes": [], "sections": [],
    }
    if not mesh.has_triangles():
        result["issues"].append("Open3D could not read a triangle surface from the mesh file")
        return result

    mesh.remove_duplicated_vertices()
    mesh.remove_unreferenced_vertices()
    result["mesh"] = {"vertices": len(mesh.vertices), "triangles": len(mesh.triangles)}
    if not mesh.is_watertight() or not mesh.is_orientable():
        result["issues"].append("The mesh must be watertight, orientable and free of self-intersections")
        return result
    _, component_counts, _ = mesh.cluster_connected_triangles()
    if len(component_counts) != 1:
        result["issues"].append("The mesh must contain one edge-connected solid surface")
        return result

    scale = _UNIT_SCALE_MM[units]
    vertices = [tuple(float(coordinate) * scale for coordinate in point) for point in mesh.vertices]
    triangles = [tuple(int(index) for index in triangle) for triangle in mesh.triangles]
    try:
        features = recover_pose(vertices, triangles, tolerance_mm, _recognize_geometry)
        part = {"id": "reconstructed", "profile": features["profile"],
                "height": features["height_mm"], "holes": features["holes"]}
        if "axial_features" in features:
            part["axial_features"] = features["axial_features"]
        if "edge_finish" in features:
            part["edge_finish"] = features["edge_finish"]
        model = validate({
            "schema_version": SCHEMA_VERSION,
            "units": "mm",
            "name": source.stem.strip() or "Reconstructed part",
            "parts": [part],
            "occurrences": [],
            "evidence": [{
                "source": str(source),
                "note": (f"Open3D source SHA-256 {fingerprint}. Source units {units}. "
                         f"Prismatic contour fit at {tolerance_mm:g} mm tolerance. "
                         f"Mechanical frame: {features['pose']['method']}. "
                         "The candidate is centered with its base at local Z=0."),
                "status": "estimated",
            }],
        })
        geometry = verify_geometry(model)
        if not geometry["passed"]:
            raise ValueError(f"Fitted geometry failed MDS verification: {', '.join(geometry['checks']['errors'])}")
    except (ValueError, OverflowError) as exc:
        result["issues"].append(str(exc))
        return result
    return {**result, **features, "recognized": True, "mds": model}


def _edges(triangle):
    first, second, third = triangle
    return ((first, second), (second, third), (third, first))


def _cycles(edges, points):
    graph = defaultdict(set)
    for start, end in edges:
        graph[start].add(end)
        graph[end].add(start)
    if not graph or any(len(neighbors) != 2 for neighbors in graph.values()):
        raise ValueError("Cap or section contours are open or branched")

    remaining = set(graph)
    cycles = []
    while remaining:
        first = min(remaining)
        cycle = [points[first]]
        remaining.remove(first)
        current = min(graph[first])
        previous = first
        while current != first:
            cycle.append(points[current])
            remaining.remove(current)
            next_point, = graph[current] - {previous}
            previous, current = current, next_point
        cycles.append(cycle)
    return cycles


def _ring_edges(ring):
    return zip(ring, (*ring[1:], ring[0]))


def _area(ring):
    x0, y0 = ring[0]
    return abs(math.fsum((a[0] - x0) * (b[1] - y0) - (a[1] - y0) * (b[0] - x0)
                         for a, b in _ring_edges(ring))) / 2


def _segment_distance(point, start, end):
    dx, dy = end[0] - start[0], end[1] - start[1]
    length = math.hypot(dx, dy)
    if length == 0:
        return math.dist(point, start)
    fraction = ((point[0] - start[0]) * (dx / length)
                + (point[1] - start[1]) * (dy / length)) / length
    fraction = min(1, max(0, fraction))
    return math.hypot(point[0] - (start[0] + fraction * dx), point[1] - (start[1] + fraction * dy))


def _rectangle(ring, tolerance):
    xs, ys = zip(*ring)
    left, right, bottom, top = min(xs), max(xs), min(ys), max(ys)
    width, depth = right - left, top - bottom
    if min(width, depth) <= 2 * tolerance:
        return None
    edges = list(_ring_edges(ring))
    side_residual = max(min(max(abs(start[axis] - value), abs(end[axis] - value))
                            for axis, value in ((0, left), (0, right), (1, bottom), (1, top)))
                        for start, end in edges)
    corners = [(x, y) for x in (left, right) for y in (bottom, top)]
    corner_residual = max(min(_segment_distance(corner, start, end) for start, end in edges)
                          for corner in corners)
    residual = max(side_residual, corner_residual)
    if residual > tolerance:
        return None
    return {"kind": "rectangle", "center_mm": [left + width / 2, bottom + depth / 2],
            "width": width, "depth": depth, "residual_mm": residual}


def _circle(ring, tolerance):
    # Remove chord subdivision vertices introduced by slicing the side triangles.
    # Keep the original contour to bound the actual tessellated surface error.
    scale = max(max(axis) - min(axis) for axis in zip(*ring))
    if not math.isfinite(scale) or scale <= 2 * tolerance:
        return None
    samples = [point for index, point in enumerate(ring)
               if _segment_distance(point, ring[index - 1], ring[(index + 1) % len(ring)]) > scale * 1e-11]
    count = len(samples)
    if count < 12:
        return None
    offset_x = math.fsum(point[0] / count for point in samples)
    offset_y = math.fsum(point[1] / count for point in samples)
    xy = [((x - offset_x) / scale, (y - offset_y) / scale) for x, y in samples]
    xx = math.fsum(x * x for x, _ in xy)
    yy = math.fsum(y * y for _, y in xy)
    xy_sum = math.fsum(x * y for x, y in xy)
    determinant = xx * yy - xy_sum * xy_sum
    if determinant <= 1e-12:
        return None
    mean_squared = (xx + yy) / count
    bx = math.fsum(x * (x * x + y * y - mean_squared) for x, y in xy) / 2
    by = math.fsum(y * (x * x + y * y - mean_squared) for x, y in xy) / 2
    center = [offset_x + scale * (yy * bx - xy_sum * by) / determinant,
              offset_y + scale * (xx * by - xy_sum * bx) / determinant]
    radius = math.fsum(math.dist(point, center) / count for point in samples)
    angles = sorted(math.atan2(y - center[1], x - center[0]) for x, y in samples)
    gap = max(back - front for front, back in zip(angles, (*angles[1:], angles[0] + math.tau)))
    if radius <= tolerance or gap > math.pi / 3:
        return None
    outer_error = max(abs(math.dist(point, center) - radius) for point in ring)
    inner_error = radius - min(_segment_distance(center, start, end) for start, end in _ring_edges(ring))
    residual = max(outer_error, inner_error)
    if not math.isfinite(residual) or residual > tolerance:
        return None
    return {"kind": "circle", "center_mm": center, "diameter": 2 * radius, "residual_mm": residual}


def _polygon(ring, tolerance):
    # Suppress only numerical collinearity, so a curved tessellation cannot
    # silently become a long list of short straight edges.
    points = [p for i,p in enumerate(ring)
              if _segment_distance(p, ring[i-1], ring[(i+1) % len(ring)]) > tolerance*0.02]
    if not 3 <= len(points) <= 20:
        return None
    xs, ys = zip(*points)
    origin = [(min(xs)+max(xs))/2, (min(ys)+max(ys))/2]
    return {"kind": "polygon", "center_mm": origin,
            "vertices": [[x-origin[0], y-origin[1]] for x,y in points]}


def _fit_contours(rings, tolerance, *, polygon=False):
    outline, *openings = sorted(rings, key=_area, reverse=True)
    exterior = _rectangle(outline, tolerance) or _circle(outline, tolerance)
    if exterior is None and polygon:
        exterior = _polygon(outline, tolerance)
    if exterior is None:
        raise ValueError("Outer contour does not fit an XY-aligned rectangle or circle within tolerance")
    holes = []
    for opening in openings:
        circle = _circle(opening, tolerance)
        if circle is None:
            raise ValueError("An inner contour does not fit a round through-hole within tolerance")
        holes.append(circle)
    return {"outline": exterior, "holes": sorted(holes, key=lambda hole: hole["center_mm"])}


def _cap(triangles, xy, tolerance):
    edge_counts = Counter(tuple(sorted(edge)) for triangle in triangles for edge in _edges(triangle))
    return _fit_contours(_cycles((edge for edge, count in edge_counts.items() if count == 1), xy), tolerance)


def _section(vertices, side_triangles, z, tolerance, *, polygon=False):
    xy = {}
    segments = set()
    for triangle in side_triangles:
        crossing = set()
        for start, end in _edges(triangle):
            a, b = vertices[start], vertices[end]
            if a[2] == z:
                key = (start, start)
                crossing.add(key)
                xy[key] = a[:2]
            if a[2] < z < b[2] or b[2] < z < a[2]:
                key = tuple(sorted((start, end)))
                crossing.add(key)
                fraction = (z - a[2]) / (b[2] - a[2])
                xy[key] = tuple(a[axis] + fraction * (b[axis] - a[axis]) for axis in (0, 1))
        if len(crossing) == 2:
            segments.add(tuple(sorted(crossing)))
        elif len(crossing) > 2:
            raise ValueError("Slice intersects a coplanar side triangle")
    return _fit_contours(_cycles(segments, xy), tolerance, polygon=polygon)


def _same_contour(actual, expected, tolerance):
    if actual["kind"] != expected["kind"] or math.dist(actual["center_mm"], expected["center_mm"]) > tolerance:
        return False
    if expected["kind"] == "polygon":
        first, second = actual["vertices"], expected["vertices"]
        return len(first) == len(second) and all(any(math.dist(p,q) <= tolerance for q in second) for p in first)
    dimensions = ("diameter",) if expected["kind"] == "circle" else ("width", "depth")
    return all(abs(actual[key] - expected[key]) <= 2 * tolerance for key in dimensions)


def _compare_sections(actual, expected, tolerance):
    if not _same_contour(actual["outline"], expected["outline"], tolerance):
        raise ValueError("Outer cross section changes along Z")
    unmatched = list(actual["holes"])
    if len(unmatched) != len(expected["holes"]):
        raise ValueError("Cap and section hole counts differ along Z")
    for hole in expected["holes"]:
        nearest = min(unmatched, key=lambda item: math.dist(item["center_mm"], hole["center_mm"]))
        if not _same_contour(nearest, hole, tolerance):
            raise ValueError("A hole changes center or diameter along Z")
        unmatched.remove(nearest)


def _normal(vertices, triangle):
    a, b, c = (vertices[index] for index in triangle)
    ux, uy, uz = (b[axis] - a[axis] for axis in range(3))
    vx, vy, vz = (c[axis] - a[axis] for axis in range(3))
    return uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx


def _recognize(vertices, triangles, tolerance):
    if not vertices or not all(math.isfinite(value) for vertex in vertices for value in vertex):
        raise ValueError("Mesh coordinates must be finite")
    xy = [point[:2] for point in vertices]
    bottom_z, top_z = min(point[2] for point in vertices), max(point[2] for point in vertices)
    height = top_z - bottom_z
    if not math.isfinite(height) or height <= 2 * tolerance:
        raise ValueError("The mesh has no resolvable extrusion height along source Z")
    lower, upper, sides = [], [], []
    drift = 0.0
    for triangle in triangles:
        z = [vertices[index][2] for index in triangle]
        nx, ny, nz = _normal(vertices, triangle)
        if not 0 < math.hypot(nx, ny, nz) < math.inf:
            raise ValueError("The mesh has a degenerate or non-finite triangle")
        if max(z) - bottom_z <= tolerance:
            lower.append(triangle)
        elif top_z - min(z) <= tolerance:
            upper.append(triangle)
        else:
            horizontal = math.hypot(nx, ny)
            slope_drift = height * (abs(nz) / horizontal) if horizontal else math.inf
            if slope_drift > tolerance:
                raise ValueError("Side triangles must be parallel to source Z within the stated tolerance")
            drift = max(drift, slope_drift)
            sides.append(triangle)
    if not lower or not upper or not sides:
        raise ValueError("Two flat end caps and side surfaces are required")
    base = _cap(lower, xy, tolerance)
    _compare_sections(_cap(upper, xy, tolerance), base, tolerance)
    sections = []
    for fraction in _HEIGHT_FRACTIONS:
        z = bottom_z + fraction * height
        section = _section(vertices, sides, z, tolerance)
        _compare_sections(section, base, tolerance)
        sections.append({"z_mm": z, **section})

    planes = []
    for group, z, direction in ((lower, bottom_z, -1), (upper, top_z, 1)):
        normals = [_normal(vertices, triangle) for triangle in group]
        planes.append({
            "normal": [0, 0, direction], "z_mm": z, "triangles": len(group),
            "max_deviation_mm": max(abs(vertices[index][2] - z) for triangle in group for index in triangle),
            "area_mm2": math.fsum(math.hypot(*normal) / 2 for normal in normals),
        })
    outline = base["outline"]
    exterior = [outline] if outline["kind"] == "circle" else []
    cylinders = []
    for role, contours in (("outer", exterior), ("through_hole", base["holes"])):
        cylinders.extend({"role": role, "axis": [0, 0, 1], "center_mm": [*item["center_mm"], bottom_z],
                          "diameter_mm": item["diameter"], "residual_mm": item["residual_mm"]}
                         for item in contours)
    x, y = outline["center_mm"]
    holes = [{"center": [item["center_mm"][0] - x, item["center_mm"][1] - y], "diameter": item["diameter"]}
             for item in base["holes"]]
    profile = {key: value for key, value in outline.items() if key in ("kind", "width", "depth", "diameter")}
    return {
        "profile": profile, "height_mm": height, "local_origin_in_source_mm": [x, y, bottom_z],
        "planes": planes, "sections": sections, "cylinders": cylinders, "holes": holes,
        "max_sidewall_drift_mm": drift,
    }


def _recognize_geometry(vertices, triangles, tolerance):
    try:
        return _recognize(vertices, triangles, tolerance)
    except ValueError:
        try:
            return _recognize_sections(vertices, triangles, tolerance)
        except ValueError as sections:
            try:
                return _recognize_radial_finish(vertices, triangles, tolerance)
            except ValueError:
                raise sections from None


def _axial_levels(vertices, tolerance):
    points = sorted({p[2] for p in vertices})
    groups = []
    for level in points:
        if groups and level-groups[-1][0] <= tolerance*0.03:
            groups[-1].append(level)
        else:
            groups.append([level])
    if not 2 <= len(groups) <= 96:
        raise ValueError("Unresolved axial levels for a planar section stack")
    return [math.fsum(cluster)/len(cluster) for cluster in groups]


def _profile_only(outline):
    return {key: value for key, value in outline.items()
            if key in ("kind", "width", "depth", "diameter", "vertices")}


def _ordered_holes(reference, section, tolerance):
    pending = list(section["holes"])
    if len(pending) != len(reference):
        raise ValueError("Hole count changes within an axial section")
    ordered = []
    for base in reference:
        match = min(pending, key=lambda hole: math.dist(hole["center_mm"], base["center_mm"]))
        if math.dist(match["center_mm"], base["center_mm"]) > tolerance:
            raise ValueError("Oblique or changing hole axis")
        ordered.append(match)
        pending.remove(match)
    return ordered


def _merge_bores(previous, holes, thickness, tolerance):
    if len(previous["holes"]) != len(holes):
        return None
    merged = []
    for first, second in zip(previous["holes"], holes):
        if first["center"] != second["center"]:
            return None
        start = first["diameter"]
        middle = first.get("end_diameter", start)
        next_start = second["diameter"]
        end = second.get("end_diameter", next_start)
        if abs(middle-next_start) > tolerance*0.03:
            return None
        length = previous["height"] + thickness
        predicted = start + (end-start)*previous["height"]/length
        if abs(predicted-middle) > tolerance*0.03 or ("end_diameter" in first) != ("end_diameter" in second):
            return None
        current = {"center": first["center"], "diameter": start}
        if "end_diameter" in first:
            current["end_diameter"] = end
        merged.append(current)
    return merged


def _recognize_sections(vertices, triangles, tolerance):
    levels = _axial_levels(vertices, tolerance)
    bands, samples, cylinders, planes = [], [], [], []
    origin = None
    snapped_centers = []
    for low, high in zip(levels, levels[1:]):
        thickness = high-low
        if thickness <= tolerance*0.05:
            raise ValueError("Axial section is too thin to resolve")
        slices = [_section(vertices, triangles, low+f*thickness, tolerance, polygon=True)
                  for f in _HEIGHT_FRACTIONS]
        first, middle, last = slices
        outline = middle["outline"]
        if any(not _same_contour(section["outline"], outline, tolerance*0.1) for section in (first, last)):
            raise ValueError("Outer contour is curved or tapered along Z")
        if origin is None:
            origin = outline["center_mm"]
        if math.dist(origin, outline["center_mm"]) > tolerance*0.1:
            raise ValueError("Offset exterior sections require a free-position feature")
        profile = _profile_only(outline)
        profile = next((row["profile"] for row in bands if
                        _same_contour(outline, {**row["profile"], "center_mm": origin}, tolerance*0.03)), profile)
        through = []
        first_holes = _ordered_holes(middle["holes"], first, tolerance*0.1)
        last_holes = _ordered_holes(middle["holes"], last, tolerance*0.1)
        for a, b, c in zip(first_holes, middle["holes"], last_holes):
            delta = c["diameter"]-a["diameter"]
            if abs(b["diameter"]-(a["diameter"]+c["diameter"])/2) > tolerance*0.1:
                raise ValueError("Hole wall varies nonlinearly along Z")
            if abs(delta) > tolerance*0.08:
                diameter, end = a["diameter"]-delta/2, c["diameter"]+delta/2
            else:
                diameter = end = b["diameter"]
            center = [b["center_mm"][i]-origin[i] for i in range(2)]
            center = next((prior for prior in snapped_centers if math.dist(center, prior) <= tolerance*0.03), center)
            if center not in snapped_centers:
                snapped_centers.append(center)
            old = next((h["diameter"] for h in (bands[-1]["holes"] if bands else []) if
                        h["center"] == center and "end_diameter" not in h and abs(h["diameter"]-diameter) <
                        tolerance*0.03), diameter)
            hole = {"center": center, "diameter": old if diameter == end else diameter}
            if diameter != end:
                hole["end_diameter"] = end
            through.append(hole)
            cylinders.append({"role": "hole_taper" if diameter != end else "hole_wall", "axis": [0,0,1],
                              "center_mm": [*b["center_mm"], low], "diameter_mm": diameter,
                              "end_diameter_mm": end, "length_mm": thickness, "residual_mm": b["residual_mm"]})
        through.sort(key=lambda row: row["center"])
        samples.extend({"z_mm": low+f*thickness, **section} for f,section in zip(_HEIGHT_FRACTIONS,slices))
        merged = _merge_bores(bands[-1], through, thickness, tolerance) if (
            bands and bands[-1]["profile"] == profile
        ) else None
        if merged is not None:
            bands[-1]["height"] += thickness
            bands[-1]["holes"] = merged
        else:
            previous = [bands[-1]["id"]] if bands else []
            bands.append({"id": f"section_{len(bands)+1}", "kind": "section_extrusion", "depends_on": previous,
                          "profile": profile, "height": thickness, "holes": through})
        if outline["kind"] == "circle":
            cylinders.append({"role": "outer", "axis": [0,0,1], "center_mm": [*origin, low],
                              "diameter_mm": outline["diameter"], "length_mm": thickness,
                              "residual_mm": outline["residual_mm"]})
    for level in levels:
        faces = [triangle for triangle in triangles if all(abs(vertices[i][2]-level) <= tolerance*0.03 for i in triangle)]
        if faces:
            normals = [_normal(vertices, triangle) for triangle in faces]
            planes.append({"z_mm": level, "normal": [0,0,1 if math.fsum(n[2] for n in normals) >= 0 else -1],
                           "triangles": len(faces), "area_mm2": math.fsum(math.hypot(*n)/2 for n in normals)})
    if len(planes) < 2 or abs(planes[0]["z_mm"]-levels[0]) > tolerance*0.03 or abs(
        planes[-1]["z_mm"]-levels[-1]
    ) > tolerance*0.03:
        raise ValueError("Section stack requires planar end faces")
    description = {"profile": bands[0]["profile"], "height_mm": levels[-1]-levels[0],
                   "local_origin_in_source_mm": [*origin, levels[0]], "sections": samples,
                   "planes": planes, "cylinders": cylinders, "holes": []}
    if len(bands) == 1:
        if any("end_diameter" in hole for hole in bands[0]["holes"]):
            raise ValueError("A full-length tapered opening has no cylindrical reference section")
        description["holes"] = bands[0]["holes"]
    else:
        description["axial_features"] = bands
    return description


def _recognize_radial_finish(vertices, triangles, tolerance):
    bottom, top = min(p[2] for p in vertices), max(p[2] for p in vertices)
    height = top-bottom
    mid = _section(vertices, triangles, bottom+height*0.5, tolerance)
    outline = mid["outline"]
    if outline["kind"] != "circle" or mid["holes"]:
        raise ValueError("External end finish requires an axisymmetric solid")
    center = outline["center_mm"]
    radial = [(z, math.dist((x,y),center)) for x,y,z in vertices]
    radius = max(r for _,r in radial)
    cap_eps = min(tolerance*0.001, max(1e-7, height*2e-6))
    defects = [radius-max(r for z,r in radial if abs(z-cap) <= cap_eps) for cap in (bottom, top)]
    side = 0 if defects[0] > defects[1] else 1
    size = defects[side]
    if size <= 2*tolerance or size >= min(height*0.5, radius) or defects[1-side] > tolerance*0.25:
        raise ValueError("Only one resolved external cylinder edge finish is supported")
    finish_plane = bottom if side == 0 else top
    samples = []
    walls = []
    for fraction in (0.15,0.35,0.55,0.75,0.9):
        z = finish_plane + size*fraction*(1 if side == 0 else -1)
        section = _section(vertices, triangles, z, tolerance)
        circle = section["outline"]
        if circle["kind"] != "circle" or section["holes"] or math.dist(circle["center_mm"],center) > tolerance/2:
            raise ValueError("Edge finish section does not retain a common circular axis")
        samples.append({"z_mm": z, **section})
        walls.append((z, circle["diameter"]/2))

    def expected_radius(kind, z):
        distance = abs(finish_plane-z)
        if distance >= size:
            return radius
        if kind == "chamfer":
            return radius-size+distance
        return radius-size+math.sqrt(max(0, size*size-(size-distance)**2))

    def residual(kind):
        return max(max(abs(expected_radius(kind,z)-r) for z,r in walls),
                   max(r-expected_radius(kind,z) for z,r in radial))

    kind = min(("fillet", "chamfer"), key=residual)
    error = residual(kind)
    if error > tolerance*0.45:
        raise ValueError("Outer wall does not fit a quarter-circle fillet or 45 degree chamfer")
    planes = []
    for z, direction in ((bottom,-1),(top,1)):
        cap_normals = [_normal(vertices, face) for face in triangles if
                       all(abs(vertices[index][2]-z) <= cap_eps for index in face)]
        area = math.fsum(math.hypot(*normal)/2 for normal in cap_normals)
        analytic = math.pi*expected_radius(kind,z)**2
        if not math.isclose(area, analytic, rel_tol=0.015):
            raise ValueError("End finish requires two filled planar caps")
        planes.append({"z_mm": z, "normal": [0,0,direction], "triangles": len(cap_normals), "area_mm2": area})
    return {
        "profile": {"kind": "circle", "diameter": radius*2}, "height_mm": height, "holes": [],
        "edge_finish": {"kind": kind, "end": "lower" if side == 0 else "upper", "size": size},
        "edge_finish_residual_mm": error, "local_origin_in_source_mm": [*center, bottom],
        "planes": planes,
        "sections": samples, "cylinders": [{"role": "outer", "axis": [0,0,1],
                                           "center_mm": [*center,bottom], "diameter_mm": radius*2}],
    }
