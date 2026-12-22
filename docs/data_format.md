# Data Format and Input Requirements

## Images and masks

MedRegEval operates on three-dimensional scalar medical images and discrete segmentation masks readable by SimpleITK.

Segmentation masks must contain finite, non-negative integer-valued labels.

Probability maps must be converted explicitly into discrete segmentation masks before evaluation.

## Reference convention

The fixed reference mask defines the target physical coordinate grid.

The registered mask must represent the moving segmentation after transformation into the fixed reference space.

For longitudinal tumour ablation studies, the intended pre- and post-intervention reference convention must be established before evaluation.

## Batch manifest

The manifest is a CSV file with the following required columns:

| Column | Description |
|---|---|
| case_id | Unique case identifier |
| method | Registration method identifier |
| fixed_mask | Path to the fixed reference mask |
| registered_mask | Path to the registered segmentation mask |

Example:

```csv
case_id,method,fixed_mask,registered_mask
case_001,affine,case_001/fixed.nii.gz,case_001/affine.nii.gz
case_001,bspline,case_001/fixed.nii.gz,case_001/bspline.nii.gz
case_002,affine,case_002/fixed.nii.gz,case_002/affine.nii.gz
case_002,bspline,case_002/fixed.nii.gz,case_002/bspline.nii.gz
```

Relative paths are resolved against the manifest directory.

Duplicate case-method combinations are not permitted.

The same fixed reference must be used for all methods associated with a case.

## Label configuration

Example:

```yaml
labels:
  kidney: 1
  tumor: 2
```

Combined labels are also supported:

```yaml
labels:
  kidney_tissue: 1
  tumor: 2
  kidney_with_tumor: [1, 2]
```

These mappings are illustrative and must not be assumed to describe every dataset.

## Geometry mismatch policy

The default error policy rejects incompatible physical image grids.

Optional identity resampling uses nearest-neighbour interpolation for segmentation masks.

## Outputs

The evaluation workflow produces per-case metrics, method summaries, error information, statistical comparisons and reproducibility metadata.

Distance metrics are reported in millimetres. Foreground volumes are reported in millilitres.

## Confidentiality

Use pseudonymous case identifiers and keep restricted datasets outside the repository.

Generated manifests, reports and metadata may contain sensitive identifiers or file paths and must be reviewed before sharing.