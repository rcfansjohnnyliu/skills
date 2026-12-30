"""Image and video observations in the original pixel frame."""

from dataclasses import dataclass
from pathlib import Path

import cv2
import numpy as np


@dataclass
class View:
    ref: str
    image: np.ndarray
    media_type: str
    path: Path


def read_image(ref, path, media_type):
    image = cv2.imdecode(np.fromfile(path, dtype=np.uint8), cv2.IMREAD_COLOR | cv2.IMREAD_IGNORE_ORIENTATION)
    if image is None or min(image.shape[:2]) < 16:
        raise ValueError(f"View {ref} is unreadable or smaller than 16 pixels")
    return View(ref, image, media_type, path)


def _thumbnail(image, max_side):
    height, width = image.shape[:2]
    ratio = min(1.0, max_side / max(width, height))
    thumbnail = cv2.resize(image, (round(width * ratio), round(height * ratio)), interpolation=cv2.INTER_AREA)
    return thumbnail, thumbnail.shape[1] / width, thumbnail.shape[0] / height


def video_keyframes(path, work, *, max_scan, keep):
    capture = cv2.VideoCapture(str(path))
    if not capture.isOpened():
        capture.release()
        raise ValueError("OpenCV could not decode the video")
    selected, scored, actual = [], [], 0
    try:
        fps = float(capture.get(cv2.CAP_PROP_FPS))
        count = int(capture.get(cv2.CAP_PROP_FRAME_COUNT))
        if not np.isfinite(fps) or fps <= 0:
            raise ValueError("Video frame rate is unavailable")
        indexes = np.linspace(0, count - 1, min(count, max_scan), dtype=int) if count > 0 else range(max_scan)
        previous = None
        for sample_index in indexes:
            index = int(sample_index)
            if index != actual and not capture.set(cv2.CAP_PROP_POS_FRAMES, index):
                raise ValueError(f"Video backend cannot seek to sampled frame {index}")
            ok, frame = capture.read()
            if not ok:
                break
            if int(capture.get(cv2.CAP_PROP_POS_FRAMES)) != index + 1:
                raise ValueError(f"Video backend could not establish sampled frame identity {index}")
            actual = index + 1
            reduced, _, _ = _thumbnail(frame, 256)
            gray = cv2.cvtColor(reduced, cv2.COLOR_BGR2GRAY)
            sharp = float(cv2.Laplacian(gray, cv2.CV_64F).var())
            novelty = 0.0 if previous is None else float(np.mean(cv2.absdiff(gray, previous)))
            scored.append({"index": index, "time_s": index / fps, "sharpness": sharp, "novelty": novelty})
            previous = gray
        if not scored:
            raise ValueError("Video contains no decodable frames")
        # Stratify the sampled time range before maximizing sharpness and change in each interval.
        groups = np.array_split(np.arange(len(scored)), min(keep, len(scored)))
        for group in groups:
            best = max((scored[i] for i in group), key=lambda row: row["sharpness"] * (1 + row["novelty"] / 32))
            index = best["index"]
            if not capture.set(cv2.CAP_PROP_POS_FRAMES, index):
                raise ValueError("Video backend cannot seek to a selected frame")
            ok, frame = capture.read()
            if not ok or int(capture.get(cv2.CAP_PROP_POS_FRAMES)) != index + 1:
                raise ValueError(f"Video keyframe {index} cannot be independently recovered")
            destination = work / f"video-frame-{index}.png"
            _write_png(destination, frame)
            selected.append(View(f"frame-{index}", frame, "image/png", destination))
        return selected, {"fps": fps, "declared_frames": count, "sampling": "uniform" if count > 0 else "prefix",
                          "last_sampled_frame": actual - 1, "samples": scored,
                          "selected_indices": [int(view.ref.split("-")[-1]) for view in selected]}
    finally:
        capture.release()


def _write_png(path, image):
    ok, encoded = cv2.imencode(".png", image)
    if not ok:
        raise ValueError("Could not encode image observation")
    path.write_bytes(encoded.tobytes())


def observe(view, max_side, nfeatures, preview_path=None):
    reduced, sx, sy = _thumbnail(view.image, max_side)
    gray = cv2.cvtColor(reduced, cv2.COLOR_BGR2GRAY)
    if preview_path is not None:
        _write_png(preview_path, gray)
    affine = [[sx, 0.0, (sx - 1) / 2], [0.0, sy, (sy - 1) / 2], [0.0, 0.0, 1.0]]
    keypoints, descriptors = cv2.SIFT_create(nfeatures=nfeatures).detectAndCompute(gray, None)

    def raw_uv(uv):
        return [(float(uv[0]) + 0.5) / sx - 0.5, (float(uv[1]) + 0.5) / sy - 0.5]

    def keypoint(index, key):
        return {"id": f"{view.ref}-kp-{index}", "image_ref": view.ref, "pixel_uv": raw_uv(key.pt),
                "semantic_label": "sift_interest_point", "visibility": "observed",
                "response": float(key.response), "support_size_px": float(key.size) / min(sx, sy)}

    points = [keypoint(index, key) for index, key in enumerate(keypoints)]
    edges = cv2.Canny(gray, 40, 120)
    contours = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)[0]
    contours = sorted(contours, key=cv2.contourArea, reverse=True)[:12]
    shapes = []
    for contour in contours:
        area, perimeter = cv2.contourArea(contour), cv2.arcLength(contour, True)
        if area < 0.001 * gray.size or perimeter <= 0:
            continue
        polygon = cv2.approxPolyDP(contour, 0.02 * perimeter, True)
        circularity = float(4 * np.pi * area / (perimeter * perimeter))
        shape = "circle_like" if len(polygon) >= 6 and circularity >= 0.82 else (
            "quadrilateral" if len(polygon) == 4 and cv2.isContourConvex(polygon) else "other_outline"
        )
        shapes.append({"class": shape, "circularity": circularity, "area_px2": float(area / (sx * sy)),
                       "contour_uv": [raw_uv(point[0]) for point in polygon], "visibility": "image_edges_only"})
    return {"view_id": view.ref, "image_size_px": [view.image.shape[1], view.image.shape[0]],
            "processed_size_px": [gray.shape[1], gray.shape[0]], "pixel_transform_raw_to_observed": affine,
            "keypoints": points, "outline_candidates": shapes, "texture": "usable" if len(points) >= 8 else "weak",
            "pixel_uncertainty_lower_bound_px": max(1 / sx, 1 / sy) / 2}, descriptors


def match_features(first, second, ratio=0.75):
    if first is None or second is None or min(len(first), len(second)) < 2:
        return []
    matcher = cv2.BFMatcher(cv2.NORM_L2)

    def preferred(source, target):
        return {first.queryIdx: first for group in matcher.knnMatch(source, target, k=2) if len(group) == 2
                for first, second in [group] if first.distance < ratio * second.distance}

    forward = preferred(first, second)
    backward = preferred(second, first)
    return [(i, match.trainIdx, float(match.distance)) for i, match in sorted(forward.items())
            if match.trainIdx in backward and backward[match.trainIdx].trainIdx == i]


def fundamental_inliers(first_points, second_points, threshold_px):
    if len(first_points) < 8:
        return np.zeros(len(first_points), dtype=bool)
    matrix, mask = cv2.findFundamentalMat(np.asarray(first_points, dtype=float), np.asarray(second_points, dtype=float),
                                          cv2.USAC_MAGSAC, threshold_px, 0.999, 10000)
    return mask.ravel().astype(bool) if matrix is not None and mask is not None else np.zeros(len(first_points), dtype=bool)
