---
name: measured-reconstruction
description: Reconstruct mechanical parts from dimensioned engineering drawings, PDF sheets, inspection records or physical measurements, preserving datums and feature-level evidence.
metadata:
  version: "0.3.0-m2.1"
---

# Measured Reconstruction

## Trigger

Use when engineering drawings or physical measurements drive the reconstruction.
For drawings, read [Drawing Evidence](references/drawing-evidence.md).

## Inputs

Source files and revisions, nominal or measured values, units, datums, feature
locations and any stated tolerances. Supplement missing information with scoped
research, calibrated images or scans.

## Outputs

Supported MDS geometry with evidence references and a feature checklist for G1 and
G3. The checklist records confirmed, derived, estimated and unknown dimensions,
each with its source locator, applicability and verification method.

## Execution and validation

Prefer stated dimensions applicable to the exact revision and configuration.
Use explicit datum and endpoint chains for derived values. Preserve conflicts and
unknown dimensions for G1. In MDS 0.3.0, use existing evidence and uncertainty
records and keep drawing details outside the schema when needed.

Use `cad-agent start --prompt ... --source ... --evidence-status measured` for
explicit physical measurements in supported prompts. Set `nominal` for stated
design dimensions and `estimated` for estimates. For supported multi-feature
geometry in the legacy workflow, use `cad-agent start --mds ... --intent reverse`
with feature-to-source associations in evidence notes. Validate containment and
feature sizes. Send the feature checklist to [CAD Geometry Validation](../cad-geometry-validation/SKILL.md)
for comparison against reopened geometry.

## Local runtime

Use the shared runtime for CLI or desktop operations. [Local CAD runtime](../design-intake/references/local-cad-runtime.md)
