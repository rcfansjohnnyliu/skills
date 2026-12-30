"""Compile a bounded, metric plane patch and its colocated conditioned mesh for desktop review."""

import argparse
import json
from pathlib import Path
import struct

from ..bundles import asset_file, file_sha256
from ..contracts import load_bundle
from ..engine import GeometryEngine
from ..errors import ContractError
from ..frames import convert
from .module import validate_result, write_once


def _basis(normal):
    import numpy as np

    z = np.asarray(normal, dtype=float)
    origin_axis = np.eye(3)[int(np.argmin(np.abs(z)))]
    x = origin_axis - z * np.dot(origin_axis, z)
    x /= np.linalg.norm(x)
    return np.column_stack((x, np.cross(z, x), z))


def _histogram_rectangles(mask):
    """Find maximal all-true grid rectangles as candidates, not coverage evidence."""
    heights = [0] * mask.shape[1]
    all_rectangles = []
    for row_number, row in enumerate(mask):
        heights = [height + 1 if present else 0 for height, present in zip(heights, row, strict=True)]
        stack = []
        for column, height in enumerate([*heights, 0]):
            start = column
            while stack and stack[-1][1] > height:
                start, previous_height = stack.pop()
                all_rectangles.append((previous_height * (column - start), start, row_number + 1 - previous_height,
                                       column, row_number + 1))
            if height and (not stack or stack[-1][1] < height):
                stack.append((start, height))
    return sorted(all_rectangles, reverse=True)


def _bounded_rectangle(triangles, *, margin=0.05, grid_limit=144):
    import numpy as np
    import shapely

    projected = triangles[:, :, :2]
    edges = projected[:, 1:] - projected[:, :1]
    large = np.abs(edges[:, 0, 0] * edges[:, 1, 1] - edges[:, 0, 1] * edges[:, 1, 0]) > 1e-9
    faces = shapely.polygons(projected[large])
    domain = shapely.union_all(faces)
    interior = domain.buffer(-margin)
    if interior.is_empty:
        return None
    low_x, low_y, high_x, high_y = interior.bounds
    x_count, y_count = [max(8, min(grid_limit, int(np.ceil(span / 0.2)))) for span in (high_x - low_x, high_y - low_y)]
    x_grid, y_grid = np.linspace(low_x, high_x, x_count + 1), np.linspace(low_y, high_y, y_count + 1)
    x, y = np.meshgrid((x_grid[:-1] + x_grid[1:]) / 2, (y_grid[:-1] + y_grid[1:]) / 2)
    shapely.prepare(interior)
    mask = shapely.contains_xy(interior, x, y)
    best = None
    for _, i, j, k, l in _histogram_rectangles(mask)[:400]:
        bounds = np.asarray([x_grid[i], y_grid[j], x_grid[k], y_grid[l]])
        center = (bounds[:2] + bounds[2:]) / 2
        radius = (bounds[2:] - bounds[:2]) / 2
        for fraction in (1.0, 0.95, 0.9, 0.8, 0.65, 0.5):
            low, high = center - radius * fraction, center + radius * fraction
            rectangle = shapely.box(*low, *high)
            if best is not None and rectangle.area <= best[0].area:
                break
            if interior.covers(rectangle) and domain.covers(rectangle):
                best = rectangle, low, high
                break
    if best is None:
        return None
    rectangle, low, high = best
    near = shapely.intersects(faces, rectangle)
    residuals = np.abs(triangles[large][near, :, 2]).ravel()
    return {"origin_mm": [*low.tolist(), 0.0], "width_mm": float(high[0] - low[0]),
            "depth_mm": float(high[1] - low[1])}, {
                "method": "exact polygon coverage of rectangular boundary and interior by union of projected observed faces",
                "search": "grid occupancy proposes rectangles, eroded polygon coverage accepts them",
                "boundary_margin_mm": margin, "projected_union_area_mm2": float(domain.area),
                "rectangle_area_mm2": float(rectangle.area), "rectangle_to_observed_area_fraction": float(rectangle.area / domain.area),
                "reprojection_uncovered_area_mm2": float(rectangle.difference(domain).area),
                "support_faces_touching_rectangle": int(near.sum()),
                "plane_rms_over_touching_face_vertices_mm": float(np.sqrt(np.mean(residuals ** 2))),
                "plane_max_upper_bound_over_rectangle_mm": float(residuals.max()),
            }


def _write_stl(path, triangles):
    import numpy as np

    quantized = triangles.astype("<f4")
    edges = quantized[:, 1:].astype(float) - quantized[:, :1]
    normals = np.cross(edges[:, 0], edges[:, 1])
    lengths = np.linalg.norm(normals, axis=1)
    if not np.isfinite(quantized).all() or not (lengths > 0).all():
        raise ContractError("stl_precision", "/mesh", "binary STL could not preserve all nondegenerate faces")
    faces = np.zeros(len(triangles), dtype=[("normal", "<f4", (3,)), ("vertices", "<f4", (3, 3)), ("attributes", "<u2")])
    faces["normal"] = normals / lengths[:, None]
    faces["vertices"] = quantized
    with path.open("xb") as stream:
        header = b"M2: conditioned open scan rigidly mapped to observed local plane, coordinates in mm"
        stream.write(header[:80].ljust(80, b"\0"))
        stream.write(struct.pack("<I", len(faces)))
        stream.write(faces.tobytes())
    return float(np.linalg.norm(quantized - triangles, axis=-1).max())


def _conditioned_ply(path):
    """Read the exact geometry-only PLY emitted by v03.mesh.topology.write_ply."""
    import numpy as np

    with path.open("rb") as stream:
        header = [stream.readline(128).strip() for _ in range(9)]
        if (header[:2] != [b"ply", b"format binary_little_endian 1.0"]
                or not header[2].startswith(b"element vertex ") or not header[6].startswith(b"element face ")
                or header[3:6] != [b"property double x", b"property double y", b"property double z"]
                or header[7:] != [b"property list uchar int vertex_indices", b"end_header"]):
            raise ContractError("unsupported_mesh_encoding", "/mesh", "expected the conditioned geometry-only binary PLY")
        vertex_count, face_count = int(header[2].split()[-1]), int(header[6].split()[-1])
        if min(vertex_count, face_count) <= 0 or 24 * vertex_count + 13 * face_count != path.stat().st_size - stream.tell():
            raise ContractError("invalid_mesh", "/mesh", "conditioned PLY header disagrees with byte length")
        vertices = np.fromfile(stream, dtype="<f8", count=vertex_count * 3).reshape(-1, 3)
        records = np.fromfile(stream, dtype=[("count", "u1"), ("indices", "<i4", (3,))], count=face_count)
    faces = records["indices"]
    if (not np.isfinite(vertices).all() or not (records["count"] == 3).all() or faces.min() < 0 or faces.max() >= len(vertices)):
        raise ContractError("invalid_mesh", "/mesh", "invalid vertex coordinates or triangular face indexes")
    return vertices, faces


def _prepare(document, engine, bundle):
    import numpy as np

    records = {item["id"]: item for item in document["records"]}
    assets = {item["id"]: item for item in document["assets"]}
    conditioned = {ref["id"] for ref in document["output"]["derived_mesh_refs"]}
    known = {}
    candidates = []
    for ref in document["output"]["surface_patch_refs"]:
        patch = engine.entity(ref)
        domain = patch["domain"]
        if patch["model_kind"] != "plane" or not domain.get("face_indices") or domain["mesh_ref"].get("id") not in conditioned:
            continue
        mesh = engine.entity(domain["mesh_ref"])
        mesh_frame, patch_frame = mesh["frame_ref"], patch["frame_ref"]
        if any(records[frame["id"]]["scale_state"] != "metric" for frame in (mesh_frame, patch_frame)):
            continue
        asset = assets[mesh["asset_ref"]["asset_id"]]
        if mesh["format"] != "ply" or patch["fit"]["residuals"]["unit"] != "mm":
            continue
        face_indices = domain["face_indices"]
        if engine.topology(ref, "face", face_indices[0]).artifact_sha256 != asset["sha256"]:
            raise ContractError("digest_mismatch", "/surface_patch", "supporting topology is bound to a different mesh")
        if mesh["id"] not in known:
            source = asset_file(bundle, asset)
            vertices, indices = _conditioned_ply(source)
            if len(indices) != mesh["topology"]["face_count"]:
                raise ContractError("invalid_mesh", "/mesh", "conditioned asset geometry differs from declared topology")
            known[mesh["id"]] = vertices, indices
        vertices, face_index = known[mesh["id"]]
        transform = engine.transform(mesh_frame, patch_frame)
        vertices_mm = vertices * convert(1.0, mesh["vertex_unit"], "mm")
        in_patch = vertices_mm @ np.asarray(transform.rotation).T + transform.translation
        normal, point = patch["parameters"]["normal"], np.asarray(patch["parameters"]["point"], dtype=float)
        basis = _basis(normal)
        local = (in_patch - point) @ basis
        bounded = _bounded_rectangle(local[face_index[face_indices]])
        if bounded is not None:
            surface, coverage = bounded
            if coverage["plane_max_upper_bound_over_rectangle_mm"] <= patch["fit"]["residuals"]["maximum"] + 1e-7:
                candidates.append((coverage["rectangle_area_mm2"], surface, coverage, local, face_index, mesh, patch,
                                   asset, basis, point))
    if not candidates:
        raise ContractError("no_bounded_metric_patch", "/surface_patch_refs", "no observed plane can certify a rectangular preview")
    return max(candidates, key=lambda candidate: (candidate[0], -candidate[6]["fit"]["residuals"]["rms"]))


def compile_preview(manifest: Path, output: Path) -> dict:
    """Verify the scan bundle and save a new preview input directory; never edit input assets."""
    import numpy as np

    manifest, output = Path(manifest).resolve(strict=True), Path(output).resolve()
    if output.is_relative_to(manifest.parent):
        raise ValueError("Preview output must be outside the sealed scan bundle")
    document = validate_result(load_bundle(manifest), manifest.parent)
    if document.get("module") != "mesh" or document["status"] not in {"ok", "partial"}:
        raise ValueError("Preview compiler requires an observed mesh module result")
    engine = GeometryEngine(document, root=manifest.parent)
    _, surface, coverage, local, faces, mesh, patch, asset, basis, point = _prepare(document, engine, manifest.parent)
    low, high = local.min(axis=0), local.max(axis=0)
    solid = {"origin_mm": [float(high[0] + 10), float(low[1]), 10], "width_mm": 10, "depth_mm": 8, "height_mm": 6}
    geometry = {"solid": solid, "surface": surface}
    assets = {item["id"]: item for item in document["assets"]}
    raw_by_id = {item["id"]: item for item in document["records"] if item["kind"] == "mesh_body"}
    raw = [assets[raw_by_id[ref["id"]]["asset_ref"]["asset_id"]]["sha256"] for ref in mesh["derived_from_refs"]
           if ref["id"] in raw_by_id]
    output.mkdir(parents=True, exist_ok=False)
    stl = output / "input.stl"
    maximum_roundoff = _write_stl(stl, local[faces])
    write_once(output / "geometry.json", geometry)
    receipt = {
        "kind": "bounded_planar_scan_preview", "schema_version": "0.3.0", "source_bundle_sha256": document["bundle_sha256"],
        "source_manifest_sha256": file_sha256(manifest), "raw_mesh_sha256": raw,
        "conditioned_mesh": {"id": mesh["id"], "asset_sha256": asset["sha256"], "frame_ref": mesh["frame_ref"],
                             "declared_topology": mesh["topology"]},
        "surface_patch": {"id": patch["id"], "source_frame_ref": patch["frame_ref"], "fit": patch["fit"],
                          "domain_face_count": len(patch["domain"]["face_indices"]), "evidence_refs": patch["evidence_refs"]},
        "local_frame": {"length_unit": "mm", "rotation_patch_frame_from_preview": basis.tolist(),
                        "translation_patch_frame_from_preview_mm": point.tolist(),
                        "basis_determinant": float(np.linalg.det(basis)), "mesh_to_patch_frame_validated": True},
        "surface_coverage": coverage,
        "output": {"mesh_sha256": file_sha256(stl), "geometry_sha256": file_sha256(output / "geometry.json"),
                   "unchanged_face_count": len(faces), "binary_stl_roundoff_max_mm": maximum_roundoff,
                   "mesh_bounds_mm": [*low.tolist(), *high.tolist()]},
        "qualification": {"surface": "bounded fitted patch inside the observed projected domain",
                          "mesh": "conditioned scan, with original open/unobserved areas preserved",
                          "solid": "artificial staging reference external to mesh, no physical interpretation",
                          "part_volume": "unknown", "sheet_thickness": "unknown", "unobserved_regions": "unknown"},
        "geometry": geometry,
    }
    write_once(output / "provenance.json", receipt)
    return receipt


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("output", type=Path)
    arguments = parser.parse_args(argv)
    print(json.dumps(compile_preview(arguments.manifest, arguments.output), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
