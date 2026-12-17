# Contributing to MedRegEval

Thank you for your interest in contributing to MedRegEval.

## Development Setup

Clone the repository, create a Python virtual environment, and install the development dependencies:

```bash
python -m pip install -e ".[dev,viz3d]"
```

## Development Guidelines

- Keep implementations independent of specific datasets and registration algorithms.
- Use physical spatial coordinates when working with medical imaging geometry.
- Document all metric definitions, units, assumptions, and edge cases.
- Include type annotations and descriptive docstrings.
- Add automated tests for new functionality.
- Maintain consistent visualization settings across registration methods.
- Avoid introducing undocumented preprocessing steps.

## Branching Workflow

Create a separate branch for each new feature or bug fix.

Examples:

- `feature/overlap-metrics`
- `feature/surface-metrics`
- `feature/slice-sampling`
- `feature/3d-rendering`
- `fix/image-geometry-validation`

## Code Quality

Before submitting changes, run:

```bash
ruff check .
ruff format --check .
python -m pytest
```

## Data Privacy

Do not commit patient images, restricted datasets, identifiable information, access credentials, or confidential research outputs.

Use synthetic data for automated tests and public examples.

## Pull Requests

Pull requests should describe the purpose of the changes, implementation decisions, validation performed, and any known limitations.

Contributions should comply with applicable institutional research and data-governance requirements.