import numpy as np

from .orientation import get_plane_axis


def uniform_indices(
    start: int,
    end: int,
    count: int,
) -> list[int]:
    """Select unique, evenly spaced slice indices."""

    if start < 0 or end < start:
        raise ValueError("Invalid slice range.")

    if count < 1:
        raise ValueError("Slice count must be positive.")

    available = end - start + 1

    if count > available:
        raise ValueError(
            f"Requested {count} slices, but only "
            f"{available} unique slices are available."
        )

    if count == 1:
        return [int(np.rint((start + end) / 2))]

    return np.rint(np.linspace(start, end, count)).astype(int).tolist()


def get_roi_bounds(
    mask: np.ndarray,
    plane: str,
    margin: int = 0,
) -> tuple[int, int]:
    """Find the occupied slice range of a reference ROI."""

    if mask.ndim != 3:
        raise ValueError("Expected a 3D mask.")

    if margin < 0:
        raise ValueError("Margin cannot be negative.")

    axis = get_plane_axis(plane)

    reduce_axes = tuple(i for i in range(3) if i != axis)

    occupied = np.any(mask != 0, axis=reduce_axes)
    indices = np.flatnonzero(occupied)

    if indices.size == 0:
        raise ValueError("Reference ROI is empty.")

    start = max(0, int(indices[0]) - margin)

    end = min(
        mask.shape[axis] - 1,
        int(indices[-1]) + margin,
    )

    return start, end


def sample_slices(
    shape: tuple[int, int, int],
    plane: str,
    count: int = 10,
    strategy: str = "uniform",
    reference_mask: np.ndarray | None = None,
    explicit_indices: list[int] | None = None,
    margin: int = 0,
) -> list[int]:
    """Select slices using a reference-based strategy."""

    if len(shape) != 3 or any(s <= 0 for s in shape):
        raise ValueError("Invalid 3D image shape.")

    axis = get_plane_axis(plane)
    size = shape[axis]

    if strategy == "uniform":
        return uniform_indices(0, size - 1, count)

    if strategy == "center":
        return uniform_indices(0, size - 1, 1)

    if strategy == "roi_uniform":
        if reference_mask is None:
            raise ValueError("ROI sampling requires a mask.")

        if reference_mask.shape != shape:
            raise ValueError("ROI shape does not match image.")

        start, end = get_roi_bounds(
            reference_mask,
            plane,
            margin,
        )

        return uniform_indices(start, end, count)

    if strategy == "explicit":
        if not explicit_indices:
            raise ValueError("Provide explicit slice indices.")

        indices = list(explicit_indices)

        if any(
            not isinstance(i, int) or isinstance(i, bool) or not 0 <= i < size
            for i in indices
        ):
            raise ValueError("Explicit index out of range.")

        if len(indices) != len(set(indices)):
            raise ValueError("Duplicate slice indices.")

        return indices

    raise ValueError(f"Unknown sampling strategy: {strategy}")
