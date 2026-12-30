# Engineering drawing evidence

## Read the drawing

Identify the part number, revision, configuration, drawing purpose, units and
projection convention. Inspect the dimensioned views, sections, detail callouts
and applicable notes together. For a PDF, check extracted labels against the
rendered sheet so dimension arrows and datums stay attached to the right geometry.
Use a named observer or view frame for handedness and check mirrored and rear
views explicitly. Keep clearance envelopes and reference dimensions in their
stated roles.

Use stated dimensions and their datums first, followed by valid derivations from
compatible evidence. Honor `DO NOT SCALE`. Where scaling is allowed, use a
justified calibration for the relevant view and region and mark the value as
estimated. Keep alternative revisions and conflicting dimensions separately.
An unreadable or ambiguous endpoint, hidden structure or unmarked edge treatment
remains open for the affected feature. Check a clearer applicable source or ask
for a targeted measurement if the gap affects required fit.

## Hand off an evidence checklist

| Field | Record |
|---|---|
| Identity and location | Part and revision, document or asset ID, PDF page or drawing sheet, view, detail or callout. |
| Geometry | Feature ID and parameter path, units, datum or frame, dimension type and the two endpoints or referenced entities. |
| Value and basis | Explicit nominal or measured value, a derived value with its signed equation and inputs, a calibrated estimate with uncertainty, or unknown. |
| Acceptance | Applicable source tolerance or GD&T, separate CAD comparison tolerance, criticality and the independent measurement method. |

In MDS 0.3.0, use an `Evidence Reference` with `document_region` for a PDF page
and link it to the affected parameter or feature. Keep the printed sheet label,
callout, signed derivation, limits or GD&T in the project evidence or validation
report where the shared schema has no field. Use `Parameter Uncertainty` for the
uncertainty of the estimate or measurement. Preserve unknown drivers without
inventing nominal values.

For example, hole center P at +18 mm and hole center Q at +58 mm from datum A give
a signed P-to-Q distance of 40 mm, provided both locations belong to the same
revision and datum. A photograph showing an apparent edge break leaves its type
and size open when the drawing and other observations do not resolve it.

## Evaluate the reopened model

Record the observed value, datum, entity or section locator, measurement method
and host result. Evaluate the source requirement and the CAD comparison threshold
separately. For example, a drawing limit of 39.98–40.02 mm and a CAD check band of
40.00 ± 0.05 mm give different results at 40.03 mm. A CAD check can pass while the
source limit fails. Retain asymmetric limits and GD&T as specified and keep
checks awaiting suitable geometry, datums or measurement evidence unverified.

When a drawing or calibrated image can be registered to a model view, record the
projection, scale and alignment anchors. Report contour or landmark deviations
in pixels or in engineering units justified by the calibration. Track these
independently of section measurements, motion, interference and export readback.

Workflow reference [ReCAD engineering drawings](https://github.com/hanyu040304/recad/blob/main/skills/fusion-reverse-modeling/references/engineering-drawings.md).
