---
name: fusion-native-build
description: Build an editable Autodesk Fusion archive and obtain native measurements through the Fusion desktop API.
metadata:
  version: "0.3.0-m2.1"
---

# Fusion Native Build

## Trigger

Use when a cleared task targets Fusion and has a pending Fusion attempt.

## Inputs

Host job from `cad-agent job ID fusion` and the installed Fusion script.

## Outputs

Native F3D and `result.json` with host version, geometry and occurrence measurements.

## Execution and validation

Run the bundle from Fusion Scripts and Add-Ins and select the issued job. Then run `cad-agent collect ID fusion`. Verify the archive, body measurements, placements and mappings pass. Preserve failed attempt diagnostics and retry in a fresh attempt directory.

For an issued height revision, verify the original F3D digest, edit the existing
extrusion parameter and compare measurements after reopening the revised archive.
For a scoped native revision, preserve the source design. Reopen the edited copy
and verify the changed feature, the expected unchanged geometry and affected
occurrence references using the scope from [Parametric Part Design](../parametric-part-design/SKILL.md).

Use the separate M2 host worker for mixed part, mesh and planar patch jobs.
Validate the canonical plan digest and mesh hash before constructing. Reopen
the F3D and isolate STEP and graphics evidence. Live graphics and archived
graphics require distinct checks. [M2 quickstart](../../../README_M2.md)

## Local runtime

Use the shared runtime for CLI or desktop operations. [Local CAD runtime](../design-intake/references/local-cad-runtime.md)
