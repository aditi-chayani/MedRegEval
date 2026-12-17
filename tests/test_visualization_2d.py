import json

import numpy as np
import pandas as pd
import pytest
import SimpleITK as sitk

from medregeval.visualization.two_d.intensity import (
    ct_window,
    normalize_for_display,
    percentile_window,
)
from medregeval.visualization.two_d.orientation import (
    canonicalize,
    extract_slice,
    get_physical_position,
    get_slice_aspect,
)
from medregeval.visualization.two_d.overlays import (
    blend_images,
    checkerboard,
    difference_map,
)
from medregeval.visualization.two_d.pipeline import (
    visualize_case,
)


def test_ct_window():
    assert ct_window(40, 400) == (-160, 240)


def test_normalization():
    array = np.array([-100, 0, 50, 100, 200])

    result = normalize_for_display(
        array,
        (0, 100),
    )

    np.testing.assert_allclose(
        result,
        [0, 0, 0.5, 1, 1],
    )


def test_percentile_window():
    array = np.arange(101)

    assert percentile_window(
        array,
        0,
        100,
    ) == (0, 100)


@pytest.mark.parametrize(
    ("plane", "expected_shape"),
    [
        ("axial", (20, 30)),
        ("coronal", (10, 30)),
        ("sagittal", (10, 20)),
    ],
)
def test_slice_shapes(plane, expected_shape):
    array = np.zeros((10, 20, 30))

    result = extract_slice(array, plane, 2)

    assert result.shape == expected_shape


def test_physical_aspect():
    assert (
        get_slice_aspect(
            (1, 1, 2),
            "coronal",
        )
        == 2
    )


def test_physical_position():
    image = sitk.Image(
        [10, 10, 10],
        sitk.sitkFloat32,
    )

    image.SetSpacing((1, 1, 2))
    image.SetOrigin((0, 0, 10))

    assert (
        get_physical_position(
            image,
            "axial",
            5,
        )
        == 20
    )


def test_checkerboard():
    fixed = np.zeros((8, 8))
    registered = np.ones((8, 8))

    result = checkerboard(
        fixed,
        registered,
        tiles=2,
    )

    assert result.shape == (8, 8)
    assert result[0, 0] == 0
    assert result[0, 7] == 1
    assert result[7, 7] == 0


def test_fusion():
    fixed = np.zeros((5, 5))
    registered = np.ones((5, 5))

    result = blend_images(
        fixed,
        registered,
        alpha=0.5,
    )

    np.testing.assert_allclose(result, 0.5)


def test_difference_identity():
    image = np.ones((5, 5))

    result = difference_map(image, image)

    assert np.all(result == 0)


def test_canonical_orientation():
    image = sitk.Image(
        [10, 10, 10],
        sitk.sitkFloat32,
    )

    image.SetDirection((-1, 0, 0, 0, -1, 0, 0, 0, 1))

    result = canonicalize(image)

    np.testing.assert_allclose(
        result.GetDirection(),
        np.eye(3).ravel(),
    )


def test_oblique_rejection():
    image = sitk.Image(
        [10, 10, 10],
        sitk.sitkFloat32,
    )

    angle = np.pi / 6

    image.SetDirection(
        (
            np.cos(angle),
            -np.sin(angle),
            0,
            np.sin(angle),
            np.cos(angle),
            0,
            0,
            0,
            1,
        )
    )

    with pytest.raises(ValueError):
        canonicalize(image)


def test_visualization_pipeline(tmp_path):
    array = np.arange(
        8 * 12 * 12,
        dtype=np.float32,
    ).reshape(8, 12, 12)

    image = sitk.GetImageFromArray(array)

    image.SetSpacing((1, 1, 2))

    path = tmp_path / "fixed.nii.gz"

    sitk.WriteImage(image, str(path))

    config = {
        "planes": ["axial"],
        "sampling": {
            "num_slices": 2,
            "strategy": "uniform",
        },
        "rendering": {
            "dpi": 50,
            "formats": ["png"],
        },
    }

    output = visualize_case(
        fixed_image_path=path,
        registered_image_path=path,
        output_directory=tmp_path / "results",
        config=config,
    )

    assert (output / "visualization_plan.json").exists()

    assert (output / "axial" / "axial_slice_001.png").exists()

    metadata = pd.read_csv(output / "slice_metadata.csv")

    assert len(metadata) == 2

    assert metadata["voxel_index"].tolist() == [0, 7]

    reused = visualize_case(
        fixed_image_path=path,
        output_directory=tmp_path / "reused",
        config=config,
        plan_path=output / "visualization_plan.json",
    )

    original_plan = json.loads((output / "visualization_plan.json").read_text())

    reused_plan = json.loads((reused / "visualization_plan.json").read_text())

    assert original_plan == reused_plan
