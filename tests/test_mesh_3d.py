import numpy as np
import pytest
import SimpleITK as sitk

pytest.importorskip("pyvista")

from medregeval.visualization.three_d.mesh import (  # noqa: E402
    build_label_meshes,
    mask_to_mesh,
    prepare_mesh,
)


def create_image():
    array = np.zeros((20, 20, 20), dtype=np.uint8)

    array[5:15, 5:15, 5:15] = 1

    image = sitk.GetImageFromArray(array)

    image.SetSpacing((1.0, 2.0, 3.0))

    image.SetOrigin((10.0, 20.0, 30.0))

    return image


def test_mesh_creation():
    mesh = mask_to_mesh(create_image(), 1)

    assert mesh is not None
    assert mesh.n_points > 0
    assert mesh.n_cells > 0


def test_empty_label():
    mesh = mask_to_mesh(create_image(), 99)

    assert mesh is None


def test_physical_bounds():
    mesh = mask_to_mesh(create_image(), 1)

    expected = (
        14.5,
        24.5,
        29.0,
        49.0,
        43.5,
        73.5,
    )

    np.testing.assert_allclose(
        mesh.bounds,
        expected,
        atol=1e-5,
    )


def test_multiple_labels():
    meshes = build_label_meshes(
        create_image(),
        {
            "organ": 1,
            "missing": 99,
        },
    )

    assert meshes["organ"] is not None

    assert meshes["missing"] is None


def test_smoothing_preserves_raw_mesh():
    mesh = mask_to_mesh(create_image(), 1)

    original_points = mesh.points.copy()

    display = prepare_mesh(
        mesh,
        smoothing_iterations=5,
    )

    np.testing.assert_array_equal(
        mesh.points,
        original_points,
    )

    assert display.n_points > 0


def test_surface_at_image_boundary():
    array = np.ones((5, 5, 5), dtype=np.uint8)

    image = sitk.GetImageFromArray(array)

    mesh = mask_to_mesh(image, 1)

    assert mesh is not None

    assert mesh.n_open_edges == 0


def test_direction_matrix():
    image = create_image()

    image.SetDirection((-1, 0, 0, 0, -1, 0, 0, 0, 1))

    mesh = mask_to_mesh(image, 1)

    expected = (
        -4.5,
        5.5,
        -9.0,
        11.0,
        43.5,
        73.5,
    )

    np.testing.assert_allclose(
        mesh.bounds,
        expected,
        atol=1e-5,
    )
