"""Read source topology, preserve connectivity evidence, and condition triangle meshes."""

from pathlib import Path

import numpy as np
import open3d as o3d
from scipy.spatial import cKDTree

from ...reconstruction import _file_digest, _read_mesh


UNITS = {"mm": 1.0, "cm": 10.0, "m": 1000.0, "in": 25.4, "relative": 1.0}
FORMATS = {".ply", ".stl", ".obj"}


def load_mesh(path: Path):
    if path.suffix.lower() not in FORMATS:
        raise ValueError("Expected a triangle mesh in PLY, STL or OBJ format")
    digest = _file_digest(path)
    mesh = _read_mesh(o3d, path, digest)
    if _file_digest(path) != digest:
        raise ValueError("Input mesh changed while reading")
    vertices, faces = np.asarray(mesh.vertices), np.asarray(mesh.triangles)
    if not len(faces) or not np.isfinite(vertices).all():
        raise ValueError("Mesh requires triangles and finite vertices")
    if faces.min() < 0 or faces.max() >= len(vertices):
        raise ValueError("Triangle references an out-of-range vertex")
    return mesh, digest


def edge_counts(faces):
    edges = np.concatenate((faces[:, [0, 1]], faces[:, [1, 2]], faces[:, [2, 0]]))
    return np.unique(np.sort(edges, axis=1), axis=0, return_counts=True)


def topology(mesh):
    faces = np.asarray(mesh.triangles)
    vertices = np.asarray(mesh.vertices)
    edges, counts = edge_counts(faces)
    _, counts_per_component, areas = mesh.cluster_connected_triangles()
    self_intersection = bool(mesh.is_self_intersecting())
    orientable = bool(mesh.is_orientable())
    boundary = edges[counts == 1]
    return {
        "vertex_count": len(vertices), "face_count": len(faces),
        "component_count": len(counts_per_component), "component_triangles": list(map(int, counts_per_component)),
        "component_areas": list(map(float, areas)), "orientable": orientable,
        "self_intersection": self_intersection, "watertight": bool(mesh.is_watertight()),
        "boundary_edge_count": len(boundary), "nonmanifold_edge_count": int(np.sum(counts > 2)),
        "boundary_length": float(np.linalg.norm(vertices[boundary[:, 1]] - vertices[boundary[:, 0]], axis=1).sum()),
        "bounds": [vertices.min(axis=0).tolist(), vertices.max(axis=0).tolist()],
    }


def _condition(mesh, epsilon):
    result = o3d.geometry.TriangleMesh(mesh)
    result.remove_duplicated_vertices()
    if epsilon:
        result.merge_close_vertices(epsilon)
    vertices = np.asarray(result.vertices)
    faces = np.asarray(result.triangles)
    canonical = np.sort(faces, axis=1)
    _, unique = np.unique(canonical, axis=0, return_index=True)
    faces = faces[np.sort(unique)]
    points = vertices[faces]
    valid = np.linalg.norm(np.cross(points[:, 1] - points[:, 0], points[:, 2] - points[:, 0]), axis=1) > 0
    result.triangles = o3d.utility.Vector3iVector(faces[valid].copy())
    result.remove_unreferenced_vertices()
    if not result.has_triangles():
        raise ValueError("Mesh conditioning removed every triangle")
    result.orient_triangles()
    return result


def _surface_delta(first, second):
    scene = o3d.t.geometry.RaycastingScene()
    scene.add_triangles(o3d.t.geometry.TriangleMesh.from_legacy(second))
    triangles = np.asarray(first.vertices)[np.asarray(first.triangles)]
    query = np.concatenate((triangles.reshape(-1, 3), triangles.mean(axis=1)))
    distance = scene.compute_distance(o3d.core.Tensor(query.astype(np.float32))).numpy()
    return float(distance.max(initial=0))


def repair(mesh, *, merge_epsilon, error_limit):
    """Try only deduplication, bounded welding and orientation. Leave holes open."""
    exact = _condition(mesh, 0)
    result = exact
    decision = "exact_cleanup"
    delta = 0.0
    if merge_epsilon:
        candidate = _condition(exact, merge_epsilon)
        old, new = np.asarray(exact.vertices), np.asarray(candidate.vertices)
        nearest = max(float(cKDTree(old).query(new)[0].max(initial=0)),
                      float(cKDTree(new).query(old)[0].max(initial=0)))
        delta = max(_surface_delta(exact, candidate), _surface_delta(candidate, exact))
        if nearest <= error_limit and delta <= error_limit:
            result, decision = candidate, "tolerance_weld"
        else:
            decision = "tolerance_weld_rejected"
    return result, {
        "operations": ["remove_exact_duplicate_vertices", "remove_duplicate_and_zero_area_triangles",
                       "remove_unreferenced_vertices", "orient_triangles_if_possible"],
        "weld": decision, "merge_epsilon": merge_epsilon, "repair_error_limit": error_limit,
        "maximum_sampled_surface_change": delta,
        "repair_error_method": "bidirectional unsigned distance at triangle vertices and barycenters",
        "unobserved_faces_added": 0,
    }


def write_ply(path, mesh):
    """Serialize a geometry-only PLY through Python for Windows Unicode paths."""
    vertices = np.asarray(mesh.vertices, dtype="<f8")
    triangles = np.asarray(mesh.triangles, dtype="<i4")
    faces = np.zeros(len(triangles), dtype=[("count", "u1"), ("indices", "<i4", (3,))])
    faces["count"] = 3
    faces["indices"] = triangles
    header = ("ply\nformat binary_little_endian 1.0\n"
              f"element vertex {len(vertices)}\nproperty double x\nproperty double y\nproperty double z\n"
              f"element face {len(faces)}\nproperty list uchar int vertex_indices\nend_header\n")
    with Path(path).open("xb") as stream:
        stream.write(header.encode("ascii"))
        stream.write(vertices.tobytes())
        stream.write(faces.tobytes())
