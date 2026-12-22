"""Independent reference tests for registration evaluation metrics."""

from itertools import product

import numpy as np
import pytest

from medregeval.metrics.overlap import overlap_metrics
from medregeval.metrics.surface import surface_metrics


def reference_overlap(fixed, registered):
    """Calculate overlap using sets of foreground coordinates."""
    a = set(map(tuple, np.argwhere(fixed)))
    b = set(map(tuple, np.argwhere(registered)))

    intersection = len(a & b)
    union = len(a | b)
    denominator = len(a) + len(b)

    return {
        "dice": (2 * intersection / denominator if denominator else np.nan),
        "iou": intersection / union if union else np.nan,
    }


def reference_boundary(mask):
    """Find six-connected boundary voxels without binary erosion."""
    shape = mask.shape
    boundary = []

    neighbors = (
        (-1, 0, 0),
        (1, 0, 0),
        (0, -1, 0),
        (0, 1, 0),
        (0, 0, -1),
        (0, 0, 1),
    )

    for z, y, x in np.argwhere(mask):
        for dz, dy, dx in neighbors:
            q = (z + dz, y + dy, x + dx)

            outside = any(q[axis] < 0 or q[axis] >= shape[axis] for axis in range(3))

            if outside or not mask[q]:
                boundary.append((z, y, x))
                break

    return np.asarray(boundary, dtype=float).reshape(-1, 3)


def reference_surface(fixed, registered, spacing):
    """Compute distances using explicit pairwise coordinates."""
    a = reference_boundary(fixed)
    b = reference_boundary(registered)

    if len(a) == 0 or len(b) == 0:
        return {
            "hd95_mm": np.nan,
            "assd_mm": np.nan,
        }

    spacing = np.asarray(spacing, dtype=float)

    a = a * spacing
    b = b * spacing

    differences = a[:, None, :] - b[None, :, :]

    distances = np.sqrt(np.sum(differences**2, axis=2))

    forward = distances.min(axis=1)
    backward = distances.min(axis=0)

    return {
        "hd95_mm": max(
            np.percentile(forward, 95),
            np.percentile(backward, 95),
        ),
        "assd_mm": np.concatenate([forward, backward]).mean(),
    }


def assert_metrics_match(actual, expected):
    """Compare metric dictionaries including undefined values."""
    assert actual.keys() == expected.keys()

    for name in actual:
        np.testing.assert_allclose(
            actual[name],
            expected[name],
            rtol=1e-10,
            atol=1e-10,
            equal_nan=True,
            err_msg=f"Metric mismatch: {name}",
        )


def test_identical_masks():
    mask = np.zeros((8, 8, 8), dtype=bool)
    mask[2:6, 2:6, 2:6] = True

    assert_metrics_match(
        overlap_metrics(mask, mask),
        {"dice": 1.0, "iou": 1.0},
    )

    assert_metrics_match(
        surface_metrics(mask, mask, (1, 1, 1)),
        {"hd95_mm": 0.0, "assd_mm": 0.0},
    )


@pytest.mark.parametrize(
    ("spacing", "offset"),
    [
        ((1.0, 1.0, 1.0), (3, 4, 0)),
        ((3.0, 0.8, 0.8), (4, 3, 2)),
        ((0.5, 1.5, 2.0), (1, 2, 3)),
    ],
)
def test_analytical_single_voxel_distance(spacing, offset):
    fixed = np.zeros((12, 12, 12), dtype=bool)
    registered = np.zeros_like(fixed)

    fixed[1, 1, 1] = True

    destination = tuple(1 + value for value in offset)

    registered[destination] = True

    expected = np.linalg.norm(np.asarray(offset) * np.asarray(spacing))

    assert_metrics_match(
        overlap_metrics(fixed, registered),
        {"dice": 0.0, "iou": 0.0},
    )

    assert_metrics_match(
        surface_metrics(fixed, registered, spacing),
        {
            "hd95_mm": expected,
            "assd_mm": expected,
        },
    )


def test_known_partial_overlap():
    fixed = np.zeros((8, 8, 8), dtype=bool)
    registered = np.zeros_like(fixed)

    fixed[1:5, 1:5, 1:5] = True
    registered[3:7, 1:5, 1:5] = True

    assert_metrics_match(
        overlap_metrics(fixed, registered),
        {"dice": 0.5, "iou": 1 / 3},
    )


@pytest.mark.parametrize(
    ("fixed_empty", "registered_empty"),
    list(product([True, False], repeat=2)),
)
def test_empty_mask_conventions(
    fixed_empty,
    registered_empty,
):
    fixed = np.zeros((5, 5, 5), dtype=bool)
    registered = np.zeros_like(fixed)

    if not fixed_empty:
        fixed[2, 2, 2] = True

    if not registered_empty:
        registered[2, 2, 2] = True

    assert_metrics_match(
        overlap_metrics(fixed, registered),
        reference_overlap(fixed, registered),
    )

    assert_metrics_match(
        surface_metrics(fixed, registered, (1, 1, 1)),
        reference_surface(fixed, registered, (1, 1, 1)),
    )


@pytest.mark.parametrize("seed", range(10))
@pytest.mark.parametrize(
    "spacing",
    [(1.0, 1.0, 1.0), (2.5, 0.8, 0.6)],
)
def test_random_masks_against_reference(seed, spacing):
    rng = np.random.default_rng(seed)

    fixed = rng.random((7, 7, 7)) > 0.7
    registered = rng.random((7, 7, 7)) > 0.65

    assert_metrics_match(
        overlap_metrics(fixed, registered),
        reference_overlap(fixed, registered),
    )

    assert_metrics_match(
        surface_metrics(fixed, registered, spacing),
        reference_surface(fixed, registered, spacing),
    )


def test_asymmetric_surface_sizes():
    fixed = np.zeros((9, 9, 9), dtype=bool)
    registered = np.zeros_like(fixed)

    fixed[1:4, 1:4, 1:4] = True
    registered[2:8, 2:8, 2:8] = True

    spacing = (2.0, 0.7, 0.7)

    assert_metrics_match(
        surface_metrics(fixed, registered, spacing),
        reference_surface(fixed, registered, spacing),
    )


def test_boundary_touching_image_edges():
    fixed = np.zeros((7, 7, 7), dtype=bool)
    registered = np.zeros_like(fixed)

    fixed[:4, :4, :4] = True
    registered[1:5, 1:5, 1:5] = True

    assert_metrics_match(
        surface_metrics(fixed, registered, (1, 1, 1)),
        reference_surface(fixed, registered, (1, 1, 1)),
    )


def test_metric_symmetry():
    fixed = np.zeros((7, 7, 7), dtype=bool)
    registered = np.zeros_like(fixed)

    fixed[1:4, 1:4, 1:4] = True
    registered[2:6, 2:6, 2:6] = True

    spacing = (2.0, 1.0, 0.5)

    assert_metrics_match(
        overlap_metrics(fixed, registered),
        overlap_metrics(registered, fixed),
    )

    assert_metrics_match(
        surface_metrics(fixed, registered, spacing),
        surface_metrics(registered, fixed, spacing),
    )


@pytest.mark.parametrize(
    "spacing",
    [
        (0, 1, 1),
        (-1, 1, 1),
        (np.nan, 1, 1),
        (np.inf, 1, 1),
        (1, 1),
    ],
)
def test_invalid_spacing_rejected(spacing):
    mask = np.ones((4, 4, 4), dtype=bool)

    with pytest.raises(ValueError, match="Spacing"):
        surface_metrics(mask, mask, spacing)


def test_nonbinary_input_rejected():
    fixed = np.zeros((4, 4, 4), dtype=float)
    registered = np.zeros_like(fixed)

    fixed[1, 1, 1] = 0.5

    with pytest.raises(ValueError, match="binary"):
        overlap_metrics(fixed, registered)


def test_mismatched_shapes_rejected():
    fixed = np.zeros((4, 4, 4), dtype=bool)
    registered = np.zeros((5, 4, 4), dtype=bool)

    with pytest.raises(ValueError, match="shapes"):
        overlap_metrics(fixed, registered)
