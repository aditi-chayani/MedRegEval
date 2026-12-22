# MedRegEval

### Medical Image Registration Evaluation Toolkit

MedRegEval is a modular Python research toolkit for standardized quantitative evaluation, anatomical visualization and statistical comparison of medical image registration outputs.

**Development status:** Research release candidate — v1.0.0rc2

**Supported test environments:** Python 3.11 and 3.12 on Windows, Linux and macOS, subject to the optional dependency and rendering requirements described in the documentation.

## Overview

Reliable comparison of medical image registration methods requires consistent anatomical definitions, physical image geometry, evaluation metrics and visualization conventions.

MedRegEval provides a unified framework for evaluating registered segmentation masks against fixed reference masks, generating standardized anatomical visualizations, comparing multiple registration methods and producing reproducible research reports.

The toolkit evaluates registration outputs. It does not perform image registration itself.

## Framework

```mermaid
flowchart TD
    A[Fixed reference image and mask] --> C[Physical geometry and label validation]
    B[Registered images and masks] --> C
    C --> D[Quantitative evaluation]
    C --> E[Standardized 2D and 3D visualization]
    D --> F[Matched-case statistical comparison]
    F --> G[Research reports and reproducibility metadata]
    E --> H[Optional visual report assembly]
    H --> G
```

## Key features

| Component | Capabilities |
|---|---|
| Quantitative evaluation | Dice, IoU, HD95 and ASSD |
| Image geometry | Physical spacing, origin, direction and reference-grid validation |
| Multi-label evaluation | Individual and combined anatomical label definitions |
| Batch processing | Manifest-driven evaluation of multiple cases and methods |
| 2D visualization | Anatomical slices, contours, overlays, checkerboards and shared reference plans |
| 3D visualization | Surface reconstruction, standardized cameras and surface-distance maps |
| Statistical analysis | Matched-case summaries, bootstrap intervals, Friedman and Wilcoxon tests, Holm correction |
| Reporting | CSV, JSON, HTML and Markdown outputs |
| Reproducibility | Input fingerprints, configuration metadata and deterministic statistical settings |

## Installation

Clone the repository after obtaining the appropriate access permissions.

```bash
git clone https://github.com/aditi-chayani/MedRegEval.git
cd MedRegEval
```

### Windows

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### Linux and macOS

```bash
python3.11 -m venv .venv
source .venv/bin/activate
```

### Core installation

```bash
python -m pip install -e .
```

### Full research installation

```bash
python -m pip install -e ".[viz3d,reporting]"
```

### Developer installation

```bash
python -m pip install -e ".[dev,viz3d,reporting,docs,benchmark,release]"
```

Verify the installation:

```bash
medregeval version
medregeval doctor
medregeval --help
```

## Quick start

The following example uses synthetic data and does not require access to a clinical dataset.

Install the reporting dependencies before running the integrated workflow.

```bash
python -m pip install -e ".[reporting]"
python examples/generate_synthetic_data.py
medregeval validate-config --config configs/workflow_synthetic.yaml
medregeval run --manifest data/synthetic/manifest.csv --config configs/workflow_synthetic.yaml --output outputs/demo
```

The generated research report is available at:

`outputs/demo/comparison/research_report.html`

For identical nonempty segmentation masks, the expected evaluation results are:

| Metric | Expected value |
|---|---:|
| Dice | 1.0 |
| IoU | 1.0 |
| HD95 | 0.0 mm |
| ASSD | 0.0 mm |

The synthetic example is intended to demonstrate software behaviour, not clinical registration performance.

## Input data

Batch evaluation uses a CSV manifest containing the following required columns:

```csv
case_id,method,fixed_mask,registered_mask
case_001,affine,case_001/fixed.nii.gz,case_001/affine.nii.gz
case_001,bspline,case_001/fixed.nii.gz,case_001/bspline.nii.gz
```

Paths may be absolute or relative to the manifest directory.

All registered masks must correspond to the same fixed reference geometry for a given case.

See [Data Format](docs/data_format.md) for further information.

## Evaluation metrics

| Metric | Interpretation | Preferred direction |
|---|---|---|
| Dice | Foreground overlap | Higher |
| IoU | Intersection relative to union | Higher |
| HD95 | Robust bidirectional boundary distance in millimetres | Lower |
| ASSD | Pooled mean bidirectional boundary distance in millimetres | Lower |

HD95 is defined as the maximum of the directional 95th percentiles. ASSD uses equally weighted boundary voxels.

These conventions may differ from other medical imaging libraries.

See [Evaluation Metrics](docs/metrics.md) and [Methodology](docs/methodology.md).

## Standardized 2D visualization

MedRegEval supports axial, coronal and sagittal visualization with reference-based slice sampling and consistent display settings.

![Synthetic axial registration comparison](docs/assets/synthetic_axial.png)

*Example generated using synthetic data. No patient imaging is shown.*

## Standardized 3D visualization

Anatomical surfaces can be reconstructed from discrete segmentation masks and visualized using reusable camera plans.

![Synthetic three-dimensional surface comparison](docs/assets/synthetic_3d.png)

*Example of synthetic fixed and registered anatomical surfaces.*

### Surface-distance visualization

![Synthetic surface-distance visualization](docs/assets/synthetic_surface_distance.png)

Surface-distance visualizations use mesh-based distances and are distinct from the boundary-voxel metrics used for quantitative evaluation.

## Statistical comparison

MedRegEval supports descriptive statistics, matched-case analysis, percentile bootstrap confidence intervals, Friedman tests, paired Wilcoxon tests, Holm correction and baseline improvement analysis.

Statistical conclusions require appropriate assumptions about case independence, missing data and the study design.

## Scientific validation

The repository includes automated tests and independent analytical validation utilities.

```bash
python validation/validate_metrics.py
python -m pytest -v
```

See [Scientific Validation](docs/scientific_validation.md) for the validation scope and methodology.

## Documentation

- [Installation](docs/installation.md)
- [Quick Start](docs/quickstart.md)
- [Configuration](docs/configuration.md)
- [Evaluation Metrics](docs/metrics.md)
- [Methodology](docs/methodology.md)
- [Data Format](docs/data_format.md)
- [Comparison and Reporting](docs/comparison_reporting.md)
- [Reproducibility](docs/reproducibility.md)
- [Scientific Validation](docs/scientific_validation.md)
- [Research Usage](docs/research_usage.md)
- [Limitations](docs/limitations.md)
- [CLI Reference](docs/cli_reference.md)
- [Python API](docs/api_reference.md)

Build the documentation locally:

```bash
python -m pip install -e ".[docs]"
python -m mkdocs build --strict
python -m mkdocs serve
```

## Reproducibility and confidentiality

MedRegEval records configuration information, input fingerprints and execution metadata.

Research datasets, patient information and confidential evaluation outputs must not be committed to the repository.

Generated metadata may contain local file paths and case identifiers. Review these files before sharing them.

## Limitations

MedRegEval is a research toolkit undergoing scientific validation. Synthetic tests do not establish clinical validity or performance on every medical imaging dataset.

Anatomical label definitions, reference geometry and statistical assumptions must be confirmed for each research application.

See [Limitations](docs/limitations.md).

## Citation

Software citation information is available in [CITATION.cff](CITATION.cff).

## Contributing

Contributions should include appropriate tests, documentation and scientific justification.

See [Contributing](docs/contributing.md).

## Research disclaimer

MedRegEval is intended for research use only. It is not a validated clinical diagnostic, treatment-planning or medical decision-making tool.