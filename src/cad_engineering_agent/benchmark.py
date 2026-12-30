"""Repeatable synthetic native-CAD to mesh to dual native-CAD benchmark."""
import argparse
from collections import Counter
import json
import math
from pathlib import Path

from .benchmark_cases import models
from .geometry import verify_geometry
from .native import file_sha256
from .reconstruction import _read_mesh, _recognize_geometry, analyze_mesh
from .shapes import intervals
from .workflow import Workflow


FIT_MM = 0.1
SURFACE_SAMPLES = 6000
BRACKET_ROTATION_DEG = 63
TRANSLATION = [28.0, -36.0, 17.0]


def _save(path, data, *, replace=False):
    if not replace:
        with path.open("x", encoding="utf-8") as stream:
            json.dump(data, stream, indent=2, ensure_ascii=False, allow_nan=False)
        return
    temp = path.with_suffix(".tmp")
    _save(temp, data)
    temp.replace(path)


def _load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def _transform(name, mesh):
    import numpy as np
    if name == "02-posed-bracket":
        rows = mesh.get_rotation_matrix_from_axis_angle(
            np.array([1, 2, -3]) / math.sqrt(14) * math.radians(BRACKET_ROTATION_DEG)
        )
        return rows, np.array(TRANSLATION)
    return np.eye(3), np.zeros(3)


def _native_path(workflow, state, target):
    return Path(workflow.report(state)["native"][target]["directory"])


def _native_mesh(directory, reading):
    import numpy as np
    import open3d as o3d
    mesh_file = directory / "mesh.stl"
    digest = file_sha256(mesh_file)
    if digest != reading["surface_sha256"]:
        raise ValueError("Native benchmark mesh changed since collection")
    mesh = _read_mesh(o3d, mesh_file.resolve(), digest)
    bounds = np.array(next(iter(reading["parts"].values()))["bounds_mm"])
    actual = mesh.get_max_bound() - mesh.get_min_bound()
    if len(mesh.triangles) == 0 or (actual <= 0).any():
        raise ValueError("Native STL has no measurable solid bounds")
    native = bounds[3:] - bounds[:3]
    factor = min((1.0, 10.0, 1000.0, 25.4), key=lambda value: np.max(np.abs(actual*value-native)))
    if np.max(np.abs(actual*factor-native)) > FIT_MM:
        raise ValueError("Native STL unit scale could not be verified against native bounds")
    mesh.scale(factor, center=(0, 0, 0))
    return mesh, factor


def _write_stl(path, mesh):
    # Avoid passing Unicode Windows paths into Open3D's STL writer.
    import struct
    vertices = mesh.vertices
    with path.open("xb") as stream:
        stream.write(bytes(80))
        stream.write(struct.pack("<I", len(mesh.triangles)))
        for a, b, c in mesh.triangles:
            stream.write(struct.pack("<12fH", 0, 0, 0, *vertices[a], *vertices[b], *vertices[c], 0))


def _feature_counts(part):
    counts = Counter({part["profile"]["kind"]: 1})
    for semantic in part.get("feature_intent", []):
        counts[semantic["kind"]] += 1
    if part["holes"]:
        counts["through_hole"] += len(part["holes"])
    if "edge_finish" in part:
        counts[part["edge_finish"]["kind"]] += 1
    return counts


def _bore_spans(part, rotation, translation):
    result = []
    for z, section in intervals(part):
        for hole in section["holes"]:
            x, y = hole["center"]
            start = [x,y,z]
            end = [x,y,z+section["height"]]
            first, last = hole["diameter"], hole.get("end_diameter", hole["diameter"])
            previous = next((row for row in result if row[1] == start and row[2] == row[3] == first == last), None)
            if previous:
                previous[1] = end
            else:
                result.append([start,end,first,last])
    return [[list(rotation @ a + translation), list(rotation @ b + translation), d1, d2]
            for a,b,d1,d2 in result]


def _hole_errors(truth, fit):
    candidates = fit[:]
    errors = []
    for a,b,d1,d2 in truth:
        pairs = [(index, max(math.dist(a,x),math.dist(b,y)), max(abs(d1-e1),abs(d2-e2)))
                 for index,(p,q,s,t) in enumerate(candidates)
                 for x,y,e1,e2 in ((p,q,s,t),(q,p,t,s))]
        if not pairs:
            break
        index, position, diameter = min(pairs, key=lambda pair: (pair[1], pair[2]))
        errors.append({"axis_endpoint_error_mm": position, "diameter_error_mm": diameter})
        candidates.pop(index)
    return {"truth_spans": len(truth), "fit_spans": len(fit), "matched": errors,
            "passed": len(errors) == len(truth) == len(fit) and
                      all(max(row.values()) <= FIT_MM for row in errors)}


def _sample(mesh, rng):
    import numpy as np
    geometry = np.asarray(mesh.vertices)[np.asarray(mesh.triangles)]
    areas = np.linalg.norm(np.cross(geometry[:,1]-geometry[:,0], geometry[:,2]-geometry[:,0]), axis=1)
    triangles = geometry[rng.choice(len(areas), SURFACE_SAMPLES, p=areas/areas.sum())]
    radius = np.sqrt(rng.random((SURFACE_SAMPLES,1)))
    theta = rng.random((SURFACE_SAMPLES,1))
    return (1-radius)*triangles[:,0] + radius*(1-theta)*triangles[:,1] + radius*theta*triangles[:,2]


def surface_distances(source, rebuilt):
    import numpy as np
    import open3d as o3d
    rng = np.random.default_rng(20261120)
    values = []
    for first, second in ((source, rebuilt), (rebuilt, source)):
        scene = o3d.t.geometry.RaycastingScene(nthreads=1)
        scene.add_triangles(o3d.t.geometry.TriangleMesh.from_legacy(second))
        queries = o3d.core.Tensor(_sample(first, rng).astype(np.float32))
        values.append(scene.compute_distance(queries, nthreads=1).numpy())
    distances = np.concatenate(values)
    return {"mean_mm": float(distances.mean()), "p95_mm": float(np.quantile(distances, 0.95)),
            "samples_each_direction": SURFACE_SAMPLES}


def prepare(workspace):
    workflow = Workflow(workspace)
    path = workflow.workspace / "manifest.json"
    if path.exists():
        raise FileExistsError(path)
    manifest = {}
    for name, model in models().items():
        directory = workflow.workspace / name
        directory.mkdir()
        _save(directory / "truth.mds.json", model)
        state = workflow.start(model, target="fusion", export_surface=True)
        manifest[name] = {"truth_run": state["id"], "job": str(workflow.job(state["id"], "fusion"))}
    _save(path, manifest)
    return manifest


def fit(workspace, names=None):
    import numpy as np
    workflow = Workflow(workspace)
    path = workflow.workspace / "manifest.json"
    manifest = _load(path)
    for name in names or manifest:
        row = manifest[name]
        if "reconstruction_run" in row:
            continue
        case = workflow.workspace / name
        try:
            truth = workflow.status(row["truth_run"])
            if truth["status"] != "complete":
                truth = workflow.collect(truth["id"], "fusion")
            verification = workflow.verify(truth["id"], require_native=True)["native"]["fusion"]["verification"]
            mesh, scale = _native_mesh(_native_path(workflow, truth, "fusion"), verification)
            source_rotation, source_translation = _transform(name, mesh)
            mesh.rotate(source_rotation, center=(0,0,0)).translate(source_translation)
            source = case / "source.stl"
            if not source.exists():
                _write_stl(source, mesh)
            analysis = analyze_mesh(source, tolerance_mm=FIT_MM)
            _save(case / "analysis.json", analysis, replace=(case / "analysis.json").exists())
            if not analysis["recognized"]:
                raise ValueError("; ".join(analysis["issues"]))
            draft = analysis["mds"]
            _save(case / "estimated.mds.json", draft, replace=(case / "estimated.mds.json").exists())
            reference, candidate = truth["mds"]["parts"][0], draft["parts"][0]
            basis = np.array(analysis["pose"]["source_to_local_rotation"])
            origin = np.array(analysis["pose"]["source_origin_mm"])
            holes = _hole_errors(_bore_spans(reference, source_rotation, source_translation),
                                 _bore_spans(candidate, basis.T, origin))
            expected, recovered = _feature_counts(reference), _feature_counts(candidate)
            recall = (expected & recovered).total()/expected.total()
            volume_truth = next(iter(verification["parts"].values()))["volume_mm3"]
            volume_fitted = next(iter(verify_geometry(draft)["parts"].values()))["volume_mm3"]
            error_mm3 = abs(volume_truth-volume_fitted)
            row.update(truth_stl_scale_to_mm=scale, hole_errors=holes, feature_recall=recall,
                       truth_features=dict(expected), recovered_features=dict(recovered),
                       fitted_volume_error_mm3=error_mm3)
            if not holes["passed"] or expected != recovered or error_mm3 > 0.005*volume_truth:
                raise ValueError("Fitted candidate did not match known benchmark dimensions or feature inventory")
            # This synthetic-only promotion preserves every fitted parameter.
            candidate_mds = {**draft, "evidence": [
                {**draft["evidence"][0], "status": "nominal"},
                {"source": "Known benchmark truth and independent fixture gate", "status": "nominal",
                 "note": "Synthetic qualification only. Fitted parameters retained after CAD volume, bore and feature checks."},
            ]}
            _save(case / "qualified.mds.json", candidate_mds, replace=(case / "qualified.mds.json").exists())
            reconstruction = workflow.start(candidate_mds, target="both", intent="reverse", export_surface=True)
            row.update(reconstruction_run=reconstruction["id"], reconstruction_jobs={
                target: str(workflow.job(reconstruction["id"],target)) for target in ("fusion","solidworks")
            })
            row.pop("fit_error", None)
        except (ValueError, OSError, RuntimeError) as exc:
            row["fit_error"] = str(exc)
        _save(path, manifest, replace=True)
    return manifest


def report(workspace):
    import numpy as np
    import open3d as o3d
    workflow = Workflow(workspace)
    manifest = _load(workflow.workspace / "manifest.json")
    for name, row in manifest.items():
        if "reconstruction_run" not in row:
            row["status"] = "not_verified"
            continue
        case = workflow.workspace / name
        try:
            run = workflow.status(row["reconstruction_run"])
            for target, native in run["native"].items():
                if native["status"] == "pending":
                    run = workflow.collect(run["id"], target)
            sealed = workflow.verify(run["id"], require_native=True)
            compare = workflow.compare(run["id"])
            _save(case / "cross-cad.json", compare, replace=(case / "cross-cad.json").exists())
            analysis = _load(case / "analysis.json")
            source_file = (case / "source.stl").resolve()
            if file_sha256(source_file) != analysis["source_sha256"]:
                raise ValueError("Benchmark source STL changed after fitting")
            source = _read_mesh(o3d, source_file, analysis["source_sha256"])
            basis = np.array(analysis["pose"]["source_to_local_rotation"])
            origin = np.array(analysis["pose"]["source_origin_mm"])
            volume = next(iter(workflow.verify(row["truth_run"], require_native=True)["native"]["fusion"]
                               ["verification"]["parts"].values()))["volume_mm3"]
            truth_part = workflow.status(row["truth_run"])["mds"]["parts"][0]
            rotation, translation = _transform(name, source)
            truth_bores = _bore_spans(truth_part, rotation, translation)
            source_bounds = np.concatenate((source.get_min_bound(), source.get_max_bound()))
            targets = {}
            for target, evidence in sealed["native"].items():
                native = evidence["verification"]
                measured_part = next(iter(native["parts"].values()))
                surface, scale = _native_mesh(Path(evidence["directory"]), native)
                if truth_bores and "section_depths_mm" not in measured_part:
                    z0, z1 = measured_part["bounds_mm"][2], measured_part["bounds_mm"][5]
                    probe = {"height": z1-z0, "holes": [
                        {"center": hole["center_mm"], "diameter": hole["diameter_mm"]}
                        for hole in measured_part["holes"]
                    ]}
                    native_bores = _bore_spans(probe, basis.T, basis.T @ np.array([0,0,z0])+origin)
                    measured_holes = _hole_errors(truth_bores, native_bores)
                    method = "reopened_brep"
                elif truth_bores:
                    surface.remove_duplicated_vertices()
                    fit = _recognize_geometry(list(map(tuple, np.asarray(surface.vertices))),
                                              list(map(tuple, np.asarray(surface.triangles))), FIT_MM)
                    probe = {"holes": fit["holes"], "height": fit["height_mm"]}
                    if "axial_features" in fit:
                        probe["axial_features"] = fit["axial_features"]
                    native_bores = _bore_spans(probe, basis.T,
                                               basis.T @ np.array(fit["local_origin_in_source_mm"]) + origin)
                    measured_holes = _hole_errors(truth_bores, native_bores)
                    method = "reopened_native_stl_sections"
                else:
                    measured_holes = _hole_errors([], [])
                    method = "no_reference_holes"
                surface.rotate(basis.T, center=(0,0,0)).translate(origin)
                bounds = np.concatenate((surface.get_min_bound(), surface.get_max_bound()))
                actual_volume = measured_part["volume_mm3"]
                targets[target] = {**surface_distances(source, surface),
                                   "bounds_error_mm": [float(value) for value in bounds-source_bounds],
                                   "volume_error_mm3": actual_volume-volume,
                                   "hole_errors": measured_holes,
                                   "hole_measurement_method": method,
                                   "native_stl_scale_to_mm": scale, "artifacts": native["artifacts"]}
            row["native"] = targets
            row["cross_cad_status"] = compare["status"]
            row["status"] = "passed" if compare["passed"] and all(
                result["p95_mm"] <= FIT_MM and max(map(abs, result["bounds_error_mm"])) <= FIT_MM
                and result["hole_errors"]["passed"]
                for result in targets.values()
            ) else "failed"
            row.pop("report_error", None)
        except (ValueError, OSError, RuntimeError) as exc:
            row.update(status="not_verified", report_error=str(exc))
    result = {"dataset": "synthetic native truth only", "fit_tolerance_mm": FIT_MM,
              "passed": all(row["status"] == "passed" for row in manifest.values()), "cases": manifest}
    output = workflow.workspace / "benchmark-report.json"
    _save(output, result, replace=output.exists())
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("prepare", "fit", "report"))
    parser.add_argument("workspace", type=Path)
    parser.add_argument("--case", action="append", choices=models())
    args = parser.parse_args()
    if args.action == "prepare":
        result = prepare(args.workspace)
    elif args.action == "fit":
        result = fit(args.workspace, args.case)
    else:
        result = report(args.workspace)
    print(json.dumps(result, indent=2))
    return int(args.action == "report" and not result["passed"])


if __name__ == "__main__":
    raise SystemExit(main())
