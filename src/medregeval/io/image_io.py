"""Medical image input/output and metadata extraction."""

from pathlib import Path

import numpy as np
import SimpleITK as sitk


def read_image(path: str | Path) -> sitk.Image:
    """Read a scalar three-dimensional medical image."""
    path = Path(path)

    if not path.is_file():
        raise FileNotFoundError(f"Image not found: {path}")

    try:
        image = sitk.ReadImage(str(path))
    except RuntimeError as exc:
        raise ValueError(f"Unable to read medical image: {path}") from exc

    if image.GetDimension() != 3:
        raise ValueError("Only 3D images are supported.")

    if image.GetNumberOfComponentsPerPixel() != 1:
        raise ValueError("Only scalar images are supported.")

    return image


def write_image(
    image: sitk.Image,
    path: str | Path,
) -> Path:
    """Write a medical image to disk."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)

    sitk.WriteImage(image, str(path), useCompression=True)

    return path


def image_to_array(image: sitk.Image) -> np.ndarray:
    """Convert an image to a NumPy array in ZYX order."""
    return sitk.GetArrayFromImage(image)


def get_metadata(image: sitk.Image) -> dict:
    """Return spatial image metadata."""
    return {
        "dimension": image.GetDimension(),
        "size_xyz": list(image.GetSize()),
        "spacing_xyz_mm": list(image.GetSpacing()),
        "origin_xyz_mm": list(image.GetOrigin()),
        "direction": list(image.GetDirection()),
        "pixel_type": image.GetPixelIDTypeAsString(),
        "components": image.GetNumberOfComponentsPerPixel(),
    }
