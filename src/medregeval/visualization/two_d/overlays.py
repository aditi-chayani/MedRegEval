import numpy as np


def validate_pair(
    fixed: np.ndarray,
    registered: np.ndarray,
) -> None:
    if fixed.ndim != 2 or registered.ndim != 2:
        raise ValueError("Expected two 2D images.")

    if fixed.shape != registered.shape:
        raise ValueError("Image shapes must match.")


def checkerboard(
    fixed: np.ndarray,
    registered: np.ndarray,
    tiles: int = 8,
) -> np.ndarray:
    """Alternate fixed and registered image tiles."""

    validate_pair(fixed, registered)

    rows, cols = fixed.shape

    if not 1 <= tiles <= min(rows, cols):
        raise ValueError("Invalid checkerboard tile count.")

    yy, xx = np.indices(fixed.shape)

    pattern = (yy * tiles // rows + xx * tiles // cols) % 2 == 0

    return np.where(pattern, fixed, registered)


def blend_images(
    fixed: np.ndarray,
    registered: np.ndarray,
    alpha: float = 0.5,
) -> np.ndarray:
    """Blend two normalized images."""

    validate_pair(fixed, registered)

    if not 0 <= alpha <= 1:
        raise ValueError("Alpha must be between 0 and 1.")

    return (1 - alpha) * fixed + alpha * registered


def difference_map(
    fixed: np.ndarray,
    registered: np.ndarray,
) -> np.ndarray:
    """Calculate absolute intensity differences."""

    validate_pair(fixed, registered)

    return np.abs(fixed.astype(np.float32) - registered.astype(np.float32))


def segmentation_overlay(
    image: np.ndarray,
    mask: np.ndarray,
    color: tuple[float, float, float],
    alpha: float = 0.3,
) -> np.ndarray:
    """Overlay a binary segmentation on a grayscale image."""

    validate_pair(image, mask)

    if not 0 <= alpha <= 1:
        raise ValueError("Invalid overlay alpha.")

    rgb_color = np.asarray(color, dtype=np.float32)

    if (
        rgb_color.shape != (3,)
        or not np.isfinite(rgb_color).all()
        or np.any(rgb_color < 0)
        or np.any(rgb_color > 1)
    ):
        raise ValueError("Expected an RGB color in [0, 1].")

    rgb = np.repeat(
        image[..., np.newaxis],
        3,
        axis=-1,
    ).astype(np.float32)

    selected = mask.astype(bool)

    rgb[selected] = (1 - alpha) * rgb[selected] + alpha * rgb_color

    return np.clip(rgb, 0, 1)
