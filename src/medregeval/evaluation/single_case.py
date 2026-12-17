"""Single-case medical image registration evaluation."""

from pathlib import Path

import numpy as np

from medregeval.io import (
    get_metadata,
    image_to_array,
    read_image,
)
from medregeval.metrics import (
    overlap_metrics,
    surface_metrics,
)
from medregeval.preprocessing.geometry import (
    geometry_differences,
    resample_to_reference,
    validate_direction,
    validate_geometry,
)
from medregeval.preprocessing.labels import (
    extract_label,
    normalize_label_values,
    validate_label_array,
)


def evaluate_case(
    fixed_mask_path: str | Path,
    registered_mask_path: str | Path,
    labels: dict[str, int | list[int]],
    case_id: str = "case_001",
    method: str = "unknown",
    mismatch_policy: str = "error",
) -> list[dict]:
    """Evaluate registered segmentation against a fixed mask."""

    if not labels:
        raise ValueError("At least one evaluation label is required.")

    if mismatch_policy not in {"error", "resample"}:
        raise ValueError("Unsupported geometry mismatch policy.")

    fixed_image = read_image(fixed_mask_path)
    registered_image = read_image(registered_mask_path)

    validate_direction(fixed_image)
    validate_direction(registered_image)

    fixed_array = image_to_array(fixed_image)
    registered_array = image_to_array(registered_image)

    validate_label_array(fixed_array)
    validate_label_array(registered_array)

    differences = geometry_differences(
        fixed_image,
        registered_image,
    )

    was_resampled = False

    if differences:
        if mismatch_policy == "error":
            validate_geometry(fixed_image, registered_image)

        registered_image = resample_to_reference(
            registered_image,
            fixed_image,
            is_mask=True,
        )

        registered_array = image_to_array(registered_image)
        was_resampled = True

    validate_geometry(fixed_image, registered_image)

    spacing_xyz = fixed_image.GetSpacing()
    spacing_zyx = spacing_xyz[::-1]

    voxel_volume_mm3 = float(np.prod(spacing_xyz))

    results = []

    for label_name, label_values in labels.items():
        label_values = normalize_label_values(label_values)

        fixed_binary = extract_label(
            fixed_array,
            label_values,
        )

        registered_binary = extract_label(
            registered_array,
            label_values,
        )

        fixed_count = int(np.count_nonzero(fixed_binary))
        registered_count = int(np.count_nonzero(registered_binary))

        if fixed_count == 0 and registered_count == 0:
            status = "both_empty"
        elif fixed_count == 0:
            status = "fixed_empty"
        elif registered_count == 0:
            status = "registered_empty"
        else:
            status = "ok"

        overlap = overlap_metrics(
            fixed_binary,
            registered_binary,
        )

        surface = surface_metrics(
            fixed_binary,
            registered_binary,
            spacing_zyx,
        )

        result = {
            "case_id": case_id,
            "method": method,
            "label": label_name,
            "label_values": label_values,
            "status": status,
            "fixed_voxels": fixed_count,
            "registered_voxels": registered_count,
            "fixed_volume_ml": (fixed_count * voxel_volume_mm3 / 1000),
            "registered_volume_ml": (registered_count * voxel_volume_mm3 / 1000),
            "spacing_x_mm": spacing_xyz[0],
            "spacing_y_mm": spacing_xyz[1],
            "spacing_z_mm": spacing_xyz[2],
            "was_resampled": was_resampled,
            "geometry_differences": differences,
            "reference_geometry": get_metadata(fixed_image),
            **overlap,
            **surface,
        }

        results.append(result)

    return results
