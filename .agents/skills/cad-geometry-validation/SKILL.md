---
name: cad-geometry-validation
description: Verify reopened CAD against drawing evidence and MDS, compare model views, and check Fusion and SOLIDWORKS agreement when both are required.
metadata:
  version: "0.3.0-m2.1"
---

# CAD Geometry Validation

## Trigger

Use to verify a native reconstruction or scoped revision against its evidence,
or when both targets are expected to represent the same frozen MDS.

## Inputs

The current run and available native readback reports with matching job identity,
MDS or plan digest, native artifact hashes and application versions. Include the
feature checklist and source views when checking reconstruction fidelity.

## Outputs

Measured values and status per part and feature. Record applicable source
requirements, MDS expectations, cross-CAD deltas and coverage separately.
Include datum, measurement method and current native entity locator.

## Execution and validation

Measure the reopened BRep in the feature's datum frame. For required drawing
checks, report source limits separately from the CAD comparison threshold and
measurement uncertainty. A matching driver, comparison status or successful CLI
exit leaves the independent source check open until measured and evaluated. Use
[Drawing Evidence](../measured-reconstruction/references/drawing-evidence.md)
for asymmetric tolerances, GD&T and registered view comparisons.

Record matching-view silhouette and landmark differences separately from native
measurements. For assemblies, distinguish fixed-pose or AABB screening from
motion and interference checks performed over actual travel. Record native reopen
and exchange-file reimport independently for the required delivery formats.

For legacy dual-target runs, collect both outputs and use
`cad-agent compare-cad ID --report REPORT` in the same workspace. Compare bounds,
volume, centroid, holes and body counts in compatible local frames. Check section
and feature coverage where applicable. Use `cad-agent verify ID --require-native`
to verify sealed files. Label synthetic error and unknown-mesh fit residuals by
their source.

For M2 hybrid jobs use `native WORKSPACE verify ID` and `native WORKSPACE compare ID`
through the M2 entry point. Compare job digest, host version, named body classes,
hashes and independent native reopen.
Report solid, analytical mesh, sheet, display and STEP coverage per host.
Use geometry distances or explicit source topology comparisons for claims about
preservation. A graphics overlay is display evidence only. [M2 quickstart](../../../README_M2.md)

## Local runtime

Use the shared runtime for CLI or desktop operations. [Local CAD runtime](../design-intake/references/local-cad-runtime.md)
