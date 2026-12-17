"""Physical surface-distance metrics for binary masks."""

import numpy as np
from scipy.ndimage import (
    binary_erosion,
    distance_transform_edt,
    generate_binary_structure,
)

from medregeval.metrics.overlap import validate_binary_masks


def extract_surface(mask: np.ndarray) -> np.ndarray:
    """Extract boundary voxels using 6-connectivity."""
    mask = np.asarray(mask, dtype=bool)

    structure = generate_binary_structure(
        rank=3,
        connectivity=1,
    )

    eroded = binary_erosion(
        mask,
        structure=structure,
        border_value=0,
    )

    return mask & ~eroded


def directed_surface_distances(
    source_surface: np.ndarray,
    target_surface: np.ndarray,
    spacing_zyx: tuple[float, float, float],
) -> np.ndarray:
    """Find nearest target distances for source surface voxels."""
    distance_map = distance_transform_edt(
        ~target_surface,
        sampling=spacing_zyx,
    )

    return distance_map[source_surface]


def surface_metrics(
    fixed: np.ndarray,
    registered: np.ndarray,
    spacing_zyx: tuple[float, float, float],
) -> dict[str, float]:
    """Calculate HD95 and ASSD in physical millimetres."""
    fixed, registered = validate_binary_masks(
        fixed,
        registered,
    )

    spacing = np.asarray(spacing_zyx, dtype=float)

    if (
        spacing.shape != (3,)
        or not np.all(np.isfinite(spacing))
        or np.any(spacing <= 0)
    ):
        raise ValueError("Spacing must contain three positive finite values.")

    if not fixed.any() or not registered.any():
        return {
            "hd95_mm": float("nan"),
            "assd_mm": float("nan"),
        }

    fixed_surface = extract_surface(fixed)
    registered_surface = extract_surface(registered)

    distances_forward = directed_surface_distances(
        fixed_surface,
        registered_surface,
        tuple(spacing),
    )

    distances_backward = directed_surface_distances(
        registered_surface,
        fixed_surface,
        tuple(spacing),
    )

    hd95 = max(
        np.percentile(distances_forward, 95),
        np.percentile(distances_backward, 95),
    )

    assd = (distances_forward.sum() + distances_backward.sum()) / (
        distances_forward.size + distances_backward.size
    )

    return {
        "hd95_mm": float(hd95),
        "assd_mm": float(assd),
    }


def hd95_score(
    fixed: np.ndarray,
    registered: np.ndarray,
    spacing_zyx: tuple[float, float, float],
) -> float:
    """Return the symmetric HD95 distance."""
    return surface_metrics(
        fixed,
        registered,
        spacing_zyx,
    )["hd95_mm"]


def assd_score(
    fixed: np.ndarray,
    registered: np.ndarray,
    spacing_zyx: tuple[float, float, float],
) -> float:
    """Return the average symmetric surface distance."""
    return surface_metrics(
        fixed,
        registered,
        spacing_zyx,
    )["assd_mm"]
