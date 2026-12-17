import numpy as np
import SimpleITK as sitk

PLANES = {
    "axial": 0,
    "coronal": 1,
    "sagittal": 2,
}

ORIENTATION_MARKERS = {
    "axial": ("R", "L", "A", "P"),
    "coronal": ("R", "L", "S", "I"),
    "sagittal": ("A", "P", "S", "I"),
}


def canonicalize(image: sitk.Image) -> sitk.Image:
    """Reorient a scalar 3D image to canonical LPS."""

    if image.GetDimension() != 3:
        raise ValueError("Only 3D images are supported.")

    if image.GetNumberOfComponentsPerPixel() != 1:
        raise ValueError("Only scalar images are supported.")

    oriented = sitk.DICOMOrient(image, "LPS")

    direction = np.asarray(oriented.GetDirection()).reshape(3, 3)

    if not np.allclose(
        direction,
        np.eye(3),
        atol=1e-5,
        rtol=0,
    ):
        raise ValueError(
            "Oblique image grids require explicit "
            "resampling before anatomical visualization."
        )

    return oriented


def get_plane_axis(plane: str) -> int:
    plane = plane.lower()

    if plane not in PLANES:
        raise ValueError(f"Unsupported plane: {plane}")

    return PLANES[plane]


def extract_slice(
    array: np.ndarray,
    plane: str,
    index: int,
) -> np.ndarray:
    """Extract an anatomically oriented 2D slice."""

    if array.ndim != 3:
        raise ValueError("Expected a 3D array.")

    axis = get_plane_axis(plane)

    if not 0 <= index < array.shape[axis]:
        raise IndexError(f"Invalid slice index: {index}")

    result = np.take(array, index, axis=axis)

    if plane.lower() in {"coronal", "sagittal"}:
        result = np.flipud(result)

    return result


def get_slice_aspect(
    spacing_xyz: tuple[float, float, float],
    plane: str,
) -> float:
    """Return physical row spacing / column spacing."""

    sx, sy, sz = spacing_xyz

    ratios = {
        "axial": sy / sx,
        "coronal": sz / sx,
        "sagittal": sz / sy,
    }

    get_plane_axis(plane)

    return ratios[plane.lower()]


def get_physical_position(
    image: sitk.Image,
    plane: str,
    index: int,
) -> float:
    """Return the slice coordinate in canonical LPS mm."""

    xyz_axis = 2 - get_plane_axis(plane)

    voxel = [0, 0, 0]
    voxel[xyz_axis] = index

    point = image.TransformIndexToPhysicalPoint(tuple(voxel))

    return float(point[xyz_axis])
