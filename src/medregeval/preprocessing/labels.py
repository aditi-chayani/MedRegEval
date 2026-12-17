"""Segmentation label validation and extraction."""

import numpy as np


def validate_label_array(array: np.ndarray) -> None:
    """Validate a discrete segmentation label map."""
    if array.ndim != 3:
        raise ValueError("Segmentation must be three-dimensional.")

    if not np.issubdtype(array.dtype, np.number):
        raise ValueError("Segmentation must contain numeric labels.")

    if not np.all(np.isfinite(array)):
        raise ValueError("Segmentation contains NaN or infinity.")

    if np.any(array < 0):
        raise ValueError("Negative segmentation labels are unsupported.")

    if not np.all(array == np.floor(array)):
        raise ValueError(
            "Segmentation contains non-integer labels. "
            "Probability maps must be converted explicitly."
        )


def get_unique_labels(array: np.ndarray) -> list[int]:
    """Return all unique labels in a segmentation."""
    validate_label_array(array)

    return [int(value) for value in np.unique(array)]


def normalize_label_values(
    values: int | list[int],
) -> list[int]:
    """Normalize one or more label IDs."""
    if isinstance(values, int) and not isinstance(values, bool):
        values = [values]

    if not isinstance(values, list) or not values:
        raise ValueError("Expected a label ID or a non-empty list.")

    if any(
        not isinstance(value, int) or isinstance(value, bool) or value < 0
        for value in values
    ):
        raise ValueError("Label IDs must be non-negative integers.")

    return sorted(set(values))


def extract_label(
    array: np.ndarray,
    values: int | list[int],
) -> np.ndarray:
    """Extract a binary mask for one or more label IDs."""
    values = normalize_label_values(values)

    return np.isin(array, values)
