---
name: mesh-to-cad
description: Analyze physical scans and triangle meshes, recover supported patches and select a native reconstruction path.
---

# Mesh to CAD

## Trigger

Use when an existing triangle mesh must become an editable mechanical CAD part.
Use the M2 mesh request for physical scans, unknown units, nonwatertight or noisy geometry.

## Inputs

A watertight single-solid STL, OBJ or PLY mesh, explicit physical units and a
tolerable fit error in mm. The supplied mesh may have any rigid pose.

## Outputs

A fit report with recovered basis and origin, plane normals, cross-sections and
axial wall observations. A recognized result supplies a canonical MDS marked
as estimated with the supported hole, section and end-finish semantics.

## Execution and validation

For M2, return source and conditioned meshes, frame candidates, measured plane, cylinder
and spline residuals, coverage and unknown regions. Keep open boundaries and report exact
or tolerance-based repair separately. A sampled patch can link a fitted NURBS payload.
Missing scale remains relative. Use a host preview only for supported features and keep
residual or unobserved geometry in its own representation. [M2 quickstart](../../../README_M2.md)

Run `cad-agent mesh-to-cad MESH --units mm --tolerance-mm 0.1 --report REPORT --mds-output MODEL`.
Review the frame, pose symmetry, curve residuals and coverage before routing
estimated dimensions through G1. Use `cad-agent start --intent reverse --mds MODEL`
for a native build. Record unsupported topology and distinguish uncertain
design intent from recovered boundary geometry.

## Local runtime

Use the shared runtime for CLI or desktop operations. [Local CAD runtime](../design-intake/references/local-cad-runtime.md)
