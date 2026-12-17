# Configuration

MedRegEval uses YAML configuration files to define
evaluation and reporting settings.

## Evaluation

The evaluation section specifies anatomical labels,
geometry mismatch policies and error handling.

## Geometry

The default mismatch policy is error.

Resampling is optional and does not perform registration.
It should only be used for images that already share
the intended physical coordinate system.

## Comparison

The comparison section defines selected methods,
the baseline, ranking statistics and hypothesis tests.

## Visualization

Optional visual comparison manifests reference
existing standardized slice and camera plans.

## Validation

Workflow configuration files are validated using
Pydantic schemas.

Unknown fields and invalid values are rejected.

Use medregeval validate-config to inspect a
configuration before running an experiment.