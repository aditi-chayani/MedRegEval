"""Binary segmentation overlap metrics."""

import numpy as np


def validate_binary_masks(
    fixed: np.ndarray,
    registered: np.ndarray,
) -> tuple[np.ndarray, np.ndarray]:
    """Validate and convert two binary masks."""
    fixed = np.asarray(fixed)
    registered = np.asarray(registered)

    if fixed.shape != registered.shape:
        raise ValueError("Mask shapes do not match.")

    if fixed.ndim != 3:
        raise ValueError("Masks must be three-dimensional.")

    if not np.all(np.isin(fixed, [0, 1])):
        raise ValueError("Fixed mask must be binary.")

    if not np.all(np.isin(registered, [0, 1])):
        raise ValueError("Registered mask must be binary.")

    return fixed.astype(bool), registered.astype(bool)


def overlap_metrics(
    fixed: np.ndarray,
    registered: np.ndarray,
) -> dict[str, float]:
    """Calculate Dice and IoU for binary masks."""
    fixed, registered = validate_binary_masks(
        fixed,
        registered,
    )

    fixed_count = int(np.count_nonzero(fixed))
    registered_count = int(np.count_nonzero(registered))

    intersection = int(np.count_nonzero(fixed & registered))

    union = fixed_count + registered_count - intersection
    denominator = fixed_count + registered_count

    if denominator == 0:
        return {
            "dice": float("nan"),
            "iou": float("nan"),
        }

    return {
        "dice": 2.0 * intersection / denominator,
        "iou": intersection / union,
    }


def dice_score(
    fixed: np.ndarray,
    registered: np.ndarray,
) -> float:
    """Return the Dice similarity coefficient."""
    return overlap_metrics(fixed, registered)["dice"]


def iou_score(
    fixed: np.ndarray,
    registered: np.ndarray,
) -> float:
    """Return the intersection over union."""
    return overlap_metrics(fixed, registered)["iou"]
