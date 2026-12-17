"""Validated configuration interfaces."""

from .loader import load_workflow_config
from .schemas import WorkflowConfig

__all__ = [
    "WorkflowConfig",
    "load_workflow_config",
]
