"""Fit planar and cylindrical patches on bounded groups of observed faces."""

from dataclasses import dataclass
import math

import numpy as np
from scipy.optimize import least_squares


@dataclass
class Patch:
    kind: str
    indices: np.ndarray
    parameters: dict
    residuals: dict
    method: str


def statistics(residuals, bound):
    return {
        "rms": float(np.sqrt(np.mean(residuals ** 2))),
        "p95": float(np.percentile(residuals, 95)), "maximum": float(residuals.max()),
        "upper_bound": float(bound),
    }


def _normal(vector):
    result = vector / np.linalg.norm(vector)
    return result if result[np.argmax(np.abs(result))] >= 0 else -result


def basis(axis):
    across = np.cross(np.eye(3)[np.argmin(np.abs(axis))], axis)
    across /= np.linalg.norm(across)
    return np.stack((across, np.cross(axis, across), axis))


def _dot(values, vector):
    return np.einsum("...i,i->...", values, vector)


def _plane(corners, centers, normals, areas, tolerance, rng):
    best, best_area = None, 0.0
    angle = math.cos(math.radians(16))
    for index in rng.choice(len(corners), min(72, len(corners)), replace=False, p=areas / areas.sum()):
        direction = normals[index]
        error = np.abs(_dot(corners - centers[index], direction)).max(axis=1)
        support = (error <= tolerance) & (np.abs(_dot(normals, direction)) >= angle)
        area = float(areas[support].sum())
        if area > best_area:
            best, best_area = support, area
    if best is None or np.count_nonzero(best) < 4:
        return None
    center = np.average(centers[best], axis=0, weights=areas[best])
    selected = corners[best].reshape(-1, 3) - center
    _, vectors = np.linalg.eigh(selected.T @ selected)
    direction = _normal(vectors[:, 0])
    error = np.abs(_dot(corners - center, direction))
    mask = (error.max(axis=1) <= tolerance) & (np.abs(_dot(normals, direction)) >= angle)
    if np.count_nonzero(mask) < 4:
        return None
    points = corners[mask].reshape(-1, 3) - center
    uv = points @ basis(direction)[:2].T
    return Patch("plane", np.flatnonzero(mask), {
        "origin": center.tolist(), "normal": direction.tolist(), "uv_basis": basis(direction)[:2].tolist(),
        "parameter_bounds": [uv.min(axis=0).tolist(), uv.max(axis=0).tolist()],
    }, statistics(error[mask].ravel(), error[mask].max()), "area-seeded plane consensus and orthogonal least squares")


def _circle(points):
    if len(points) < 3:
        return None
    offset = points.mean(axis=0)
    local = points - offset
    lhs = np.column_stack((2 * local, np.ones(len(points))))
    params, _, rank, _ = np.linalg.lstsq(lhs, np.sum(local ** 2, axis=1), rcond=None)
    squared = params[2] + np.sum(params[:2] ** 2)
    if rank < 3 or squared <= 0:
        return None
    return params[:2] + offset, math.sqrt(squared)


def _axis_options(normals, areas, rng):
    covariance = (normals * areas[:, None]).T @ normals
    proposed = [*np.linalg.eigh(covariance)[1].T, *np.eye(3)]
    seeds = normals[rng.choice(len(normals), min(11, len(normals)), replace=False, p=areas / areas.sum())]
    proposed.extend(np.cross(first, second) for i, first in enumerate(seeds) for second in seeds[i + 1:])
    accepted = []
    for axis in proposed:
        if np.linalg.norm(axis) <= 0.15:
            continue
        axis = _normal(axis)
        if all(abs(float(axis @ other)) < math.cos(math.radians(6)) for other in accepted):
            accepted.append(axis)
        if len(accepted) >= 18:
            break
    return accepted


def _radial_support(xy, normals, center, radius, tolerance):
    radial = xy - center
    lengths = np.linalg.norm(radial, axis=2)
    mid = radial.mean(axis=1)
    length = np.maximum(np.linalg.norm(mid, axis=1), 1e-15)
    alignment = np.abs(np.einsum("ij,ij->i", mid, normals)) / length
    return (np.max(np.abs(lengths - radius), axis=1) <= tolerance) & (alignment >= 0.91)


def _angular_span(vectors):
    angles = np.sort(np.arctan2(vectors[:, 1], vectors[:, 0]))
    gaps = np.diff(np.append(angles, angles[0] + 2 * math.pi))
    start = angles[(int(np.argmax(gaps)) + 1) % len(angles)]
    return float(start), float(2 * math.pi - gaps.max())


def _radial_bound(triangles, radius):
    rolled = np.roll(triangles, -1, axis=1)
    delta = rolled - triangles
    squared = np.sum(delta ** 2, axis=2)
    t = np.divide(-np.sum(triangles * delta, axis=2), squared,
                  out=np.zeros_like(squared), where=squared > 0).clip(0, 1)
    minimum = np.linalg.norm(triangles + t[..., None] * delta, axis=2).min(axis=1)
    signs = triangles[..., 0] * rolled[..., 1] - triangles[..., 1] * rolled[..., 0]
    interior = (np.abs(signs.sum(axis=1)) > 1e-14) & (np.all(signs >= 0, axis=1) | np.all(signs <= 0, axis=1))
    minimum[interior] = 0
    maximum = np.linalg.norm(triangles, axis=2).max(axis=1)
    return np.maximum(np.abs(minimum - radius), np.abs(maximum - radius))


def _cylinder(corners, normals, areas, tolerance, rng):
    best, best_area = None, 0.0
    span = float(np.ptp(corners.reshape(-1, 3), axis=0).max())
    for axis in _axis_options(normals, areas, rng):
        compatible = np.flatnonzero(np.abs(_dot(normals, axis)) <= 0.20)
        if len(compatible) < 8 or areas[compatible].sum() <= best_area:
            continue
        axes = basis(axis)
        xy = corners[compatible] @ axes[:2].T
        normals_xy = normals[compatible] @ axes[:2].T
        samples = xy.reshape(-1, 2)
        trial = [_circle(samples)]
        trial.extend(_circle(samples[rng.choice(len(samples), 3, replace=False)]) for _ in range(16))
        for candidate in trial:
            if candidate is None:
                continue
            center, radius = candidate
            if not 2 * tolerance < radius < 3 * span:
                continue
            supported = _radial_support(xy, normals_xy, center, radius, tolerance)
            area = float(areas[compatible[supported]].sum())
            if area > best_area and np.count_nonzero(supported) >= 8:
                _, arc = _angular_span((xy[supported] - center).reshape(-1, 2))
                if arc >= math.radians(40):
                    best, best_area = (axis, compatible[supported]), area
    if best is None:
        return None
    axis, selected = best
    covariance = (normals[selected] * areas[selected, None]).T @ normals[selected]
    refined = _normal(np.linalg.eigh(covariance)[1][:, 0])
    if abs(float(axis @ refined)) >= 0.98:
        axis = refined
    axes = basis(axis)
    xy = corners @ axes[:2].T
    fitted = _circle(xy[selected].reshape(-1, 2))
    if fitted is None:
        return None
    center, radius = fitted
    points = xy[selected].reshape(-1, 2)
    result = least_squares(lambda q: np.linalg.norm(points - q[:2], axis=1) - q[2], np.r_[center, radius],
                           loss="soft_l1", f_scale=tolerance, max_nfev=24)
    center, radius = result.x[:2], float(result.x[2])
    raw = xy - center
    bound = _radial_bound(raw, radius)
    mask = (_radial_support(xy, normals @ axes[:2].T, center, radius, tolerance) &
            (np.abs(_dot(normals, axis)) <= 0.20) & (bound <= tolerance))
    if np.count_nonzero(mask) < 8:
        return None
    start, arc = _angular_span(raw[mask].reshape(-1, 2))
    lengths = _dot(corners[mask], axis)
    if arc < math.radians(40) or float(np.ptp(lengths)) <= 2 * tolerance:
        return None
    return Patch("cylinder", np.flatnonzero(mask), {
        "axis_origin": (center @ axes[:2]).tolist(), "axis_direction": axis.tolist(),
        "radial_basis": axes[:2].tolist(), "radius": radius, "diameter": 2 * radius,
        "angle_start_rad": start, "angle_span_rad": arc,
        "axial_bounds": [float(lengths.min()), float(lengths.max())], "hole_or_boss": "unresolved",
    }, statistics(np.abs(np.linalg.norm(raw[mask], axis=2) - radius).ravel(), bound[mask].max()),
                 "normal-axis and circular consensus with robust radial refinement")


def fit_analytic(vertices, faces, *, tolerance, min_area_fraction, max_patches, seed):
    corners = vertices[faces]
    cross = np.cross(corners[:, 1] - corners[:, 0], corners[:, 2] - corners[:, 0])
    sizes = np.linalg.norm(cross, axis=1)
    areas, normals = sizes / 2, cross / sizes[:, None]
    centers = corners.mean(axis=1)
    remain = np.arange(len(faces))
    patches = []
    threshold = float(areas.sum()) * min_area_fraction
    rng = np.random.default_rng(seed)
    for _ in range(max_patches):
        if len(remain) < 8 or areas[remain].sum() < threshold:
            break
        options = [_plane(corners[remain], centers[remain], normals[remain], areas[remain], tolerance, rng),
                   _cylinder(corners[remain], normals[remain], areas[remain], tolerance, rng)]
        ranked = sorted(((float(areas[remain[p.indices]].sum()), p) for p in options if p is not None),
                        key=lambda item: item[0], reverse=True)
        if not ranked or ranked[0][0] < threshold:
            break
        _, patch = ranked[0]
        local = patch.indices
        patch.indices = remain[local]
        patches.append(patch)
        remain = np.delete(remain, local)
    return patches, remain, areas
