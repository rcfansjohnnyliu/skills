---
name: solidworks-native-build
description: Build editable SOLIDWORKS parts and assemblies and read documented geometry with a Windows STA COM worker.
metadata:
  version: "0.3.0-m2.2"
---

# Solidworks Native Build

## Trigger

Use when a cleared task targets SOLIDWORKS and has a pending attempt.

## Inputs

Issued MDS job, installed SOLIDWORKS desktop, matching COM interop and valid empty templates.

## Outputs

Native SLDPRT and applicable SLDASM files and saved-file readback.

## Execution and validation

For collaboration, check source, installed and recipient releases and service
packs before saving. Preserve originals. For an earlier editable target, check
license, supported releases and Previous Release Check on a copy. Reopen and
rebuild the reference set on the target release to confirm compatibility.
Report untested releases and distinguish STEP/PDF handoff from native editing.

Run `cad-agent run-solidworks ID` with empty XY part and assembly templates if defaults are unsuitable. Verify the collected body geometry, volume, placements and references. Preserve each failed attempt's diagnostics.

For an issued height revision, edit the driving dimension on the native copy
with STA COM. Rebuild, save, reopen and verify the parameter and solid geometry.
For a scoped native revision, preserve the source part or assembly. Reopen its
versioned copy and check affected configurations and referenced part paths against
the scope from [Parametric Part Design](../parametric-part-design/SKILL.md).

Use the M2 STA worker for an issued hybrid job. Keep separate native references
and check Mesh BREP, graphics and sheet body types independently after reopening.
Read capability status for each operation. Retry a classified transient host error
within the plan limit and retain the original worker logs. [M2 quickstart](../../../README_M2.md)

## Local runtime

Use the shared runtime for CLI or desktop operations. [Local CAD runtime](../design-intake/references/local-cad-runtime.md)
