import numpy as np
import pytest

pv = pytest.importorskip("pyvista")

from medregeval.visualization.three_d.distance import (  # noqa: E402
    compute_surface_distance_map,
    summarize_surface_distance_map,
)


def test_identical_surfaces():
    mesh = pv.Sphere()

    result = compute_surface_distance_map(
        mesh,
        mesh,
    )

    np.testing.assert_allclose(
        result.point_data["distance_mm"],
        0,
        atol=1e-6,
    )


def test_parallel_surfaces():
    fixed = pv.Plane(
        center=(0, 0, 0),
        direction=(0, 0, 1),
    ).triangulate()

    registered = fixed.copy()

    registered.translate(
        (0, 0, 3),
        inplace=True,
    )

    result = compute_surface_distance_map(
        registered,
        fixed,
    )

    np.testing.assert_allclose(
        result.point_data["distance_mm"],
        3.0,
        atol=1e-6,
    )


def test_distance_summary():
    mesh = pv.Sphere()

    result = compute_surface_distance_map(
        mesh,
        mesh,
    )

    summary = summarize_surface_distance_map(result)

    assert summary["n_vertices"] == mesh.n_points

    assert summary["mean_mm"] < 1e-6

    assert summary["p95_mm"] < 1e-6


def test_original_mesh_unchanged():
    mesh = pv.Sphere()

    compute_surface_distance_map(
        mesh,
        mesh,
    )

    assert "distance_mm" not in mesh.point_data
