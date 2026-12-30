---
name: review-and-delivery
description: Manage human review checkpoints, review mode changes, attempts and sealed CAD delivery.
metadata:
  version: "0.3.0-m2.2"
---

# Review And Delivery

## Trigger

Use at G1 scope/evidence, G2 design/geometry, G3 verification, or during a requested mode switch.

## Inputs

Run ID, current mode, status and an explicit user decision with the pending gate fingerprint.

## Outputs

Recorded approval or mode transition, current checklist and completed delivery report when applicable.

## Execution and validation

- **G1** Review identity, datum, scale and critical feature evidence. Put unresolved
  dimensions, revision conflicts and unsupported estimates in the checklist.
  Retain a supported draft when only part of the evidence is available.
- **G2** Bind the intended model, change scope and required checks to the issued
  revision or plan. Keep source acceptance criteria and CAD comparison
  tolerances separate.
- **G3** Check current-revision [CAD Geometry Validation](../cad-geometry-validation/SKILL.md).
  Report source conformity, CAD agreement, views, motion or interference, and
  export readback where required. A required failure or missing measurement
  keeps that delivery partial or pending. Carry forward earlier passes only
  when they still apply to the current artifact and evidence.

For a prototype, compare G1 requirements with the proposed test conditions,
G2 geometry with the layout and interface limits, and G3 artifacts with the
requested drawing and build package. Report part inspection, assembly fit,
unloaded motion and loaded trials separately with revision and evidence.
CLI success covers its CAD checks only. Keep unobserved trials pending.

For a performance revision, tie predictions and test results to the same
trajectory, load, configuration and limits. For a pilot lot, compare qualified
options by cost per accepted unit and record process, assembly, test,
sourcing and failure risks. Keep production readiness separate from CAD status.

Use `cad-agent status ID` for the legacy workflow. Call
`cad-agent approve ID GATE FINGERPRINT --actor NAME` for explicit human approval
of that gate and fingerprint. Use `cad-agent mode ID hybrid` or
`cad-agent mode ID staged_review` to switch subsequent checkpoints.

For an M2 native plan, use `--requires-review` when critical inputs need approval.
The M2 `native WORKSPACE approve ID FINGERPRINT --actor NAME` command approves
the plan. Check `native WORKSPACE verify ID` and retain any pending G3 status in
the delivery report. [M2 quickstart](../../../README_M2.md)

## Local runtime

Use the shared runtime for CLI or desktop operations. [Local CAD runtime](../design-intake/references/local-cad-runtime.md)
