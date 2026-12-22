# Scientific Methodology

## Evaluation objective

MedRegEval evaluates registered segmentation masks against fixed reference segmentation masks on a common physical image grid.

Registration transformations and registered outputs are generated externally.

## Anatomical regions

An anatomical region is defined by one or more discrete segmentation label IDs.

For a segmentation image L and label set K, the corresponding foreground region is the set of voxels whose label belongs to K.

Label mappings are dataset-specific and must be confirmed before evaluation.

## Dice similarity coefficient

For foreground sets A and B:

```text
Dice = 2 × |A intersection B| / (|A| + |B|)
```

Dice ranges from zero to one, with larger values indicating greater overlap.

## Intersection over Union

```text
IoU = |A intersection B| / |A union B|
```

IoU ranges from zero to one, with larger values indicating greater overlap.

## Physical surface distances

Boundary voxels are extracted using six-connected binary erosion with a zero-valued exterior boundary.

Distances are measured between boundary voxel centres in physical millimetres.

For orthonormal image directions, Euclidean distances can be calculated from voxel-index differences and physical voxel spacing.

## HD95

Let D(A,B) represent the nearest-boundary distances from A to B.

```text
HD95 = max(percentile95(D(A,B)), percentile95(D(B,A)))
```

This definition uses the maximum of the directional 95th percentiles rather than the percentile of the pooled distance array.

## ASSD

```text
ASSD = (sum(D(A,B)) + sum(D(B,A))) /
       (number of distances in D(A,B) + number of distances in D(B,A))
```

The implementation assigns equal weight to each boundary voxel.

It is not equivalent to a continuous surface-area-weighted distance.

## Empty masks

- Both masks empty: overlap metrics are undefined.
- One mask empty: overlap metrics equal zero.
- Either mask empty: surface-distance metrics are undefined.

Undefined values are represented using NaN in memory, empty fields in CSV exports and null in JSON exports.

## Geometry validation

The fixed and registered masks must share the same image dimensions, size, spacing, origin and direction.

Identity resampling may be used to place already aligned images on a common grid. It must not be interpreted as registration.

## Statistical methodology

Matched-case analysis includes cases with defined observations for every selected method for the relevant anatomical label and metric.

Descriptive statistics and percentile bootstrap confidence intervals summarize the observations.

Friedman and Wilcoxon tests are available for matched comparisons. Holm correction is applied separately to the generated omnibus and pairwise test families.

Statistical inference requires independent observational units and appropriate study-design assumptions.

## Visualization

Two-dimensional visualization uses reference-based anatomical slice plans.

Three-dimensional visualization uses reconstructed surfaces and reusable camera plans.

Mesh-based surface-distance visualizations are distinct from quantitative boundary-voxel distances.

## Validation scope

Analytical and synthetic regression tests verify selected mathematical and software behaviours. Dataset-specific validation remains necessary before drawing scientific conclusions.