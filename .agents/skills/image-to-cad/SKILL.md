---
name: image-to-cad
description: Recover traceable visual observations and geometric candidates from photos, calibrated views or video keyframes.
metadata:
  version: "0.3.0-m2.1"
---

# Image to CAD

Use when photos or video are primary reconstruction input. Provide original media and documented camera calibration, metric baseline or scale reference when available.

Run the M2 image request. Return camera, frame and uncertainty records, plus observed keypoints, visibility and estimation reports. Check matching, positive depth, baseline, triangulation angle and reprojection in the declared pixel frame. Calibrated views with insufficient parallax can remain pixel observations. An unscaled input may yield pixel or relative candidates.

Bind candidate dimensions to their images, calibration, source scope and uncertainty. Use independent known dimensions or reference observations for accuracy claims. Route unresolved scale, alignment or disjoint scope to G1. [M2 quickstart](../../../README_M2.md)

For a planar estimate, retain the original image, reference endpoints, measured
feature endpoints, the plane and its supported region. Apply rectification and
scale within that region. Retain crop, distortion, perspective and occlusion
limitations in the uncertainty record. Keep depth outside the observed geometry
unresolved. When an applicable dimensioned drawing covers the same feature,
route the explicit size through [Measured Reconstruction](../measured-reconstruction/SKILL.md)
and use the image to corroborate shape and placement.

## Local runtime

Use the shared runtime for CLI or desktop operations. [Local CAD runtime](../design-intake/references/local-cad-runtime.md)
