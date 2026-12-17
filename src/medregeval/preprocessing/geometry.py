"""Physical image geometry validation and resampling."""

import numpy as np
import SimpleITK as sitk


def geometry_differences(
    fixed: sitk.Image,
    moving: sitk.Image,
    tolerance: float = 1e-5,
) -> list[str]:
    """Identify differences between two image grids."""
    differences = []

    if fixed.GetDimension() != moving.GetDimension():
        return ["dimension"]

    if fixed.GetSize() != moving.GetSize():
        differences.append("size")

    for name, first, second in [
        ("spacing", fixed.GetSpacing(), moving.GetSpacing()),
        ("origin", fixed.GetOrigin(), moving.GetOrigin()),
        ("direction", fixed.GetDirection(), moving.GetDirection()),
    ]:
        if not np.allclose(
            first,
            second,
            atol=tolerance,
            rtol=0,
        ):
            differences.append(name)

    return differences


def validate_geometry(
    fixed: sitk.Image,
    moving: sitk.Image,
    tolerance: float = 1e-5,
) -> None:
    """Raise an error when physical image grids differ."""
    differences = geometry_differences(
        fixed,
        moving,
        tolerance,
    )

    if differences:
        fields = ", ".join(differences)
        raise ValueError(
            f"Image geometry mismatch: {fields}. "
            "Images must occupy the same reference grid."
        )


def validate_direction(image: sitk.Image) -> None:
    """Require an orthonormal physical direction matrix."""
    dimension = image.GetDimension()

    direction = np.asarray(image.GetDirection()).reshape(dimension, dimension)

    if not np.allclose(
        direction.T @ direction,
        np.eye(dimension),
        atol=1e-5,
        rtol=0,
    ):
        raise ValueError("Non-orthonormal image directions are unsupported.")


def resample_to_reference(
    image: sitk.Image,
    reference: sitk.Image,
    is_mask: bool = False,
) -> sitk.Image:
    """Resample an already aligned image onto a reference grid."""
    interpolator = sitk.sitkNearestNeighbor if is_mask else sitk.sitkLinear

    output_type = image.GetPixelID() if is_mask else sitk.sitkFloat32

    transform = sitk.Transform(
        reference.GetDimension(),
        sitk.sitkIdentity,
    )

    return sitk.Resample(
        image,
        reference,
        transform,
        interpolator,
        0.0,
        output_type,
    )
