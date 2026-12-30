---
name: mechanical-verification
description: Compare independent mechanical expectations against native measurements and the current artifact fingerprints.
---

# Mechanical Verification

## Trigger

Use after MDS validation, after a native CAD attempt, and when checking a delivery.

## Inputs

Frozen MDS, volume and bounds predictions, placement expectations, and available host reports.

## Outputs

Geometry screening and backend-specific verification results with measured values and delivery hashes.

## Execution and validation

Run `cad-agent validate` and collect each required host result. Check IDs, file presence, units, bounds, volume, angle and component mapping. Run `cad-agent verify ID --require-native` on a native delivery. Record coverage of AABB screening and fixed-pose validation.

## Local runtime

Use the shared runtime for CLI or desktop operations. [Local CAD runtime](../design-intake/references/local-cad-runtime.md)
