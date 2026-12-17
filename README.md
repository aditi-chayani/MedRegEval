# MedRegEval

**A modular toolkit for standardized medical image registration evaluation and reproducible visualization.**

![Development Status](https://img.shields.io/badge/status-in_development-orange)
![Python](https://img.shields.io/badge/python-3.11%2B-blue)
![Version](https://img.shields.io/badge/version-0.1.0-blue)

## Overview

MedRegEval is a research-oriented Python toolkit being developed to provide consistent quantitative evaluation and reproducible 2D and 3D visualization of medical image registration outputs across datasets, anatomical structures, imaging modalities, and registration algorithms.

The toolkit is designed to remain independent of the underlying registration method, enabling standardized comparisons between classical and learning-based registration approaches.

## Project Objectives

- Provide consistent implementations of medical image evaluation metrics.
- Support single-case, batch, and multi-label evaluation.
- Generate standardized anatomical slice views.
- Enable configurable extraction of numbered 2D slices.
- Provide reproducible 3D visualization using fixed anatomical camera viewpoints.
- Ensure consistent spatial geometry and visualization settings across registration methods.
- Export structured results for downstream analysis and scientific reporting.

## Development Status

MedRegEval is currently in early development.

| Feature | Status |
|---|---|
| Python package architecture | Initial implementation |
| Command-line interface | Initial implementation |
| Automated testing | Initial implementation |
| Dice and IoU | Planned |
| HD95 and ASSD | Planned |
| Single-case evaluation | Planned |
| Batch evaluation | Planned |
| Standardized 2D visualization | Planned |
| Configurable slice extraction | Planned |
| Standardized 3D visualization | Planned |
| Multi-method comparison | Planned |

## Installation

Python 3.11 or later is required.

Clone the repository:

```bash
git clone https://github.com/YOUR_USERNAME/MedRegEval.git
cd MedRegEval
```

Create and activate a virtual environment.

Windows PowerShell:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Linux or macOS:

```bash
python3.11 -m venv .venv
source .venv/bin/activate
```

Install the core package:

```bash
python -m pip install -e .
```

Install optional 3D visualization dependencies:

```bash
python -m pip install -e ".[viz3d]"
```

Install development dependencies:

```bash
python -m pip install -e ".[dev]"
```

## Quick Start

Display the available commands:

```bash
medregeval --help
```

Check the installed version:

```bash
medregeval version
```

Display project information:

```bash
medregeval info
```

## Planned Evaluation Metrics

- Dice similarity coefficient
- Intersection over Union (IoU)
- 95th percentile Hausdorff distance (HD95)
- Average symmetric surface distance (ASSD)

Additional metrics will be introduced as optional modules.

## Planned Visualization Capabilities

### 2D Visualization

- Axial, coronal, and sagittal views
- Configurable number of equally spaced slices
- Reference-based region-of-interest sampling
- Numbered slice exports
- Physical-coordinate metadata
- Segmentation contour overlays
- Multi-method comparison montages

### 3D Visualization

- Anatomical surface mesh rendering
- Fixed anatomical camera viewpoints
- Orthographic projection
- Reference and registered surface overlays
- Reproducible camera configuration export

## Repository Structure

```text
src/medregeval/    Core Python package
tests/            Automated tests
configs/          Evaluation configurations
examples/         Usage examples
docs/             Technical documentation
notebooks/        Demonstration notebooks
sample_data/      Synthetic data documentation
```

## Testing

Run the automated tests:

```bash
python -m pytest
```

Run code quality checks:

```bash
ruff check .
ruff format --check .
```

## Data Privacy

This repository is intended to contain source code, documentation, and approved synthetic examples only.

Patient imaging data, protected health information, restricted datasets, access credentials, and confidential research outputs must not be committed to this repository.

## Research Context

The initial motivation for MedRegEval is the need for standardized evaluation and visualization of medical image registration in image-guided tumour ablation research.

The toolkit is designed to support broader applications in medical image analysis.

## Disclaimer

MedRegEval is intended for research and software development purposes. It is not validated for clinical diagnosis or clinical decision-making.

## License

Licensing and public distribution permissions are pending confirmation.

## Maintainer

Aditi Chayani