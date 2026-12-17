import numpy as np
import pytest

pytest.importorskip("pyvista")

from medregeval.visualization.three_d.camera import (  # noqa: E402
    VIEW_DIRECTIONS,
    create_camera_plan,
)

BOUNDS = (0, 20, 0, 30, 0, 40)


def test_all_camera_views():
    plan = create_camera_plan(
        BOUNDS,
        list(VIEW_DIRECTIONS),
    )

    assert len(plan["views"]) == 7

    assert plan["projection"] == "orthographic"


def test_shared_focal_point():
    plan = create_camera_plan(
        BOUNDS,
        list(VIEW_DIRECTIONS),
    )

    for camera in plan["views"].values():
        np.testing.assert_allclose(
            camera["focal_point"],
            [10, 15, 20],
        )


def test_shared_parallel_scale():
    plan = create_camera_plan(
        BOUNDS,
        list(VIEW_DIRECTIONS),
    )

    scales = [camera["parallel_scale"] for camera in plan["views"].values()]

    assert len(set(scales)) == 1


def test_camera_orientation():
    plan = create_camera_plan(
        BOUNDS,
        ["anterior"],
    )

    camera = plan["views"]["anterior"]

    assert camera["position"][1] < 15


def test_view_up_orthogonality():
    plan = create_camera_plan(
        BOUNDS,
        list(VIEW_DIRECTIONS),
    )

    for camera in plan["views"].values():
        direction = np.asarray(camera["position"]) - np.asarray(camera["focal_point"])

        dot = np.dot(
            direction,
            camera["view_up"],
        )

        assert abs(dot) < 1e-8


def test_camera_reproducibility():
    first = create_camera_plan(
        BOUNDS,
        ["isometric"],
    )

    second = create_camera_plan(
        BOUNDS,
        ["isometric"],
    )

    assert first == second


def test_custom_view():
    plan = create_camera_plan(
        BOUNDS,
        ["custom"],
        custom_views={
            "custom": [1, -2, 0.5],
        },
    )

    assert "custom" in plan["views"]


def test_invalid_view():
    with pytest.raises(ValueError):
        create_camera_plan(
            BOUNDS,
            ["invalid"],
        )
