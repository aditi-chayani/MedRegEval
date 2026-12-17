"""Tests for medical image input and output."""

import numpy as np
import pytest
import SimpleITK as sitk

from medregeval.io import (
    get_metadata,
    image_to_array,
    read_image,
    write_image,
)


def test_image_roundtrip(tmp_path):
    array = np.zeros((8, 10, 12), dtype=np.uint8)
    array[2:5, 2:5, 2:5] = 1

    image = sitk.GetImageFromArray(array)
    image.SetSpacing((0.8, 0.8, 1.5))

    path = tmp_path / "test.nii.gz"

    write_image(image, path)
    loaded = read_image(path)

    np.testing.assert_array_equal(
        image_to_array(loaded),
        array,
    )

    metadata = get_metadata(loaded)

    assert metadata["size_xyz"] == [12, 10, 8]
    assert metadata["spacing_xyz_mm"] == pytest.approx([0.8, 0.8, 1.5])


def test_missing_image(tmp_path):
    with pytest.raises(FileNotFoundError):
        read_image(tmp_path / "missing.nii.gz")


def test_reject_2d_image(tmp_path):
    image = sitk.Image([10, 10], sitk.sitkUInt8)
    path = tmp_path / "image.mha"

    write_image(image, path)

    with pytest.raises(ValueError, match="3D"):
        read_image(path)
