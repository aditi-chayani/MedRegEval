"""Single-case and batch evaluation."""

from medregeval.evaluation.batch import evaluate_batch
from medregeval.evaluation.single_case import evaluate_case

__all__ = ["evaluate_batch", "evaluate_case"]
