"""Calibrated two-view and explicitly planar metric candidates."""

from dataclasses import dataclass, replace
from itertools import combinations

import cv2
import numpy as np


IDENTITY = np.eye(3)


def _array(data, shape, label):
    result = np.asarray(data, dtype=float)
    if result.shape != shape or not np.isfinite(result).all():
        raise ValueError(f"{label} needs finite values with shape {shape}")
    return result


@dataclass
class Camera:
    k: np.ndarray
    rotation: np.ndarray
    translation: np.ndarray
    dist: np.ndarray | None

    @property
    def projection(self):
        return np.column_stack((self.rotation, self.translation))

    @property
    def center(self):
        return -(self.rotation.T @ self.translation)


def cameras_from_data(data, image_bindings):
    if not isinstance(data, dict) or data.get("translation_unit") not in {"mm", "relative"}:
        raise ValueError("Calibration must declare mm or relative camera translations")
    cameras = {}
    for entry in data.get("cameras", []):
        view = entry["view_id"]
        if (view not in image_bindings or view in cameras or list(entry["image_size_px"]) != image_bindings[view]["size"]
                or entry.get("image_sha256") != image_bindings[view]["sha256"]):
            raise ValueError(f"Calibration does not uniquely match the raw image size, digest and ID for {view}")
        k = _array(entry["intrinsics_px"], (3, 3), "camera intrinsics")
        if min(k[0, 0], k[1, 1]) <= 0 or not np.allclose(k[2], [0, 0, 1]) or k[0, 1] or k[1, 0]:
            raise ValueError("Calibration needs positive focal lengths, no skew and a homogeneous last row")
        rotation = _array(entry["rotation_camera_from_frame"], (3, 3), "camera rotation")
        if not np.allclose(rotation.T @ rotation, IDENTITY, atol=1e-8, rtol=0) or not np.isclose(np.linalg.det(rotation), 1):
            raise ValueError("Camera rotation must be a proper right-handed rigid rotation")
        translation = _array(entry["translation_camera_from_frame"], (3,), "camera translation")
        distortion = entry.get("distortion_model")
        if distortion not in {"none", "brown5"} or (distortion == "none" and "distortion_coefficients" in entry):
            raise ValueError("Distortion model must be none or brown5 with explicit coefficients")
        dist = _array(entry.get("distortion_coefficients"), (5,), "distortion") if distortion == "brown5" else None
        cameras[view] = Camera(k, rotation, translation, dist)
    if len(cameras) != len(image_bindings):
        raise ValueError("Calibration must cover every selected view")
    return cameras, data["translation_unit"]


def camera_scale(cameras, translation_unit, anchors):
    baseline_anchors = [entry for entry in anchors if entry.get("kind") == "camera_baseline"]
    baseline = max((float(np.linalg.norm(a.center - b.center)) for a, b in combinations(cameras.values(), 2)), default=0.0)
    if baseline <= 1e-12:
        raise ValueError("Camera centers coincide or no baseline is observable")
    if not baseline_anchors:
        return {view: replace(camera, translation=camera.translation / baseline) for view, camera in cameras.items()}, None
    if len(baseline_anchors) != 1:
        raise ValueError("Exactly one baseline anchor is supported")
    anchor = baseline_anchors[0]
    measured, uncertainty = float(anchor["distance_mm"]), float(anchor["uncertainty_mm"])
    if (not np.isfinite([measured, uncertainty]).all() or measured <= 0 or uncertainty < 0
            or not isinstance(anchor.get("source_ref"), (dict, str))):
        raise ValueError("Baseline anchor needs a positive distance, nonnegative uncertainty and a source asset")
    first, second = (cameras[view] for view in anchor["view_ids"])
    stated = float(np.linalg.norm(first.center - second.center))
    if stated <= 1e-12 or (translation_unit == "mm" and abs(stated - measured) > max(uncertainty, 1e-9)):
        raise ValueError("Camera baseline disagrees with the metric scale anchor")
    factor = measured / stated
    return ({view: replace(camera, translation=camera.translation * factor) for view, camera in cameras.items()},
            {"kind": "camera_baseline", "views": anchor["view_ids"], "source_ref": anchor["source_ref"],
             "distance_mm": measured, "uncertainty_mm": uncertainty, "factor_mm_per_input_unit": factor})


def triangulate(first, second, first_uv, second_uv, *, maximum_reprojection_px, minimum_parallax_deg):
    if not len(first_uv):
        return []
    first_uv = np.asarray(first_uv, dtype=np.float64).reshape(-1, 1, 2)
    second_uv = np.asarray(second_uv, dtype=np.float64).reshape(-1, 1, 2)
    p = cv2.undistortPoints(first_uv, first.k, first.dist).reshape(-1, 2)
    q = cv2.undistortPoints(second_uv, second.k, second.dist).reshape(-1, 2)
    homogeneous = cv2.triangulatePoints(first.projection, second.projection, p.T, q.T).T
    valid_w = np.abs(homogeneous[:, 3]) > 1e-14
    xyz = np.zeros_like(homogeneous[:, :3])
    xyz[valid_w] = homogeneous[valid_w, :3] / homogeneous[valid_w, 3, None]

    def project(camera, observed):
        uv = cv2.projectPoints(xyz, cv2.Rodrigues(camera.rotation)[0], camera.translation, camera.k, camera.dist)[0]
        depth = ((camera.rotation @ xyz.T).T + camera.translation)[:, 2]
        return np.linalg.norm(uv[:, 0] - observed[:, 0], axis=1), depth

    errors_a, depth_a = project(first, first_uv)
    errors_b, depth_b = project(second, second_uv)
    ray_a, ray_b = xyz - first.center, xyz - second.center
    ray_lengths = np.linalg.norm(ray_a, axis=1) * np.linalg.norm(ray_b, axis=1)
    cosine = np.ones(len(xyz))
    np.divide(np.sum(ray_a * ray_b, axis=1), ray_lengths, out=cosine, where=ray_lengths > 0)
    angles = np.degrees(np.arccos(np.clip(cosine, -1, 1)))
    result = []
    for index, (point, a, b, angle) in enumerate(zip(xyz, errors_a, errors_b, angles, strict=True)):
        good = (valid_w[index] and depth_a[index] > 0 and depth_b[index] > 0
                and np.isfinite([*point, a, b, angle]).all())
        status = ("invalid_depth" if not good else "weak_parallax" if angle < minimum_parallax_deg else
                  "reprojection_failed" if max(a, b) > maximum_reprojection_px else "observed")
        result.append({"status": status, "xyz": point.tolist() if status == "observed" else None,
                       "reprojection_px": [float(a), float(b)] if good else None,
                       "parallax_deg": float(angle) if good else None})
    return result


def planar_candidate(anchor, image_size, thresholds):
    """Use independently reserved controls to verify a pixel-to-mm homography."""
    fit, holdout = anchor["fit_points"], anchor["check_points"]
    if len(fit) < 4 or not holdout:
        raise ValueError("Planar scale needs four controls plus at least one reserved check point")
    if not anchor.get("source_ref"):
        raise ValueError("Planar scale requires a source asset")

    def data(points):
        pixels = _array([point["pixel_uv"] for point in points], (len(points), 2), "pixel controls")
        xy = _array([point["xy_mm"] for point in points], (len(points), 2), "metric controls")
        if (pixels < 0).any() or (pixels >= image_size).any():
            raise ValueError("Planar controls exceed the raw image extents")
        return pixels, xy

    pixels, xy = data(fit)
    reserved_pixels, reserved_xy = data(holdout)
    hull = cv2.convexHull(pixels.astype(np.float32))
    if cv2.contourArea(hull) < 16 or cv2.contourArea(cv2.convexHull(xy.astype(np.float32))) <= 0:
        raise ValueError("Planar controls do not bound a measurable image area")
    matrix, _ = cv2.findHomography(xy, pixels)
    if matrix is None or not np.isfinite(matrix).all() or np.linalg.matrix_rank(matrix) != 3:
        raise ValueError("Planar controls do not define an invertible homography")
    if any(cv2.pointPolygonTest(hull, tuple(point), False) < 0 for point in reserved_pixels):
        raise ValueError("Reserved planar checks must be within the calibrated control hull")
    projected = cv2.perspectiveTransform(reserved_xy.reshape(-1, 1, 2), matrix)[:, 0]
    error = np.linalg.norm(projected - reserved_pixels, axis=1)
    if not np.isfinite(error).all() or float(max(error)) > thresholds["maximum_reprojection_px"]:
        raise ValueError("Reserved planar reprojection check exceeds its pixel threshold")
    return np.linalg.inv(matrix), hull, {"kind": "planar_homography", "source_ref": anchor["source_ref"],
            "view_id": anchor["view_id"], "check_residuals_px": error.tolist(), "control_count": len(fit),
            "limits": "coplanar points within the control hull only; out-of-plane geometry is unknown"}
