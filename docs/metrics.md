
# Evaluation Metrics

MedRegEval evaluates registered segmentation masks against
fixed reference segmentation masks.

## Spatial Requirements

Both masks must occupy the same physical reference grid.

The following properties are validated:

- Image dimensions
- Image size
- Voxel spacing
- Physical origin
- Direction matrix

Identity resampling is optional and must not be used as a
substitute for image registration.

## Dice Similarity Coefficient

Dice is calculated as twice the foreground intersection
divided by the sum of foreground voxel counts.

Range: 0 to 1.
Higher values indicate greater overlap.

## Intersection over Union

IoU is calculated as the foreground intersection divided
by the foreground union.

Range: 0 to 1.
Higher values indicate greater overlap.

## Surface Extraction

Boundary voxels are identified using binary erosion with
6-connectivity and zero-valued exterior boundaries.

Distances are measured between boundary voxel centres.

## HD95

The symmetric HD95 is defined as the maximum of the two
directional 95th percentile surface distances.

Distances are calculated using physical voxel spacing.

Units: millimetres.
Lower values indicate better surface alignment.

## ASSD

ASSD is defined as the pooled mean of both directional
surface-distance arrays.

Each boundary voxel receives equal weight.

Units: millimetres.
Lower values indicate better surface alignment.

## Empty Masks

If both masks are empty, Dice and IoU are undefined.

If only one mask is empty, Dice and IoU equal zero.

Surface-distance metrics are undefined if either mask
is empty.

Undefined values are represented as NaN in memory,
empty fields in CSV, and null in JSON.

## Statistical Reporting

Statistics are calculated separately for each method,
anatomical label and metric.

Standard deviation uses the sample convention (ddof=1).

Matched-case summaries include only cases with defined
metric values for all requested methods.

## Limitations

Boundary-voxel distances are not identical to
continuous mesh or surface-area-weighted distances.

Results may differ from implementations using
alternative HD95 or ASSD conventions.

The toolkit is intended for research use and is not
validated for clinical decision-making.