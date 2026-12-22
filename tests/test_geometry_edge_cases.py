"""Physical image geometry regression tests."""

import numpy as np
import pytest
import SimpleITK as sitk

from medregeval.evaluation.single_case import evaluate_case
from medregeval.preprocessing.geometry import (
    geometry_differences,
    resample_to_reference,
    validate_direction,
    validate_geometry,
)


def make_image():
    """Create a synthetic labelled image with physical geometry."""
    array = np.zeros((8, 10, 12), dtype=np.uint8)
    array[2:6, 2:8, 2:10] = 1
    array[3:5, 4:6, 4:6] = 2

    image = sitk.GetImageFromArray(array)

    image.SetSpacing((0.6, 0.8, 2.5))
    image.SetOrigin((12.0, -8.0, 25.0))

    return image


def test_identical_geometry():
    fixed = make_image()
    moving = sitk.Image(fixed)

    assert geometry_differences(fixed, moving) == []

    validate_geometry(fixed, moving)


@pytest.mark.parametrize(
    "field",
    ["spacing", "origin", "direction"],
)
def test_physical_geometry_mismatch(field):
    fixed = make_image()
    moving = sitk.Image(fixed)

    if field == "spacing":
        moving.SetSpacing((0.7, 0.8, 2.5))

    elif field == "origin":
        moving.SetOrigin((13.0, -8.0, 25.0))

    else:
        moving.SetDirection(
            (
                0.0,
                -1.0,
                0.0,
                1.0,
                0.0,
                0.0,
                0.0,
                0.0,
                1.0,
            )
        )

    assert field in geometry_differences(
        fixed,
        moving,
    )

    with pytest.raises(ValueError, match=field):
        validate_geometry(fixed, moving)


def test_dimension_mismatch():
    fixed = make_image()
    moving = sitk.Image([12, 10], sitk.sitkUInt8)

    assert geometry_differences(
        fixed,
        moving,
    ) == ["dimension"]


def test_size_mismatch():
    fixed = make_image()

    moving = sitk.Image(
        [13, 10, 8],
        sitk.sitkUInt8,
    )

    moving.SetSpacing(fixed.GetSpacing())
    moving.SetOrigin(fixed.GetOrigin())

    assert "size" in geometry_differences(
        fixed,
        moving,
    )


def test_rotated_orthonormal_direction():
    image = make_image()

    angle = np.deg2rad(30)

    direction = (
        np.cos(angle),
        -np.sin(angle),
        0.0,
        np.sin(angle),
        np.cos(angle),
        0.0,
        0.0,
        0.0,
        1.0,
    )

    image.SetDirection(direction)

    validate_direction(image)


def test_nonorthonormal_direction_rejected():
    image = make_image()

    image.SetDirection(
        (
            1.0,
            0.2,
            0.0,
            0.0,
            1.0,
            0.0,
            0.0,
            0.0,
            1.0,
        )
    )

    with pytest.raises(
        ValueError,
        match="Non-orthonormal",
    ):
        validate_direction(image)


def test_identity_mask_resampling_preserves_values():
    image = make_image()

    output = resample_to_reference(
        image,
        image,
        is_mask=True,
    )

    np.testing.assert_array_equal(
        sitk.GetArrayFromImage(image),
        sitk.GetArrayFromImage(output),
    )

    assert output.GetPixelID() == image.GetPixelID()

    validate_geometry(image, output)


def test_resampling_to_different_grid():
    image = make_image()

    reference = sitk.Image(
        [24, 20, 16],
        sitk.sitkUInt8,
    )

    reference.SetSpacing(tuple(value / 2 for value in image.GetSpacing()))

    reference.SetOrigin(image.GetOrigin())
    reference.SetDirection(image.GetDirection())

    output = resample_to_reference(
        image,
        reference,
        is_mask=True,
    )

    validate_geometry(reference, output)

    labels = set(np.unique(sitk.GetArrayFromImage(output)))

    assert labels <= {0, 1, 2}
    assert 1 in labels
    assert 2 in labels


def test_physical_distance_in_rotated_grid():
    image = make_image()

    image.SetDirection(
        (
            0.0,
            -1.0,
            0.0,
            1.0,
            0.0,
            0.0,
            0.0,
            0.0,
            1.0,
        )
    )

    first = np.asarray(image.TransformIndexToPhysicalPoint((1, 1, 1)))

    second = np.asarray(image.TransformIndexToPhysicalPoint((4, 3, 2)))

    expected = np.linalg.norm(np.asarray((3, 2, 1)) * np.asarray(image.GetSpacing()))

    assert np.linalg.norm(second - first) == pytest.approx(expected)


def test_evaluation_uses_correct_spacing_order(tmp_path):
    """Verify physical distances through the complete evaluation API."""
    fixed_array = np.zeros((10, 10, 10), dtype=np.uint8)
    registered_array = np.zeros_like(fixed_array)

    fixed_array[2, 2, 2] = 1
    registered_array[4, 2, 2] = 1

    fixed = sitk.GetImageFromArray(fixed_array)
    registered = sitk.GetImageFromArray(registered_array)

    spacing_xyz = (0.5, 1.0, 3.0)

    fixed.SetSpacing(spacing_xyz)
    registered.SetSpacing(spacing_xyz)

    fixed_path = tmp_path / "fixed.nii.gz"
    registered_path = tmp_path / "registered.nii.gz"

    sitk.WriteImage(fixed, str(fixed_path))
    sitk.WriteImage(registered, str(registered_path))

    results = evaluate_case(
        fixed_mask_path=fixed_path,
        registered_mask_path=registered_path,
        labels={"organ": 1},
        case_id="synthetic_spacing",
        method="translation",
    )

    assert len(results) == 1

    row = results[0]

    assert row["dice"] == pytest.approx(0.0)
    assert row["iou"] == pytest.approx(0.0)

    assert row["hd95_mm"] == pytest.approx(6.0)
    assert row["assd_mm"] == pytest.approx(6.0)

    assert row["spacing_z_mm"] == pytest.approx(3.0)

    assert row["fixed_volume_ml"] == pytest.approx(0.0015)

    assert row["was_resampled"] is False
    assert row["status"] == "ok"
