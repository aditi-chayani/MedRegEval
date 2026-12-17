import numpy as np


def ct_window(
    level: float = 40.0,
    width: float = 400.0,
) -> tuple[float, float]:
    """Convert CT window level and width to limits."""

    if not np.isfinite([level, width]).all():
        raise ValueError("Window parameters must be finite.")

    if width <= 0:
        raise ValueError("Window width must be positive.")

    return level - width / 2, level + width / 2


def percentile_window(
    reference: np.ndarray,
    lower: float = 1.0,
    upper: float = 99.0,
) -> tuple[float, float]:
    """Calculate intensity limits from the fixed image."""

    if not 0 <= lower < upper <= 100:
        raise ValueError("Invalid percentile range.")

    values = reference[np.isfinite(reference)]

    if values.size == 0:
        raise ValueError("No finite reference intensities.")

    low, high = np.percentile(
        values,
        [lower, upper],
    )

    if high <= low:
        high = low + 1.0

    return float(low), float(high)


def normalize_for_display(
    image: np.ndarray,
    limits: tuple[float, float],
) -> np.ndarray:
    """Normalize an image to the display range [0, 1]."""

    low, high = limits

    if not np.isfinite([low, high]).all() or high <= low:
        raise ValueError("Invalid intensity limits.")

    image = np.asarray(image, dtype=np.float32)

    result = (image - low) / (high - low)

    result = np.nan_to_num(
        result,
        nan=0.0,
        posinf=1.0,
        neginf=0.0,
    )

    return np.clip(result, 0.0, 1.0)
