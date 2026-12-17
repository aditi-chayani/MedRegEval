
# MedRegEval Architecture

## Design Principles

MedRegEval is designed around the following principles:

1. Registration-method independence.
2. Dataset independence.
3. Physical-coordinate awareness.
4. Reproducibility.
5. Modular implementation.
6. Scientific transparency.
7. Automated validation.

## Processing Pipeline

Input images and segmentation masks
    -> Input validation
    -> Reference geometry standardization
    -> Quantitative evaluation
    -> Standardized visualization
    -> Structured result export

## Coordinate Convention

The planned internal medical imaging coordinate convention is LPS.

Image orientation, origin, spacing, and direction must be
validated before quantitative evaluation.

## Reference Geometry

The fixed image defines the evaluation reference geometry.

Registered images and masks must be represented in the
appropriate fixed reference space.

Geometry mismatches must not be silently ignored.

## Visualization Reproducibility

Slice positions, display windows, regions of interest,
camera parameters, and rendering settings must be
consistent across methods for a given comparison.

## Data Privacy

The repository must not contain restricted medical imaging data.