"""Validated cubic tensor-product B-spline graph fits with a continuous error bound."""

import numpy as np
from scipy.interpolate import BSpline

from .analytic import Patch, _normal, statistics


def _basis(values, knots, degree):
    return BSpline.design_matrix(values, knots, degree).toarray()


def _design(uv, knots, degree):
    first = _basis(uv[:, 0], knots, degree)
    second = _basis(uv[:, 1], knots, degree)
    return np.einsum("ij,ik->ijk", first, second).reshape(len(uv), -1)


def _derivative(coefficients, knots, degree, axis):
    along = np.moveaxis(coefficients, axis, 0)
    count = len(along)
    delta = knots[degree + 1:degree + count] - knots[1:count]
    derivative = degree * np.diff(along, axis=0) / delta[:, None]
    return np.moveaxis(derivative, 0, axis)


def _hessian_bound(coeff, knots, degree):
    du = _derivative(coeff, knots, degree, 0)
    dv = _derivative(coeff, knots, degree, 1)
    uu = np.abs(_derivative(du, knots[1:-1], degree - 1, 0)).max()
    vv = np.abs(_derivative(dv, knots[1:-1], degree - 1, 1)).max()
    uv = np.abs(_derivative(du, knots, degree, 1)).max()
    return float(max(uu + uv, vv + uv))


def fit_spline(vertices, faces, indices, *, tolerance, rng):
    selected = faces[indices]
    used, mapping = np.unique(selected, return_inverse=True)
    if len(used) < 65:
        return None
    points = vertices[used]
    origin = points.mean(axis=0)
    _, eigen = np.linalg.eigh((points - origin).T @ (points - origin))
    normal = _normal(eigen[:, 0])
    x = _normal(eigen[:, 2])
    y = np.cross(normal, x)
    system = np.stack((x, y, normal))
    local = (points - origin) @ system.T
    faces_local = mapping.reshape(-1, 3)
    triangles = local[faces_local]
    cross = np.cross(triangles[:, 1] - triangles[:, 0], triangles[:, 2] - triangles[:, 0])
    normalized = cross[:, 2] / np.linalg.norm(cross, axis=1)
    if not (np.all(normalized >= 0.25) or np.all(normalized <= -0.25)):
        return None
    lower = local[:, :2].min(axis=0)
    span = np.ptp(local[:, :2], axis=0)
    if (span <= 4 * tolerance).any() or np.ptp(local[:, 2]) <= 2 * tolerance:
        return None
    area = np.abs(cross[:, 2]).sum() / 2
    fill = float(area / np.prod(span))
    if not 0.48 <= fill <= 1.001:
        return None
    uv = ((local[:, :2] - lower) / span).clip(0, 1)
    occupied = np.unique(np.minimum((uv * 6).astype(int), 5), axis=0)
    if len(occupied) < 20:
        return None

    degree = 3
    order = rng.permutation(len(points))
    holdout = order[::5]
    training = np.setdiff1d(order, holdout)
    height = local[:, 2]
    uv_corners = uv[faces_local]
    uv_edges = np.roll(uv_corners, -1, axis=1) - uv_corners
    longest_edge_squared = float(np.sum(uv_edges ** 2, axis=2).max())
    for count in (4, 5, 6):
        if len(training) < 3 * count ** 2:
            break
        knots = np.r_[np.zeros(degree + 1), np.linspace(0, 1, count - degree + 1)[1:-1], np.ones(degree + 1)]
        matrix = _design(uv, knots, degree)
        trial, _, rank, singular = np.linalg.lstsq(matrix[training], height[training], rcond=None)
        if rank != count ** 2 or singular[0] / singular[-1] > 1e5:
            continue
        held_out = np.abs(matrix[holdout] @ trial - height[holdout])
        if held_out.max() > tolerance:
            continue
        solved = np.linalg.lstsq(matrix, height, rcond=None)[0].reshape(count, count)
        residual = np.abs(matrix @ solved.ravel() - height)
        # Both surfaces use the same UV on each observed triangle. Taylor's
        # remainder bounds the spline-to-chord distance across its interior.
        bound = float(residual.max()) + 0.5 * _hessian_bound(solved, knots, degree) * longest_edge_squared
        if bound > tolerance:
            continue
        greville = np.array([knots[i + 1:i + 1 + degree].mean() for i in range(count)])
        first, second = np.meshgrid(greville, greville, indexing="ij")
        controls = np.stack((first * span[0] + lower[0], second * span[1] + lower[1], solved), axis=-1)
        parameters = {
            "type": "tensor_product_nurbs", "degree_u": degree, "degree_v": degree,
            "knots_u": knots.tolist(), "knots_v": knots.tolist(),
            "control_points": (controls @ system + origin).tolist(), "weights": np.ones((count, count)).tolist(),
            "weight_policy": "fixed_unit_weights_b_spline", "fit_frame_origin": origin.tolist(),
            "fit_frame_axes": system.tolist(), "domain_uv": [[0, 1], [0, 1]],
            "observed_uv_fill_fraction": fill, "holdout": statistics(held_out, held_out.max()),
            "holdout_vertex_count": len(holdout), "continuous_error_bound": bound,
            "domain_limit": "union of the projected supporting triangles; unobserved UV is unverified",
        }
        return Patch("sampled", np.asarray(indices), parameters, statistics(residual, bound),
                     "cubic tensor-product B-spline graph; deterministic holdout and Hessian chord bound")
    return None


def evaluate(parameters, uv):
    """Evaluate the exported rational form at normalized UV coordinates."""
    points = np.asarray(parameters["control_points"])
    weights = np.asarray(parameters["weights"])
    bu = _basis(uv[:, 0], parameters["knots_u"], parameters["degree_u"])
    bv = _basis(uv[:, 1], parameters["knots_v"], parameters["degree_v"])
    return (np.einsum("ni,nj,ij,ijk->nk", bu, bv, weights, points) /
            np.einsum("ni,nj,ij->n", bu, bv, weights)[:, None])
