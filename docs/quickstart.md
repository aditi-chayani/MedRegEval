# Quick Start

## Generate Synthetic Data

```bash
python examples/generate_synthetic_data.py
```

## Validate Configuration

```bash
medregeval validate-config --config configs/workflow_synthetic.yaml
```

## Run the Evaluation Workflow

```bash
medregeval run --manifest data/synthetic/manifest.csv --config configs/workflow_synthetic.yaml --output outputs/demo
```

## Inspect Results

The output directory contains:

- Evaluation metrics
- Statistical summaries
- Research figures
- HTML and Markdown reports
- Reproducibility metadata

Open the generated comparison/research_report.html file
using a web browser.

## Important

Synthetic data is intended for software testing only.
It must not be interpreted as clinical research evidence.

## Prerequisites

Install MedRegEval with the reporting dependencies:

```bash
python -m pip install -e ".[reporting]"
```

Run all commands from the repository root.

The example uses synthetic data and requires no clinical
or restricted medical imaging datasets.