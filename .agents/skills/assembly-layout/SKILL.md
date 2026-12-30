---
name: assembly-layout
description: Plan the top-down layout of a mechanical assembly and screen fixed MDS placements with translations and Z rotations.
---

# Assembly Layout

## Trigger

Use for the layout of a new assembly or the placement of repeated parts.

## Inputs

Assembly datums, interfaces and motion envelope. For MDS placement use stable
part and occurrence IDs, mm translations, Z angles in degrees and documented
permitted overlap pairs.

## Outputs

Master layout and dependent dimensions. For MDS, occurrences with world bounds
and AABB screening diagnostics.

## Execution and validation

For a new assembly, locate the fixed frame, joint axes, interfaces and travel
in a layout sketch or parameter table first. Derive parts from shared datums.
After detailing the parts, verify their placements against the layout.

Run `cad-agent validate`. Check that each occurrence maps to the intended part and is at the expected pose. Investigate each unapproved positive-volume AABB overlap. Use an overlap exception only when the pair has an explicit design disposition.

Fixed poses only screen bounding boxes. For moving mechanisms use the project
host for mates, degrees of freedom, swept clearance or sampled interference.
Record pose range, step, closest pair and limitations of actual measurements.

## Local runtime

Use the shared runtime for CLI or desktop operations. [Local CAD runtime](../design-intake/references/local-cad-runtime.md)
