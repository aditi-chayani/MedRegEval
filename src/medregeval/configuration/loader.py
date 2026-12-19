from pathlib import Path

import yaml

from .schemas import WorkflowConfig


def load_workflow_config(
    path: str | Path,
) -> WorkflowConfig:
    """Load and validate a workflow YAML file."""

    path = Path(path)

    if not path.is_file():
        raise FileNotFoundError(f"Configuration not found: {path}")

    with path.open(encoding="utf-8") as file:
        settings = yaml.safe_load(file)

    if not isinstance(settings, dict):
        raise ValueError("Configuration must be a YAML mapping.")

    return WorkflowConfig.model_validate(settings)
