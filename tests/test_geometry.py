"""Tests for physical image geometry."""

import pytest
import SimpleITK as sitk

from medregeval.preprocessing.geometry import (
    geometry_differences,
    resample_to_reference,
    validate_geometry,
)


def test_matching_geometry():
    first = sitk.Image([10, 10, 10], sitk.sitkUInt8)
    second = sitk.Image(first)

    assert geometry_differences(first, second) == []
    validate_geometry(first, second)


def test_spacing_mismatch():
    first = sitk.Image([10, 10, 10], sitk.sitkUInt8)
    second = sitk.Image(first)

    second.SetSpacing((1.0, 1.0, 2.0))

    with pytest.raises(ValueError, match="spacing"):
        validate_geometry(first, second)


def test_origin_mismatch():
    first = sitk.Image([10, 10, 10], sitk.sitkUInt8)
    second = sitk.Image(first)

    second.SetOrigin((10.0, 0.0, 0.0))

    with pytest.raises(ValueError, match="origin"):
        validate_geometry(first, second)


def test_direction_mismatch():
    first = sitk.Image([10, 10, 10], sitk.sitkUInt8)
    second = sitk.Image(first)

    second.SetDirection(
        (
            -1.0,
            0.0,
            0.0,
            0.0,
            -1.0,
            0.0,
            0.0,
            0.0,
            1.0,
        )
    )

    with pytest.raises(ValueError, match="direction"):
        validate_geometry(first, second)


def test_resample_geometry():
    fixed = sitk.Image([10, 10, 10], sitk.sitkUInt8)
    moving = sitk.Image([20, 20, 20], sitk.sitkUInt8)

    moving.SetSpacing((0.5, 0.5, 0.5))

    result = resample_to_reference(
        moving,
        fixed,
        is_mask=True,
    )

    validate_geometry(fixed, result)
