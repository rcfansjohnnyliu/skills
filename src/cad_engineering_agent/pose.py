"""Recover a right-handed mechanical frame from planar triangle normals."""
from collections import defaultdict
import math


def _dot(a, b):
    return math.fsum(x*y for x, y in zip(a, b))


def _cross(a, b):
    return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])


def _subtract(a, b):
    return tuple(x-y for x, y in zip(a, b))


def _unit(vector):
    length = math.hypot(*vector)
    return tuple(component/length for component in vector)


def _normals(vertices, triangles):
    directions = defaultdict(lambda: [0.0, 0.0, 0.0])
    for first, second, third in triangles:
        a, b, c = vertices[first], vertices[second], vertices[third]
        vector = _cross(_subtract(b, a), _subtract(c, a))
        if math.hypot(*vector) == 0:
            continue
        direct = _unit(vector)
        axis = max(range(3), key=lambda index: abs(direct[index]))
        sign = 1 if direct[axis] > 0 else -1
        key = tuple(round(value*sign, 3) for value in direct)
        total = directions[key]
        for index, component in enumerate(vector):
            total[index] += sign*component
    return [_unit(total) for total in sorted(directions.values(), key=lambda v: -math.hypot(*v))[:32]]


def _frames(normals):
    basis = [(1, 0, 0), (0, 1, 0), (0, 0, 1)]
    for z_axis in normals:
        helper = min(basis, key=lambda direction: abs(_dot(direction, z_axis)))
        perpendicular = [normal for normal in normals if abs(_dot(normal, z_axis)) < 0.003]
        tested = []
        for direction in [*perpendicular[:12], helper]:
            y_axis = _unit(_cross(z_axis, direction))
            x_axis = _cross(y_axis, z_axis)
            if any(abs(_dot(x_axis, previous)) > 0.99999 for previous in tested):
                continue
            tested.append(x_axis)
            yield x_axis, y_axis, z_axis


def recover_pose(vertices, triangles, tolerance, recognizer):
    """Try the input frame first, then area-ranked orthogonal mechanical frames."""
    try:
        return _describe(recognizer(vertices, triangles, tolerance), ((1, 0, 0), (0, 1, 0), (0, 0, 1)),
                         (0, 0, 0), "source_axes")
    except ValueError as original:
        if not vertices or not all(math.isfinite(value) for vertex in vertices for value in vertex):
            raise
        anchor = vertices[0]
        centered = [_subtract(vertex, anchor) for vertex in vertices]
        for frame in _frames(_normals(centered, triangles)):
            projected = [tuple(_dot(axis, point) for axis in frame) for point in centered]
            try:
                result = recognizer(projected, triangles, tolerance)
            except ValueError:
                continue
            return _describe(result, frame, anchor, "fitted_axes")
        raise ValueError(f"No supported mechanical frame recovered. Source-frame diagnostic: {original}") from original


def _describe(result, frame, anchor, method):
    # Each frame entry is one local axis expressed in source coordinates.
    def source_position(local):
        return [anchor[i] + math.fsum(axis[i]*value for axis, value in zip(frame, local)) for i in range(3)]

    ox, oy, oz = result["local_origin_in_source_mm"]
    origin = source_position((ox, oy, oz))
    result["local_origin_in_source_mm"] = origin
    result["pose"] = {
        "method": method, "source_to_local_rotation": [list(axis) for axis in frame],
        "source_origin_mm": origin,
        "convention": "local = source_to_local_rotation @ (source_mm - source_origin_mm)",
        "datum_ambiguity": "Geometry may admit equivalent axis signs or in-plane rotations.",
    }
    result["source_planes"] = [
        {**plane, "point_mm": source_position((ox, oy, plane["z_mm"])),
         "normal": [component*plane["normal"][2] for component in frame[2]]}
        for plane in result["planes"]
    ]
    result["source_cylinders"] = [
        {**cylinder, "center_mm": source_position(cylinder["center_mm"]), "axis": list(frame[2])}
        for cylinder in result["cylinders"]
    ]
    for section in result["sections"]:
        section["local_z_mm"] = section["z_mm"] - oz
    return result
