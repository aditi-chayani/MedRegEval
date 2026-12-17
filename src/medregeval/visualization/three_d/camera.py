import numpy as np
import pyvista as pv

VIEW_DIRECTIONS = {
    "anterior": (0, -1, 0),
    "posterior": (0, 1, 0),
    "left": (1, 0, 0),
    "right": (-1, 0, 0),
    "superior": (0, 0, 1),
    "inferior": (0, 0, -1),
    "isometric": (1, -1, 1),
}


def combined_bounds(
    meshes: dict[str, pv.PolyData | None],
) -> tuple[float, ...]:
    """Calculate bounds from all nonempty reference meshes."""

    bounds = [
        mesh.bounds
        for mesh in meshes.values()
        if mesh is not None and mesh.n_points > 0
    ]

    if not bounds:
        raise ValueError("All reference meshes are empty.")

    array = np.asarray(bounds, dtype=float)

    return (
        float(array[:, 0].min()),
        float(array[:, 1].max()),
        float(array[:, 2].min()),
        float(array[:, 3].max()),
        float(array[:, 4].min()),
        float(array[:, 5].max()),
    )


def normalize_vector(vector) -> np.ndarray:
    vector = np.asarray(vector, dtype=float)

    if vector.shape != (3,):
        raise ValueError("Expected a 3D vector.")

    if not np.isfinite(vector).all():
        raise ValueError("Vector must be finite.")

    norm = np.linalg.norm(vector)

    if norm == 0:
        raise ValueError("Zero-length direction vector.")

    return vector / norm


def create_camera_plan(
    bounds: tuple[float, ...],
    views: list[str],
    window_size: tuple[int, int] = (1920, 1080),
    margin: float = 1.25,
    custom_views: dict | None = None,
) -> dict:
    """Create reproducible orthographic camera settings."""

    bounds = np.asarray(bounds, dtype=float)

    if bounds.shape != (6,):
        raise ValueError("Expected six physical bounds.")

    if not np.isfinite(bounds).all():
        raise ValueError("Bounds must be finite.")

    minimum = bounds[::2]
    maximum = bounds[1::2]

    if np.any(maximum < minimum):
        raise ValueError("Invalid bounds.")

    if margin < 1:
        raise ValueError("Camera margin must be >= 1.")

    if not views or len(views) != len(set(views)):
        raise ValueError("Invalid or duplicate camera views.")

    width, height = window_size

    if width <= 0 or height <= 0:
        raise ValueError("Invalid window size.")

    center = (minimum + maximum) / 2

    diagonal = float(np.linalg.norm(maximum - minimum))

    radius = max(diagonal / 2, 0.5)

    aspect = width / height

    parallel_scale = radius * margin * max(1.0, 1.0 / aspect)

    distance = radius * 5.0

    directions = dict(VIEW_DIRECTIONS)

    if custom_views:
        directions.update(custom_views)

    cameras = {}

    for name in views:
        if name not in directions:
            raise ValueError(f"Unknown camera view: {name}")

        direction = normalize_vector(directions[name])

        position = center + distance * direction

        view_up = np.array([0.0, 0.0, 1.0])

        # Superior/inferior views require another up vector.
        if abs(np.dot(direction, view_up)) > 0.95:
            view_up = np.array([0.0, -1.0, 0.0])

        view_up -= np.dot(view_up, direction) * direction

        view_up = normalize_vector(view_up)

        cameras[name] = {
            "position": position.tolist(),
            "focal_point": center.tolist(),
            "view_up": view_up.tolist(),
            "parallel_scale": float(parallel_scale),
            "clipping_range": [
                max(radius * 0.01, 0.001),
                distance + radius * 5,
            ],
        }

    return {
        "schema_version": "1.0",
        "coordinate_system": "LPS",
        "projection": "orthographic",
        "reference_bounds_mm": bounds.tolist(),
        "window_size": [width, height],
        "margin": margin,
        "views": cameras,
    }


def apply_camera(
    plotter: pv.Plotter,
    camera: dict,
) -> None:
    """Apply a saved camera without automatic refitting."""

    plotter.camera_position = [
        camera["position"],
        camera["focal_point"],
        camera["view_up"],
    ]

    plotter.enable_parallel_projection()

    plotter.camera.parallel_scale = camera["parallel_scale"]

    plotter.camera.clipping_range = tuple(camera["clipping_range"])
