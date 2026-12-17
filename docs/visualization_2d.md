# Standardized 2D Visualization

## Overview

MedRegEval provides reproducible 2D visualization of scalar 3D medical images and segmentation masks. Visualization settings are derived from a fixed reference image and can be reused across registration methods.

## Supported features

- Axial, coronal and sagittal slice extraction.
- Configurable numbers of unique slices.
- Uniform, centre, ROI-based and explicit slice sampling.
- CT windowing and reference-based percentile normalization.
- Fixed and registered segmentation contours.
- Checkerboard, image fusion and normalized intensity difference maps.
- Physical aspect ratio correction.
- Anatomical orientation markers.
- Paginated slice montages.
- PNG and PDF exports.
- CSV slice metadata and reusable JSON visualization plans.

## Geometry requirements

Images must be scalar 3D volumes. Images are reoriented to canonical LPS orientation. Oblique grids are rejected and require explicit preprocessing.

Registered images and masks must match the geometry of the fixed reference after canonical reorientation. Visualization does not perform registration or automatic resampling.

## Reproducibility

A visualization plan stores the fixed reference fingerprint, image geometry, selected slice indices, physical positions, intensity limits and rendering settings.

The same plan should be reused for all registration methods associated with a given fixed reference image.

## Interpretation

Intensity difference maps represent differences between normalized display intensities. They should not be interpreted as direct registration error maps, especially when comparing pre-intervention and post-intervention images.

## Current limitations

The current implementation uses full in-plane fields of view and reference-based slice selection. Shared in-plane cropping, separate multi-label contour legends, combined multi-method figures and standardized 3D visualization are planned extensions.

MedRegEval is intended for research use and is not a validated clinical diagnostic tool.