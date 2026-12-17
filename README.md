# MedRegEval

### Medical Image Registration Evaluation Toolkit

MedRegEval is a modular Python toolkit for standardized, reproducible evaluation and visualization of medical image registration and segmentation outputs.

The framework provides a unified interface for quantitative evaluation, anatomical visualization, multi-method comparison, statistical analysis and automated research reporting.

## Key Features

### Quantitative Evaluation

- Dice Similarity Coefficient
- Intersection over Union
- 95th Percentile Hausdorff Distance
- Average Symmetric Surface Distance
- Multi-label and batch evaluation
- Physical image geometry validation

### Standardized 2D Visualization

- Axial, coronal and sagittal anatomical views
- Configurable slice sampling
- Consistent slice identifiers
- Segmentation overlays and contours
- Reusable reference-based visualization plans

### Standardized 3D Visualization

- Anatomical surface reconstruction
- Fixed anatomical camera viewpoints
- Consistent visualization scale
- Multi-method surface comparisons

### Statistical Analysis

- Matched-case and available-case comparisons
- Descriptive statistics
- Bootstrap confidence intervals
- Friedman and Wilcoxon statistical tests
- Holm multiple-testing correction
- Baseline improvement analysis

### Research Reporting

- Automated HTML and Markdown reports
- Publication-format quantitative figures
- CSV and JSON exports
- Standardized comparison montages
- Reproducibility metadata

## Installation

Clone the authorized repository and create a Python virtual environment.

Install the core package:

`python -m pip install -e .`

Install optional research functionality:

`python -m pip install -e ".[viz3d,reporting]"`

## Quick Start

Verify the installation:

`medregeval doctor`

Generate synthetic test data:

`python examples/generate_synthetic_data.py`

Run the integrated evaluation workflow:

`medregeval run --manifest data/synthetic/manifest.csv --config configs/workflow_synthetic.yaml --output outputs/demo`

Open the generated research report in a web browser.

## Design Principles

MedRegEval is designed to be dataset-independent, registration-method-independent, extensible and reproducible.

The package evaluates registration outputs rather than implementing a specific registration algorithm.

## Documentation

Technical documentation is available in the docs directory and can be built locally using MkDocs.

## Research Applications

MedRegEval can support image-guided intervention research, longitudinal medical image analysis, segmentation evaluation and comparative registration studies.

## Contributing

Contributions should include automated tests, documentation and appropriate scientific validation.

## Citation

Please refer to CITATION.cff for software citation information.

## Research Disclaimer

MedRegEval is intended for research use only and is not a validated clinical diagnostic or treatment-planning tool.

Restricted medical imaging datasets and confidential research outputs are not included in this repository.