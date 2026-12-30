---
name: parametric-part-design
description: Define supported editable extrusions, axial section stacks and radial end features, or plan scoped revisions to existing native parts.
metadata:
  version: "0.3.0-m2.1"
---

# Parametric Part Design

## Trigger

Use when designing or reconstructing a supported solid part or changing specific
parameters and features of an existing native design.

## Inputs

An XY profile and axial dimensions in mm, with optional round openings, ordered
sections or a supported circular end finish. For a revision, also capture the
native source identity, named change and protected geometry or references.

## Outputs

Canonical MDS parts and expected local bounds and volume from `cad-agent validate`.

## Execution and validation

Check closed profiles, contained nonintersecting holes and ordered section IDs.
Confirm which ends actually open and retain the fitted diameter transitions.
Inspect expected volume and the local frame before authorizing native work.

For a scoped revision, inspect the feature tree, part and occurrence references,
and the dependencies of the changed feature. Work on a copy or versioned artifact.
Identify the dimensions, poses or references that must remain stable and capture
their baseline before editing. Use the native host path for the supported change.
Select `revise-height` only for the documented sealed standalone extrusion case.
For other edits, check host capability and record any pending operation. After
reopening, compare affected geometry and protected references against their stated
expectations, including downstream features and assembly fits where relevant.

## Local runtime

Use the shared runtime for CLI or desktop operations. [Local CAD runtime](../design-intake/references/local-cad-runtime.md)
