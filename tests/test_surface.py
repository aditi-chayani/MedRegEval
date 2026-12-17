"""Tests for physical surface-distance metrics."""

import numpy as np
import pytest

from medregeval.metrics import surface_metrics


def test_identical_surfaces():
    mask = np.zeros((10, 10, 10), dtype=bool)
    mask[2:7, 2:7, 2:7] = True

    result = surface_metrics(
        mask,
        mask,
        spacing_zyx=(1.0, 1.0, 1.0),
    )

    assert result["hd95_mm"] == 0.0
    assert result["assd_mm"] == 0.0


@pytest.mark.parametrize(
    ("index", "expected"),
    [
        ((3, 2, 2), 2.0),
        ((2, 3, 2), 1.0),
        ((2, 2, 3), 0.5),
    ],
)
def test_anisotropic_spacing(index, expected):
    first = np.zeros((8, 8, 8), dtype=bool)
    second = np.zeros_like(first)

    first[2, 2, 2] = True
    second[index] = True

    result = surface_metrics(
        first,
        second,
        spacing_zyx=(2.0, 1.0, 0.5),
    )

    assert result["hd95_mm"] == pytest.approx(expected)
    assert result["assd_mm"] == pytest.approx(expected)


def test_diagonal_distance():
    first = np.zeros((8, 8, 8), dtype=bool)
    second = np.zeros_like(first)

    first[2, 2, 2] = True
    second[3, 3, 3] = True

    result = surface_metrics(
        first,
        second,
        spacing_zyx=(2.0, 1.0, 0.5),
    )

    expected = np.sqrt(2.0**2 + 1.0**2 + 0.5**2)

    assert result["hd95_mm"] == pytest.approx(expected)
    assert result["assd_mm"] == pytest.approx(expected)


def test_empty_surface():
    first = np.zeros((8, 8, 8), dtype=bool)
    second = np.ones_like(first)

    result = surface_metrics(
        first,
        second,
        spacing_zyx=(1.0, 1.0, 1.0),
    )

    assert np.isnan(result["hd95_mm"])
    assert np.isnan(result["assd_mm"])


def test_surface_symmetry():
    first = np.zeros((10, 10, 10), dtype=bool)
    second = np.zeros_like(first)

    first[1:4, 1:4, 1:4] = True
    second[2:8, 2:8, 2:8] = True

    forward = surface_metrics(first, second, (1.0, 1.0, 1.0))

    backward = surface_metrics(second, first, (1.0, 1.0, 1.0))

    assert forward == pytest.approx(backward)


def test_invalid_spacing():
    mask = np.ones((5, 5, 5), dtype=bool)

    with pytest.raises(ValueError):
        surface_metrics(mask, mask, (0.0, 1.0, 1.0))
