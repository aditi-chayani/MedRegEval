# Research Usage

## Recommended evaluation procedure

Before evaluating a medical image registration study:

1. Define the scientific question and intended anatomical regions.
2. Confirm dataset-specific segmentation label mappings.
3. Establish fixed and moving image conventions.
4. Generate registered images and segmentation masks externally.
5. Verify physical reference geometry.
6. Define the evaluation cohort and exclusion criteria.
7. Create a consistent manifest for all registration methods.
8. Select metric definitions and statistical procedures.
9. Execute the evaluation workflow.
10. Inspect quantitative results, missing observations and visual comparisons.
11. Review scientific assumptions before drawing conclusions.

## Fair comparison between registration methods

All methods should be evaluated against the same fixed reference masks, anatomical definitions and metric conventions.

Matched-case summaries should be accompanied by coverage information describing missing or undefined observations.

## Longitudinal medical imaging

The biological meaning of anatomical changes between time points must be considered.

Overlap or surface-distance measurements alone do not establish biological correspondence or clinically meaningful registration accuracy.

## Reproducible visualization

Generate reference-based slice and camera plans and reuse them across registration methods for the same case.

Do not independently select visually favourable slices or camera viewpoints for each method.

## Research data

Restricted datasets and confidential outputs must remain within authorized research environments.

Only approved synthetic examples and non-sensitive software artifacts should be included in the repository.

## Scientific reporting

Report the MedRegEval version, evaluation configuration, anatomical definitions, reference convention, metric implementation conventions, statistical assumptions and relevant limitations.

The toolkit is intended to support transparent research evaluation rather than replace scientific judgment.