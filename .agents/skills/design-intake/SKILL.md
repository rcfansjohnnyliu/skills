---
name: design-intake
description: Route mechanical briefs, engineering drawings, measurements, scans, photos and scoped native model revisions to the appropriate CAD workflow.
metadata:
  version: "0.3.0-m2.2"
---

# Design Intake

## Trigger

Use for a new or revised mechanical task before selecting a build workflow.

## Inputs

Design brief or MDS, available drawings, measurements, scans, photos or native files,
target CAD systems and optional review mode.

## Outputs

Selected evidence routes, source revision, target and review mode. Once a task
starts, record the frozen MDS digest, task ID and first pending gate.

## Execution and validation

Confirm the part or assembly identity, revision, configuration, units and the
scope of requested changes. Route each input according to what it can establish.

- For a new mechanism or robot prototype, use `$mechanical-design-automation`
  to turn the critical motion, loads, interfaces and limits into measurable
  criteria. Distinguish first motion, performance redesign and production.
  For performance, capture duty cycle, inertia and precision requirements.
  For production, capture lot size, unit cost boundary, process capability,
  service and reliability targets. Use the overall layout to drive parts. Record CAD
  releases, recipient editing needs and drawing standards for team handoff.
  In the standard CLI, attach an available UTF-8 prototype plan with
  `start --prototype-brief FILE`. Keep hardware observations separate.
- For dimensioned drawings or physical measurements, use [Measured Reconstruction](../measured-reconstruction/SKILL.md).
- For missing public references or uncertain product identity, use [Autonomous Research](../autonomous-research/SKILL.md).
- For scan geometry or visual estimates, use [Mesh to CAD](../mesh-to-cad/SKILL.md) or [Image to CAD](../image-to-cad/SKILL.md). In a mixed-evidence job, assign authority per feature.
- For edits to an existing native model, record the source file revision and the change scope before using [Parametric Part Design](../parametric-part-design/SKILL.md).

Run `cad-agent start --prompt ...` for the supported bilingual plate and cylinder
grammar. For richer supported layouts, map confirmed inputs into MDS and validate
before `start --mds`. Leave unsupported features or key evidence gaps visible for
G1 and work on the supported subset.

## Local runtime

Use the shared runtime for CLI or desktop operations. [Local CAD runtime](references/local-cad-runtime.md)
