# Limitations

## Research release status

MedRegEval is research software undergoing validation. It is not a clinically validated medical device or diagnostic system.

## Registration

The toolkit evaluates registration outputs and does not estimate registration transformations.

Incorrect transformations, reference conventions or segmentation inputs can produce misleading evaluation results.

## Anatomical definitions

Label IDs and combined anatomical regions depend on the dataset.

Default configuration files are examples and require verification before application to research data.

## Physical geometry

Quantitative evaluation requires a common physical reference grid and supported image direction matrices.

Two-dimensional anatomical visualization may reject oblique orientations.

Identity resampling cannot correct anatomical misregistration.

## Metric conventions

HD95 uses the maximum of directional 95th percentiles.

ASSD uses equally weighted boundary voxels.

These definitions may differ from other implementations and from continuous surface-area-weighted metrics.

Undefined surface distances for empty masks are not replaced with arbitrary finite penalties.

## Statistical inference

Current statistical analysis treats case-level observations as independent.

Repeated observations from the same patient may require patient-level or clustered statistical methods.

Complete-case matching can introduce selection bias when observations are missing.

Friedman p-values use an asymptotic approximation and should be interpreted cautiously for small numbers of observations or methods.

## Visualization

Reference-based visualization plans standardize display settings but do not independently establish registration accuracy.

Large spatial discrepancies may extend beyond reference-based camera framing.

Mesh-based surface-distance maps are not numerically identical to boundary-voxel distance metrics.

## Performance

Large medical image volumes may require substantial memory.

Runtime and memory requirements depend on image dimensions, hardware, dependencies and visualization settings.

## Reproducibility

Exact numerical reproducibility may depend on dependency versions, platform and floating-point behaviour.

Environment snapshots are not universal dependency lock files.

## Confidentiality

The software does not automatically de-identify all input files, manifests, outputs or metadata.

Users are responsible for complying with institutional data-handling requirements.