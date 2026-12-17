import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd
import SimpleITK as sitk

from medregeval.io.image_io import read_image
from medregeval.preprocessing.geometry import validate_geometry
from medregeval.preprocessing.labels import validate_label_array

from .intensity import (
    ct_window,
    normalize_for_display,
    percentile_window,
)
from .orientation import (
    canonicalize,
    extract_slice,
    get_physical_position,
    get_slice_aspect,
)
from .rendering import save_montage, save_slice_figure
from .sampling import sample_slices


def image_fingerprint(image: sitk.Image) -> str:
    """Hash reference geometry and voxel contents."""

    digest = hashlib.sha256()

    geometry = {
        "size": image.GetSize(),
        "spacing": image.GetSpacing(),
        "origin": image.GetOrigin(),
        "direction": image.GetDirection(),
    }

    digest.update(json.dumps(geometry, sort_keys=True).encode())

    array = sitk.GetArrayViewFromImage(image)

    digest.update(str(array.dtype).encode())
    digest.update(np.ascontiguousarray(array).tobytes())

    return digest.hexdigest()


def load_aligned(
    path: str | Path,
    reference: sitk.Image,
    is_mask: bool = False,
) -> np.ndarray:
    image = canonicalize(read_image(path))

    validate_geometry(reference, image)

    array = sitk.GetArrayFromImage(image)

    if is_mask:
        validate_label_array(array)

    return array


def create_visualization_plan(
    reference: sitk.Image,
    config: dict,
    reference_mask: np.ndarray | None = None,
) -> dict:
    """Build a reusable plan from the fixed reference."""

    reference = canonicalize(reference)

    array = sitk.GetArrayFromImage(reference)

    if reference_mask is not None and reference_mask.shape != array.shape:
        raise ValueError("Reference mask shape mismatch.")

    sampling = config.get("sampling", {})
    intensity = config.get("intensity", {})
    rendering = config.get("rendering", {})

    mode = intensity.get("mode", "percentile")

    if mode == "ct":
        limits = ct_window(
            intensity.get("level", 40),
            intensity.get("width", 400),
        )
    elif mode == "percentile":
        limits = percentile_window(
            array,
            intensity.get("lower", 1),
            intensity.get("upper", 99),
        )
    else:
        raise ValueError(f"Unknown intensity mode: {mode}")

    planes = config.get(
        "planes",
        ["axial", "coronal", "sagittal"],
    )

    if not planes or len(planes) != len(set(planes)):
        raise ValueError("Invalid or duplicate planes.")

    plan = {
        "schema_version": "1.0",
        "orientation": "LPS",
        "reference_fingerprint": image_fingerprint(reference),
        "size_xyz": list(reference.GetSize()),
        "spacing_xyz_mm": list(reference.GetSpacing()),
        "origin_xyz_mm": list(reference.GetOrigin()),
        "direction": list(reference.GetDirection()),
        "intensity_limits": list(limits),
        "sampling": sampling,
        "rendering": rendering,
        "planes": {},
    }

    for plane in planes:
        indices = sample_slices(
            shape=array.shape,
            plane=plane,
            count=sampling.get("num_slices", 10),
            strategy=sampling.get("strategy", "uniform"),
            reference_mask=reference_mask,
            explicit_indices=sampling.get(
                "explicit_indices",
                {},
            ).get(plane),
            margin=sampling.get("margin_voxels", 0),
        )

        plan["planes"][plane] = [
            {
                "slice_number": number,
                "voxel_index": index,
                "position_mm": get_physical_position(
                    reference,
                    plane,
                    index,
                ),
            }
            for number, index in enumerate(indices, start=1)
        ]

    return plan


def visualize_case(
    fixed_image_path: str | Path,
    output_directory: str | Path,
    config: dict,
    registered_image_path: str | Path | None = None,
    fixed_mask_path: str | Path | None = None,
    registered_mask_path: str | Path | None = None,
    case_id: str = "case_001",
    method: str = "unknown",
    plan_path: str | Path | None = None,
) -> Path:
    """Generate standardized 2D outputs for one case."""

    reference = canonicalize(read_image(fixed_image_path))

    fixed = sitk.GetArrayFromImage(reference)

    fixed_mask = None
    registered_mask = None
    registered = None

    if fixed_mask_path is not None:
        fixed_mask = load_aligned(
            fixed_mask_path,
            reference,
            is_mask=True,
        )

    if registered_mask_path is not None:
        registered_mask = load_aligned(
            registered_mask_path,
            reference,
            is_mask=True,
        )

    if registered_image_path is not None:
        registered = load_aligned(
            registered_image_path,
            reference,
        )

    if plan_path is not None:
        plan = json.loads(Path(plan_path).read_text(encoding="utf-8"))

        if plan.get("schema_version") != "1.0":
            raise ValueError("Unsupported plan version.")

        if plan.get("orientation") != "LPS":
            raise ValueError("Unsupported plan orientation.")

        if plan.get("reference_fingerprint") != image_fingerprint(reference):
            raise ValueError(
                "Visualization plan belongs to a different fixed reference image."
            )
    else:
        roi_mask = fixed_mask

        roi_labels = config.get(
            "sampling",
            {},
        ).get("roi_labels")

        if fixed_mask is not None and roi_labels:
            roi_mask = np.isin(fixed_mask, roi_labels)

        plan = create_visualization_plan(
            reference,
            config,
            roi_mask,
        )

    limits = tuple(plan["intensity_limits"])

    fixed_display = normalize_for_display(
        fixed,
        limits,
    )

    registered_display = None

    if registered is not None:
        registered_display = normalize_for_display(
            registered,
            limits,
        )

    rendering = plan.get("rendering", {})

    dpi = int(rendering.get("dpi", 300))
    columns = int(rendering.get("montage_columns", 5))
    page_size = int(rendering.get("slices_per_page", 20))
    tiles = int(rendering.get("checkerboard_tiles", 8))
    alpha = float(rendering.get("fusion_alpha", 0.5))

    formats = rendering.get("formats", ["png"])

    label_values = rendering.get("contour_labels")

    if not formats or not set(formats) <= {"png", "pdf"}:
        raise ValueError("Supported formats: png and pdf.")

    if min(dpi, columns, page_size, tiles) < 1:
        raise ValueError("Invalid rendering settings.")

    if not 0 <= alpha <= 1:
        raise ValueError("Invalid fusion alpha.")

    if fixed_mask is not None:
        fixed_mask = (
            np.isin(fixed_mask, label_values) if label_values else fixed_mask != 0
        )

    if registered_mask is not None:
        registered_mask = (
            np.isin(registered_mask, label_values)
            if label_values
            else registered_mask != 0
        )

    output = Path(output_directory)

    if output.exists() and any(output.iterdir()):
        raise FileExistsError(f"Output directory is not empty: {output}")

    output.mkdir(parents=True, exist_ok=True)

    (output / "visualization_plan.json").write_text(
        json.dumps(plan, indent=2),
        encoding="utf-8",
    )

    metadata = []

    for plane, slices in plan["planes"].items():
        plane_directory = output / plane

        plane_directory.mkdir(exist_ok=True)

        aspect = get_slice_aspect(
            reference.GetSpacing(),
            plane,
        )

        montage_images = []
        montage_labels = []

        for item in slices:
            number = item["slice_number"]
            index = item["voxel_index"]
            position = item["position_mm"]

            fixed_slice = extract_slice(
                fixed_display,
                plane,
                index,
            )

            registered_slice = (
                extract_slice(
                    registered_display,
                    plane,
                    index,
                )
                if registered_display is not None
                else None
            )

            fm = (
                extract_slice(fixed_mask, plane, index)
                if fixed_mask is not None
                else None
            )

            rm = (
                extract_slice(
                    registered_mask,
                    plane,
                    index,
                )
                if registered_mask is not None
                else None
            )

            title = (
                f"{case_id} | {method} | {plane.title()} | "
                f"Slice {number:03d} | Index {index} | "
                f"{position:.2f} mm"
            )

            stem = f"{plane}_slice_{number:03d}"

            for extension in formats:
                filename = f"{stem}.{extension}"

                save_slice_figure(
                    fixed=fixed_slice,
                    registered=registered_slice,
                    fixed_mask=fm,
                    registered_mask=rm,
                    output_path=plane_directory / filename,
                    plane=plane,
                    aspect=aspect,
                    title=title,
                    dpi=dpi,
                    tiles=tiles,
                    alpha=alpha,
                )

                metadata.append(
                    {
                        "case_id": case_id,
                        "method": method,
                        "plane": plane,
                        "slice_number": number,
                        "voxel_index": index,
                        "position_mm": position,
                        "intensity_min": limits[0],
                        "intensity_max": limits[1],
                        "physical_aspect": aspect,
                        "filename": f"{plane}/{filename}",
                    }
                )

            montage_images.append(fixed_slice)
            montage_labels.append(f"Slice {number:03d} | Index {index}")

        for page, start in enumerate(
            range(0, len(montage_images), page_size),
            start=1,
        ):
            stop = start + page_size

            for extension in formats:
                save_montage(
                    images=montage_images[start:stop],
                    labels=montage_labels[start:stop],
                    output_path=(
                        plane_directory / f"montage_fixed_{page:03d}.{extension}"
                    ),
                    plane=plane,
                    aspect=aspect,
                    columns=columns,
                    dpi=dpi,
                )

    pd.DataFrame(metadata).to_csv(
        output / "slice_metadata.csv",
        index=False,
    )

    run_metadata = {
        "case_id": case_id,
        "method": method,
        "reference_fingerprint": plan["reference_fingerprint"],
        "shared_plan_used": plan_path is not None,
        "slice_files": len(metadata),
        "difference_type": "normalized_display_intensity",
    }

    (output / "run_metadata.json").write_text(
        json.dumps(run_metadata, indent=2),
        encoding="utf-8",
    )

    return output
