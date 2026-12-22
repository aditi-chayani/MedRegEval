# Scientific Validation

## Objective

Scientific validation is intended to establish that MedRegEval implements its documented evaluation conventions correctly for tested scenarios.

## Validation strategy

The validation framework includes:

1. Analytical examples with known metric values.
2. Independent coordinate-based reference calculations.
3. Physical image geometry regression tests.
4. Statistical edge-case tests.
5. End-to-end reproducibility tests.
6. Cross-platform package and installation checks.

## Analytical metric validation

| Scenario | Expected result |
|---|---|
| Identical nonempty masks | Dice = 1, IoU = 1, HD95 = 0, ASSD = 0 |
| Disjoint isolated voxels | Zero overlap and known physical distance |
| Equal-volume masks with half overlap | Dice = 0.5, IoU = 1/3 |
| Both masks empty | Undefined metrics |
| One mask empty | Zero overlap and undefined surface distances |

## Independent reference calculations

Small synthetic masks are evaluated using explicit foreground-coordinate sets and pairwise Euclidean distances.

These calculations provide an independent reference for the production overlap and distance-transform implementations.

The reference implementation uses the same documented metric definitions and boundary conventions.

## Geometry validation

Tests cover physical spacing, origin, direction matrices, image dimensions, nearest-neighbour mask resampling and the conversion between XYZ image coordinates and ZYX array coordinates.

## Statistical validation

Tests cover matched-case selection, missing observations, Holm correction, tied results, insufficient sample sizes, bootstrap reproducibility and improvement direction.

## Reproducibility

Repeated synthetic workflows are compared using numerical outputs, statistical tables and input/configuration fingerprints.

Execution timestamps and runtime measurements are not expected to be identical.

## Running validation

```bash
python validation/validate_metrics.py
python -m pytest -v
```

The analytical validation script produces a JSON report.

Full integration test results and coverage reports are available through the repository's GitHub Actions workflows.

## Interpretation

Passing these tests establishes correctness for the tested synthetic scenarios.

It does not establish clinical validity, dataset-specific anatomical correctness or statistical independence of real-world observations.

Real-world validation and collaborator review remain necessary before stable scientific release.