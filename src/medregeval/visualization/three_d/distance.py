import numpy as np
import pyvista as pv


def compute_surface_distance_map(
    source: pv.PolyData,
    target: pv.PolyData,
) -> pv.PolyData:
    """Compute unsigned point-to-surface distances in mm."""

    if source.n_points == 0:
        raise ValueError("Source mesh is empty.")

    if target.n_cells == 0:
        raise ValueError("Target mesh is empty.")

    result = source.copy(deep=True)

    _, closest_points = target.find_closest_cell(
        result.points,
        return_closest_point=True,
    )

    distances = np.linalg.norm(
        result.points - closest_points,
        axis=1,
    )

    result.point_data["distance_mm"] = distances

    return result


def summarize_surface_distance_map(
    mesh: pv.PolyData,
) -> dict:
    """Summarize the vertex-sampled distance map."""

    if "distance_mm" not in mesh.point_data:
        raise ValueError("No surface distance data.")

    values = np.asarray(mesh.point_data["distance_mm"])

    if values.size == 0:
        raise ValueError("Empty distance array.")

    return {
        "n_vertices": int(values.size),
        "mean_mm": float(np.mean(values)),
        "median_mm": float(np.median(values)),
        "p95_mm": float(np.percentile(values, 95)),
        "max_mm": float(np.max(values)),
    }
