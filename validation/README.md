# Scientific Validation

This directory contains standalone scientific validation utilities for MedRegEval.

## Analytical metric validation

Run the following command from the repository root after installing MedRegEval:

```bash
python validation/validate_metrics.py
```

The validation script compares the implemented metrics against analytically known results for synthetic segmentation masks.

The validation scenarios include:

- Identical masks.
- Known physical displacement.
- Anisotropic voxel spacing.
- Both masks empty.
- One mask empty.

The script produces a machine-readable JSON report and returns a nonzero exit status if a validation case fails.

## Independent regression tests

Additional scientific regression tests are located in the `tests/` directory. These include independent coordinate-based reference calculations, physical geometry tests, statistical edge cases and numerical reproducibility tests.

## Scope

These validation procedures establish software correctness for the tested synthetic scenarios. They do not establish clinical validity or generalization to every medical imaging dataset.

Dataset-specific label definitions, registration conventions and statistical assumptions must be verified independently before research conclusions are drawn.