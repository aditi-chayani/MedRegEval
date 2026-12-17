import hashlib
import json
import re
from pathlib import Path

import numpy as np
import pandas as pd
import SimpleITK as sitk

from medregeval.io.image_io import read_image
from medregeval.preprocessing.geometry import (
    validate_direction,
    validate_geometry,
)

from .camera import combined_bounds, create_camera_plan
from .distance import (
    compute_surface_distance_map,
    summarize_surface_distance_map,
)
from .mesh import (
    build_label_meshes,
    export_mesh,
    prepare_mesh,
)
from .rendering import render_distance_map, render_overlay


def reference_fingerprint(image: sitk.Image) -> str:
    """Fingerprint a reference segmentation and its geometry."""

    geometry = {
        "size": image.GetSize(),
        "spacing": image.GetSpacing(),
        "origin": image.GetOrigin(),
        "direction": image.GetDirection(),
    }

    digest = hashlib.sha256()

    digest.update(json.dumps(geometry, sort_keys=True).encode())

    array = sitk.GetArrayViewFromImage(image)

    digest.update(str(array.dtype).encode())

    digest.update(np.ascontiguousarray(array).tobytes())

    return digest.hexdigest()


def validate_names(names) -> None:
    """Prevent unsafe or ambiguous output filenames."""

    for name in names:
        if not isinstance(name, str):
            raise ValueError("Names must be strings.")

        if not re.fullmatch(
            r"[A-Za-z0-9_-]+",
            name,
        ):
            raise ValueError(f"Invalid name: {name}")


def create_display_meshes(
    meshes: dict,
    smoothing_iterations: int,
    reduction: float,
) -> dict:
    return {
        name: (
            prepare_mesh(
                mesh,
                smoothing_iterations,
                reduction,
            )
            if mesh is not None
            else None
        )
        for name, mesh in meshes.items()
    }


def mesh_status(fixed, registered) -> str:
    if fixed is None and registered is None:
        return "both_empty"

    if fixed is None:
        return "fixed_empty"

    if registered is None:
        return "registered_empty"

    return "ok"


def visualize_case_3d(
    fixed_mask_path: str | Path,
    output_directory: str | Path,
    config: dict,
    registered_mask_path: str | Path | None = None,
    case_id: str = "case_001",
    method: str = "unknown",
    plan_path: str | Path | None = None,
    interactive: bool = False,
) -> Path:
    """Generate reproducible 3D anatomical visualizations."""

    fixed_image = read_image(fixed_mask_path)

    validate_direction(fixed_image)

    labels = config.get("labels", {})

    if not isinstance(labels, dict) or not labels:
        raise ValueError("Configure anatomical labels.")

    validate_names(labels)

    fixed_meshes = build_label_meshes(
        fixed_image,
        labels,
    )

    registered_meshes = {}

    if registered_mask_path is not None:
        registered_image = read_image(registered_mask_path)

        validate_direction(registered_image)

        validate_geometry(
            fixed_image,
            registered_image,
        )

        registered_meshes = build_label_meshes(
            registered_image,
            labels,
        )

    fingerprint = reference_fingerprint(fixed_image)

    if plan_path is not None:
        plan = json.loads(Path(plan_path).read_text(encoding="utf-8"))

        if plan.get("schema_version") != "1.0":
            raise ValueError("Unsupported camera plan.")

        if plan.get("coordinate_system") != "LPS":
            raise ValueError("Unsupported coordinates.")

        if plan.get("projection") != "orthographic":
            raise ValueError("Unsupported projection.")

        if plan.get("reference_fingerprint") != fingerprint:
            raise ValueError("Camera plan belongs to another reference.")

        if plan.get("labels") != labels:
            raise ValueError("Anatomical labels differ from camera plan.")

    else:
        camera_settings = config.get("camera", {})

        views = camera_settings.get(
            "views",
            ["anterior", "posterior", "isometric"],
        )

        validate_names(views)

        plan = create_camera_plan(
            bounds=combined_bounds(fixed_meshes),
            views=views,
            window_size=tuple(
                camera_settings.get(
                    "window_size",
                    [1920, 1080],
                )
            ),
            margin=camera_settings.get(
                "margin",
                1.25,
            ),
            custom_views=camera_settings.get(
                "custom_views",
                {},
            ),
        )

        plan["reference_fingerprint"] = fingerprint
        plan["labels"] = labels

        plan["styles"] = config.get("styles", {})

        plan["mesh"] = config.get("mesh", {})

        plan["distance_map"] = config.get(
            "distance_map",
            {},
        )

    validate_names(plan["views"])

    styles = plan.get("styles", {})

    mesh_settings = plan.get("mesh", {})

    smoothing = int(
        mesh_settings.get(
            "smoothing_iterations",
            0,
        )
    )

    reduction = float(
        mesh_settings.get(
            "reduction",
            0.0,
        )
    )

    fixed_display = create_display_meshes(
        fixed_meshes,
        smoothing,
        reduction,
    )

    registered_display = create_display_meshes(
        registered_meshes,
        smoothing,
        reduction,
    )

    output = Path(output_directory)

    if output.exists() and any(output.iterdir()):
        raise FileExistsError(f"Output directory is not empty: {output}")

    output.mkdir(parents=True, exist_ok=True)

    (output / "camera_plan.json").write_text(
        json.dumps(plan, indent=2),
        encoding="utf-8",
    )

    metadata = []

    mesh_formats = mesh_settings.get(
        "export_formats",
        ["vtp"],
    )

    if not set(mesh_formats) <= {"vtp", "stl"}:
        raise ValueError("Unsupported mesh export format.")

    for role, meshes in [
        ("fixed", fixed_meshes),
        ("registered", registered_meshes),
    ]:
        for name, mesh in meshes.items():
            if mesh is None:
                continue

            for extension in mesh_formats:
                export_mesh(
                    mesh,
                    output / "meshes" / f"{role}_{name}.{extension}",
                )

            metadata.append(
                {
                    "case_id": case_id,
                    "method": method,
                    "role": role,
                    "label": name,
                    "vertices": mesh.n_points,
                    "faces": mesh.n_cells,
                    "surface_area_mm2": float(mesh.area),
                    "mesh_volume_mm3": float(mesh.volume),
                }
            )

    window_size = tuple(plan["window_size"])

    for view, camera in plan["views"].items():
        render_overlay(
            fixed_meshes=fixed_display,
            registered_meshes=registered_display,
            camera=camera,
            output_path=(output / "views" / f"{view}.png"),
            window_size=window_size,
            styles=styles,
            title=f"{case_id} | {method} | {view}",
            interactive=interactive,
        )

    distance_settings = plan.get(
        "distance_map",
        {},
    )

    distance_rows = []

    if registered_mask_path is not None:
        for name in labels:
            fixed = fixed_meshes[name]

            registered = registered_meshes[name]

            status = mesh_status(
                fixed,
                registered,
            )

            row = {
                "case_id": case_id,
                "method": method,
                "label": name,
                "status": status,
            }

            if status == "ok" and distance_settings.get(
                "enabled",
                True,
            ):
                distance_mesh = compute_surface_distance_map(
                    registered,
                    fixed,
                )

                row.update(summarize_surface_distance_map(distance_mesh))

                export_mesh(
                    distance_mesh,
                    output / "meshes" / f"distance_{name}.vtp",
                )

                for view, camera in plan["views"].items():
                    render_distance_map(
                        mesh=distance_mesh,
                        camera=camera,
                        output_path=(output / "distance_maps" / name / f"{view}.png"),
                        window_size=window_size,
                        maximum_distance=distance_settings.get(
                            "maximum_mm",
                            10.0,
                        ),
                        title=(f"{case_id} | {method} | {name} | {view}"),
                    )

            distance_rows.append(row)

    pd.DataFrame(metadata).to_csv(
        output / "mesh_metadata.csv",
        index=False,
    )

    distance_columns = [
        "case_id",
        "method",
        "label",
        "status",
        "n_vertices",
        "mean_mm",
        "median_mm",
        "p95_mm",
        "max_mm",
    ]

    pd.DataFrame(
        distance_rows,
        columns=distance_columns,
    ).to_csv(
        output / "surface_distance_summary.csv",
        index=False,
    )

    run_metadata = {
        "case_id": case_id,
        "method": method,
        "reference_fingerprint": fingerprint,
        "shared_camera_plan_used": plan_path is not None,
        "coordinate_system": "LPS",
        "distance_direction": "registered_to_fixed",
        "distance_definition": "vertex_to_triangle_surface",
        "smoothing_for_display_only": True,
        "views": list(plan["views"]),
        "fixed_empty_labels": [
            name for name, mesh in fixed_meshes.items() if mesh is None
        ],
        "registered_empty_labels": [
            name for name, mesh in registered_meshes.items() if mesh is None
        ],
    }

    (output / "run_metadata.json").write_text(
        json.dumps(run_metadata, indent=2),
        encoding="utf-8",
    )

    return output
