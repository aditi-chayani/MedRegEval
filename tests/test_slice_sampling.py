import numpy as np
import pytest

from medregeval.visualization.two_d.sampling import (
    get_roi_bounds,
    sample_slices,
    uniform_indices,
)


def test_uniform_sampling():
    result = uniform_indices(0, 99, 10)

    assert len(result) == 10
    assert result[0] == 0
    assert result[-1] == 99
    assert len(set(result)) == 10


def test_single_slice():
    assert uniform_indices(0, 100, 1) == [50]


def test_all_slices():
    assert uniform_indices(0, 4, 5) == [0, 1, 2, 3, 4]


def test_too_many_slices():
    with pytest.raises(ValueError):
        uniform_indices(0, 4, 10)


def test_invalid_count():
    with pytest.raises(ValueError):
        uniform_indices(0, 99, 0)


@pytest.mark.parametrize(
    ("plane", "expected_last"),
    [
        ("axial", 9),
        ("coronal", 19),
        ("sagittal", 29),
    ],
)
def test_plane_sampling(plane, expected_last):
    result = sample_slices(
        shape=(10, 20, 30),
        plane=plane,
        count=5,
    )

    assert result[-1] == expected_last


def test_roi_bounds():
    mask = np.zeros((20, 30, 40))

    mask[5:10, 8:20, 10:30] = 1

    assert get_roi_bounds(
        mask,
        "axial",
    ) == (5, 9)


def test_roi_margin():
    mask = np.zeros((20, 30, 40))

    mask[5:10, :, :] = 1

    assert get_roi_bounds(
        mask,
        "axial",
        margin=2,
    ) == (3, 11)


def test_empty_roi():
    mask = np.zeros((20, 30, 40))

    with pytest.raises(ValueError):
        get_roi_bounds(mask, "axial")


def test_explicit_sampling():
    result = sample_slices(
        shape=(100, 100, 100),
        plane="axial",
        strategy="explicit",
        explicit_indices=[5, 20, 50],
    )

    assert result == [5, 20, 50]


def test_duplicate_indices():
    with pytest.raises(ValueError):
        sample_slices(
            shape=(100, 100, 100),
            plane="axial",
            strategy="explicit",
            explicit_indices=[5, 5],
        )


def test_invalid_plane():
    with pytest.raises(ValueError):
        sample_slices(
            shape=(10, 10, 10),
            plane="invalid",
        )
