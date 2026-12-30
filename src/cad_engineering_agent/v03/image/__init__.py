"""Extract reconstructable observations from calibrated images and videos."""

from collections import Counter
from functools import lru_cache
from hashlib import sha256
from importlib.resources import files
from itertools import combinations

from jsonschema import Draft202012Validator
from jsonschema.exceptions import best_match

from ..bundles import file_sha256
from ..contracts import parse
from ..errors import ContractError


def _identifier(ref):
    return ref["asset_id"] if isinstance(ref, dict) else ref


@lru_cache(maxsize=2)
def _schema(section):
    root = parse(files("cad_engineering_agent.v03").joinpath("schemas", "image-module-0.3.0.schema.json").read_text(encoding="utf-8"))
    return Draft202012Validator({**root, "$ref": f"#/$defs/{section}"})


def _validate(data, section):
    error = best_match(_schema(section).iter_errors(data))
    if error is not None:
        path = "/".join(map(str, error.absolute_path))
        raise ContractError("image_" + section + "_schema", "/" + section + "/" + path, error.message)


def _tuning(options):
    settings = {"max_image_side_px": 1600, "max_features": 1600, "maximum_reprojection_px": 1.5,
                "minimum_parallax_deg": 1.0, "minimum_matches": 8, "max_video_samples": 60, "max_video_keyframes": 4,
                **options.get("thresholds", {})}
    return {key: float(value) if key in ("maximum_reprojection_px", "minimum_parallax_deg") else int(value)
            for key, value in settings.items()}


def _source(context, identifier, path, media_type, options, *, category, image=False, parents=()):
    provenance = options.get("provenance", {}).get(identifier, {})
    uri = provenance.get("uri")
    locator = {"kind": "url_locator", "uri": uri} if uri else {"kind": "legacy_note", "text": f"Declared asset {identifier}"}
    token = sha256(f"{category}\0{identifier}".encode()).hexdigest()[:32]
    return context.register_source(f"image-evidence-{token}",
            source_kind="image_observation" if image else "document", source_key=uri or identifier,
            locator=locator, path=path, media_type=media_type, independence_group=provenance.get("independence_group"),
            derived_from=parents)


def _camera_records(context, observations, assets, cameras, evidence, calibr_ref, scale):
    from .calibration import IDENTITY

    frame_refs = []
    if cameras:
        def frame(identifier, axes, rotation, center, refs, parent=None):
            field = {"id": identifier, "kind": "coordinate_frame", "axes_convention": axes,
                     "length_unit": "mm" if scale else "relative", "scale_state": "metric" if scale else "relative",
                     "rotation_parent_from_child": rotation, "translation_parent_from_child": center,
                     "evidence_refs": refs, "uncertainty_refs": []}
            if parent:
                field["parent_ref"] = parent
            return context.add_record(field)

        frame_evidence = [calibr_ref, scale["source_ref"]] if scale else [calibr_ref]
        global_frame = frame("image-reference-frame", "right_handed_xyz", IDENTITY.tolist(), [0, 0, 0], frame_evidence)
        frame_refs.append(global_frame)
    model_refs = []
    for index, (view, observation) in enumerate(observations.items()):
        camera = cameras.get(view)
        record = {"id": f"image-camera-{index}", "kind": "camera_model", "image_asset_ref": assets[view],
                  "image_size_px": observation["image_size_px"], "calibration_state": "unknown",
                  "distortion_model": "unknown", "uncertainty_refs": [],
                  "pixel_transform_raw_to_observed": observation["pixel_transform_raw_to_observed"]}
        if camera is not None:
            optical = frame(f"image-optical-{index}", "camera_optical", camera.rotation.T.tolist(),
                            camera.center.tolist(), [*frame_evidence, evidence[view]], global_frame)
            frame_refs.append(optical)
            fx, fy, cx, cy = camera.k[0, 0], camera.k[1, 1], camera.k[0, 2], camera.k[1, 2]
            record.update(calibration_state="calibrated", distortion_model="none" if camera.dist is None else "brown5",
                          camera_frame_ref=optical, calibration_ref=calibr_ref,
                          intrinsics_px={"fx": float(fx), "fy": float(fy), "cx": float(cx), "cy": float(cy)})
            if camera.dist is not None:
                record["distortion_coefficients"] = camera.dist.tolist()
        model_refs.append(context.add_record(record))
    return model_refs, frame_refs


def _matching(first, second, descriptors, observations, cameras, scales, settings, identical):
    import numpy as np

    from .calibration import triangulate
    from .vision import fundamental_inliers, match_features

    points = [observations[view]["keypoints"] for view in (first, second)]
    matches = match_features(descriptors[first], descriptors[second])
    first_uv = [points[0][i]["pixel_uv"] for i, _, _ in matches]
    second_uv = [points[1][j]["pixel_uv"] for _, j, _ in matches]
    pair = {"views": [first, second], "matching_method": "mutual SIFT Lowe ratio 0.75", "match_count": len(matches),
            "status": "duplicate_views" if identical else "pixel_only", "matches": [], "metrics": {}}
    if identical:
        return pair
    if first in cameras and second in cameras:
        values = triangulate(cameras[first], cameras[second], first_uv, second_uv,
                             maximum_reprojection_px=settings["maximum_reprojection_px"],
                             minimum_parallax_deg=settings["minimum_parallax_deg"])
        for row, a, b in zip(values, first_uv, second_uv, strict=True):
            row["pixel_uv"] = [a, b]
        usable = [row for row in values if row["status"] == "observed"]
        if len(usable) >= settings["minimum_matches"]:
            pair["status"] = "metric" if scales else "relative"
            errors = np.asarray([row["reprojection_px"] for row in usable]).ravel()
            pair["metrics"] = {"usable_matches": len(usable), "rms_reprojection_px": float(np.sqrt(np.mean(errors ** 2))),
                               "p95_reprojection_px": float(np.percentile(errors, 95)),
                               "median_parallax_deg": float(np.median([row["parallax_deg"] for row in usable]))}
        else:
            pair["status"] = "insufficient_geometry"
            pair["metrics"]["usable_matches"] = len(usable)
            for row in values:
                row["xyz"] = None
    else:
        mask = fundamental_inliers(first_uv, second_uv, settings["maximum_reprojection_px"])
        values = [{"status": "epipolar_inlier" if accepted else "unverified", "pixel_uv": [a, b]}
                  for a, b, accepted in zip(first_uv, second_uv, mask, strict=True)]
        pair["metrics"]["epipolar_inliers"] = int(mask.sum())
    pair["matches"] = [{"observations": [points[0][i]["id"], points[1][j]["id"]], "descriptor_distance": distance,
                        **row} for (i, j, distance), row in zip(matches, values, strict=True)]
    pair["status_counts"] = dict(Counter(row["status"] for row in values))
    return pair


def _segment_candidates(features, pairs, cameras, observations, planar, tuning):
    import cv2
    import numpy as np

    from .calibration import triangulate

    candidates = []
    for feature in features:
        name, endpoints = feature["id"], feature["endpoints"]
        if feature["kind"] != "segment" or len(endpoints) != 2:
            raise ValueError(f"Feature {name}: only two-endpoint segment observations are supported")
        for endpoint in endpoints:
            for view, raw in endpoint.items():
                uv = np.asarray(raw, dtype=float)
                if (view not in observations or uv.shape != (2,) or not np.isfinite(uv).all()
                        or (uv < 0).any() or (uv >= observations[view]["image_size_px"]).any()):
                    raise ValueError(f"Feature {name}: invalid raw pixel coordinate for {view}")
        accepted = [pair for pair in pairs if pair["status"] in ("metric", "relative") and
                    all(view in endpoint for view in pair["views"] for endpoint in endpoints)]
        row = {"id": name, "kind": "segment", "status": "not_verified", "visibility": "manual_observations",
               "pixel_observations": endpoints}
        if accepted:
            estimates = []
            for pair in accepted:
                a, b = pair["views"]
                readings = triangulate(cameras[a], cameras[b], [point[a] for point in endpoints],
                                       [point[b] for point in endpoints],
                                       maximum_reprojection_px=tuning["maximum_reprojection_px"],
                                       minimum_parallax_deg=tuning["minimum_parallax_deg"])
                if all(item["status"] == "observed" for item in readings):
                    estimates.append((pair, readings))
            if estimates:
                pair, readings = max(estimates, key=lambda item: min(row["parallax_deg"] for row in item[1]))
                xyz = np.asarray([item["xyz"] for item in readings])
                length = float(np.linalg.norm(xyz[1] - xyz[0]))
                row.update(status="candidate", scale_state=pair["status"], views=pair["views"], endpoints=readings,
                           length=length, length_unit="mm" if pair["status"] == "metric" else "relative")
        if planar and row["status"] == "not_verified":
            transform, hull, evidence = planar
            view = evidence["view_id"]
            if all(view in endpoint and cv2.pointPolygonTest(hull, tuple(endpoint[view]), False) >= 0
                   for endpoint in endpoints):
                pixels = np.asarray([endpoint[view] for endpoint in endpoints], dtype=float)
                xy = cv2.perspectiveTransform(pixels.reshape(-1, 1, 2), transform)[:, 0]
                if np.isfinite(xy).all():
                    row.update(status="candidate", scale_state="metric", views=[view], xy_mm=xy.tolist(),
                               length=float(np.linalg.norm(xy[1] - xy[0])), length_unit="mm",
                               scope="verified control hull and assumed coplanarity only")
        candidates.append(row)
    return candidates


def run(request, context):
    """Publish geometry candidates and explicit relative/pixel-only fallbacks."""
    import cv2

    try:
        _run(request, context)
    except cv2.error as error:
        raise ValueError(f"OpenCV image processing failed: {error}") from error


def _run(request, context):
    import cv2
    import numpy as np

    from .calibration import camera_scale, cameras_from_data, planar_candidate
    from .vision import observe, read_image, video_keyframes

    options = request.get("options", {})
    _validate(options, "options")
    settings = _tuning(options)
    image_ids = [_identifier(ref) for ref in options.get("image_refs", [])]
    video_ref = options.get("video_ref")
    if not (image_ids or video_ref) or (image_ids and video_ref) or len(image_ids) > 8 or len(set(image_ids)) != len(image_ids):
        raise ValueError("Supply one to eight distinct image references or one video reference")
    cv2.setRNGSeed(int(request.get("seed", 0)) % (2 ** 31 - 1))
    video_report = None
    if video_ref:
        video = context.input_asset(video_ref)
        input_video = context.input_path(video_ref)
        if not video["media_type"].startswith("video/"):
            raise ValueError("Expected a video asset for video_ref")
        source_video = _source(context, _identifier(video_ref), input_video, video["media_type"], options,
                               category="video", image=True)
        views, video_report = video_keyframes(input_video, context.root, max_scan=settings["max_video_samples"],
                                             keep=settings["max_video_keyframes"])
        mode = "video"
    else:
        media_types = [context.input_asset(i)["media_type"] for i in image_ids]
        if not all(media.startswith("image/") for media in media_types):
            raise ValueError("image_refs must resolve to image assets")
        views = [read_image(i, context.input_path(i), media) for i, media in zip(image_ids, media_types, strict=True)]
        mode = "single_view" if len(views) == 1 else "multi_view"

    observations, descriptors, evidence, image_assets, point_assets = {}, {}, {}, {}, []
    image_bindings = {view.ref: {"size": [view.image.shape[1], view.image.shape[0]], "sha256": file_sha256(view.path)}
                      for view in views}
    for index, view in enumerate(views):
        identifier = view.ref
        evidence[identifier] = _source(context, identifier, view.path, view.media_type, options,
                                       category="view", image=True, parents=[source_video] if video_ref else [])
        image_assets[identifier] = context.add_asset(view.path, media_type=view.media_type, role="source")
        preview = context.root / f"observed-{index}.png"
        observation, descriptor = observe(view, settings["max_image_side_px"], settings["max_features"], preview)
        observation.update(raw_asset_ref=image_assets[identifier], evidence_refs=[evidence[identifier]],
                           preprocessed_asset_ref=context.add_asset(preview, media_type="image/png", role="derived"))
        for keypoint in observation["keypoints"]:
            keypoint["image_ref"] = image_assets[identifier]
            keypoint["evidence_refs"] = [evidence[identifier]]
        observations[identifier], descriptors[identifier] = observation, descriptor
        point_assets.append(context.write_json(f"keypoints-{index}.json", observation, role="derived"))

    anchors = options.get("scale_anchors", [])
    if any(anchor.get("kind") not in {"camera_baseline", "planar_homography"} for anchor in anchors):
        raise ValueError("Unsupported scale anchor kind")
    anchor_sources = {}
    for anchor in anchors:
        ref = anchor["source_ref"]
        identifier = _identifier(ref)
        if identifier not in anchor_sources:
            source = context.input_asset(ref)
            anchor_sources[identifier] = _source(context, identifier, context.input_path(ref), source["media_type"],
                                                 options, category="scale-anchor")

    calibration_refs = options.get("calibration_refs", [])
    cameras, scale, calibr_ref, calibration_issue = {}, None, None, None
    if len(calibration_refs) > 1:
        raise ValueError("Provide one calibration asset containing all selected view models")
    if calibration_refs:
        ref = calibration_refs[0]
        calibration_path = context.input_path(ref)
        calibr_ref = _source(context, _identifier(ref), calibration_path, context.input_asset(ref)["media_type"],
                             options, category="calibration")
        try:
            cameras, unit = cameras_from_data(parse(calibration_path.read_text(encoding="utf-8")), image_bindings)
            if len(cameras) > 1:
                cameras, scale = camera_scale(cameras, unit, anchors)
            else:
                # A known monocular translation is unnecessary and cannot qualify scene depth.
                from dataclasses import replace
                cameras = {view: replace(camera, translation=np.zeros(3)) for view, camera in cameras.items()}
            if scale:
                scale["source_ref"] = anchor_sources[_identifier(scale["source_ref"])]
        except (KeyError, TypeError, ValueError) as error:
            cameras, calibration_issue = {}, str(error)
            context.diagnostic("calibration_failed", calibration_issue, severity="warning", ref=calibr_ref)
    elif any(anchor.get("kind") == "camera_baseline" for anchor in anchors):
        calibration_issue = "A baseline anchor needs bound intrinsics and camera poses"
        context.diagnostic("calibration_failed", calibration_issue)

    planar = None
    planar_anchors = [anchor for anchor in anchors if anchor["kind"] == "planar_homography"]
    if len(planar_anchors) > 1:
        raise ValueError("Only one planar homography reference is supported")
    if planar_anchors:
        anchor = planar_anchors[0]
        try:
            planar = planar_candidate(anchor, observations[anchor["view_id"]]["image_size_px"], settings)
            planar[2]["source_ref"] = anchor_sources[_identifier(anchor["source_ref"])]
        except (cv2.error, KeyError, TypeError, ValueError) as error:
            calibration_issue = str(error)
            context.diagnostic("calibration_failed", calibration_issue)

    camera_refs, frame_refs = _camera_records(context, observations, image_assets, cameras, evidence, calibr_ref, scale)
    world_frame = frame_refs[0] if cameras else None
    plane_frame = None
    if planar:
        plane_frame = context.add_record({"id": "image-calibration-plane", "kind": "coordinate_frame",
            "axes_convention": "right_handed_xyz", "length_unit": "mm", "scale_state": "metric",
            "rotation_parent_from_child": np.eye(3).tolist(), "translation_parent_from_child": [0, 0, 0],
            "evidence_refs": [planar[2]["source_ref"]], "uncertainty_refs": []})
        frame_refs.append(plane_frame)
    pairs = [_matching(a.ref, b.ref, descriptors, observations, cameras, scale, settings,
                       np.array_equal(a.image, b.image)) for a, b in combinations(views, 2)]
    for pair in pairs:
        if pair["status"] in {"metric", "relative"}:
            pair.update(frame_ref=world_frame, length_unit="mm" if pair["status"] == "metric" else "relative")
    features = _segment_candidates(options.get("feature_request", []), pairs, cameras, observations, planar, settings)
    for feature in features:
        if feature["status"] == "candidate":
            feature["frame_ref"] = plane_frame if "xy_mm" in feature else world_frame
            if scale and "endpoints" in feature:
                feature["calibration_scale_contribution_mm"] = feature["length"] * scale["uncertainty_mm"] / scale["distance_mm"]
    scales = [row["status"] for row in pairs] + [row.get("scale_state") for row in features]
    scale_state = "metric" if "metric" in scales or planar else "relative" if "relative" in scales else "unknown"
    if scale_state != "metric":
        context.diagnostic("missing_scale", "No qualifying metric geometry. Pixel or relative observations are available.")
    if len(views) > 1 and not any(pair["status"] in {"metric", "relative"} for pair in pairs):
        context.diagnostic("insufficient_parallax_or_correspondence", "No view pair met the geometric/visibility checks.")
    if any(row["status"] == "not_verified" for row in features):
        context.diagnostic("feature_not_observed", "One or more feature requests lack qualifying visible endpoints.")

    qualification = "review_candidate_only"
    geometry = context.write_json("geometry-observations.json", {
        "kind": "image_geometry_candidates", "qualification": qualification, "scale_state": scale_state,
        "coordinate_system": "refer to each accepted pair or segment's local frame and units",
        "scale_anchor": scale, "planar_scale_anchor": planar[2] if planar else None,
        "pairs": pairs, "segment_candidates": features,
        "limits": ["sparse visible evidence only", "no hidden surface, thickness or toleranced CAD definition inferred"],
    }, role="derived")
    visibility = context.write_json("visibility.json", {
        "classification": mode, "shape_classification": "contour candidates only, object identity unknown",
        "view_count": len(views), "views": [{"view_id": key, "texture": row["texture"],
                  "keypoints": len(row["keypoints"]), "outline_candidates": len(row["outline_candidates"]),
                  "pixel_uncertainty_lower_bound_px": row["pixel_uncertainty_lower_bound_px"]}
                 for key, row in observations.items()], "pairs": [{key: value for key, value in pair.items() if key != "matches"}
                    for pair in pairs], "unobserved_regions": "occlusions and unseen surfaces are unknown",
        "calibration_issue": calibration_issue, "video": video_report, "thresholds": settings,
        "runtime": {"opencv": cv2.__version__, "numpy": np.__version__},
    })
    uncertainty_refs = []
    for index, (view, observation) in enumerate(observations.items()):
        uncertainty_refs.append(context.add_record({"id": f"image-pixel-uncertainty-{index}", "kind": "parameter_uncertainty",
            "subject_refs": [camera_refs[index]], "component_units": ["px"],
            "method": "processed-pixel quantization lower bound is reported; feature and calibration errors are not certified",
            "representation": "unknown", "evidence_refs": [evidence[view]],
            "reason": "Reprojection is a fit residual, not an independent metrology uncertainty estimate"}))
    output = {"camera_model_refs": camera_refs, "keypoint_set_refs": point_assets, "frame_refs": frame_refs,
              "geometry_estimate_refs": [geometry], "scale_state": scale_state, "visibility_report_ref": visibility,
              "uncertainty_refs": uncertainty_refs}
    _validate(output, "output")
    context.finish(output,
                   status="ok" if scale_state == "metric" and not calibration_issue and all(
                       row["status"] == "candidate" for row in features) else "partial",
                   checks=[{"id": "image_decode", "status": "pass", "detail": f"Decoded {len(views)} view(s)"},
                           {"id": "metric_geometry", "status": "pass" if scale_state == "metric" else "not_verified",
                            "detail": "Qualifying calibrated estimate" if scale_state == "metric" else "No qualifying metric estimate"}])
