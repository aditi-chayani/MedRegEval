from pathlib import Path

import numpy as np
import pyvista as pv
import SimpleITK as sitk
from skimage.measure import marching_cubes

from medregeval.preprocessing.labels import (
    extract_label,
    validate_label_array,
)


def mask_to_mesh(
    image: sitk.Image,
    label_values: int | list[int],
) -> pv.PolyData | None:
    """Extract a label surface in physical LPS coordinates."""

    if image.GetDimension() != 3:
        raise ValueError("Expected a 3D image.")

    if image.GetNumberOfComponentsPerPixel() != 1:
        raise ValueError("Expected a scalar image.")

    array = sitk.GetArrayFromImage(image)

    validate_label_array(array)

    binary = extract_label(array, label_values)

    if not binary.any():
        return None

    # Padding closes surfaces touching image boundaries.
    padded = np.pad(
        binary.astype(np.float32),
        1,
        constant_values=0,
    )

    vertices, faces, _, _ = marching_cubes(
        padded,
        level=0.5,
        allow_degenerate=False,
    )

    # Remove padding and convert ZYX to XYZ.
    vertices_xyz = (vertices - 1.0)[:, ::-1]

    spacing = np.asarray(image.GetSpacing())
    origin = np.asarray(image.GetOrigin())

    direction = np.asarray(image.GetDirection()).reshape(3, 3)

    physical_vertices = (vertices_xyz * spacing) @ direction.T + origin

    vtk_faces = np.column_stack(
        [
            np.full(len(faces), 3, dtype=np.int64),
            faces,
        ]
    ).ravel()

    mesh = pv.PolyData(
        physical_vertices,
        vtk_faces,
    )

    mesh = mesh.clean().triangulate()

    mesh = mesh.compute_normals(
        cell_normals=True,
        point_normals=True,
        consistent_normals=True,
        auto_orient_normals=True,
    )

    return mesh


def prepare_mesh(
    mesh: pv.PolyData,
    smoothing_iterations: int = 0,
    reduction: float = 0.0,
) -> pv.PolyData:
    """Prepare a display copy without altering the raw mesh."""

    if smoothing_iterations < 0:
        raise ValueError("Invalid smoothing iterations.")

    if not 0 <= reduction < 1:
        raise ValueError("Reduction must be in [0, 1).")

    result = mesh.copy(deep=True)

    if smoothing_iterations > 0:
        result = result.smooth(
            n_iter=smoothing_iterations,
            relaxation_factor=0.01,
            boundary_smoothing=False,
            feature_smoothing=False,
        )

    if reduction > 0:
        result = result.decimate_pro(reduction)

    return result


def build_label_meshes(
    image: sitk.Image,
    labels: dict[str, int | list[int]],
) -> dict[str, pv.PolyData | None]:
    """Build one mesh for each configured anatomical label."""

    if not labels:
        raise ValueError("No anatomical labels configured.")

    return {name: mask_to_mesh(image, values) for name, values in labels.items()}


def export_mesh(
    mesh: pv.PolyData,
    path: str | Path,
) -> Path:
    """Export a physical-coordinate surface mesh."""

    path = Path(path)

    if path.suffix.lower() not in {".vtp", ".stl"}:
        raise ValueError("Supported formats: VTP and STL.")

    path.parent.mkdir(parents=True, exist_ok=True)

    mesh.save(str(path))

    return path
