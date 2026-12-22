"""Generate synthetic documentation figures using MedRegEval."""

import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def run_command(*arguments):
    """Execute a command from the repository root."""
    subprocess.run(
        [str(value) for value in arguments],
        cwd=ROOT,
        check=True,
    )


def run_cli(*arguments):
    """Execute the installed MedRegEval command-line interface."""
    run_command(
        sys.executable,
        "-m",
        "medregeval",
        *arguments,
    )


def main():
    run_command(
        sys.executable,
        "examples/generate_visualization_data.py",
    )

    data = ROOT / "data" / "visualization_synthetic"

    output = ROOT / "outputs" / "documentation_demo"

    output_2d = output / "two_d"
    output_3d = output / "three_d"

    if output.exists():
        raise FileExistsError(
            "Documentation demo output already exists. "
            "Move the previous output before rerunning."
        )

    run_cli(
        "visualize-2d",
        "--fixed-image",
        data / "fixed_image.nii.gz",
        "--registered-image",
        data / "small_shift_image.nii.gz",
        "--fixed-mask",
        data / "fixed_mask.nii.gz",
        "--registered-mask",
        data / "small_shift_mask.nii.gz",
        "--config",
        ROOT / "configs" / "visualization_2d.yaml",
        "--strategy",
        "uniform",
        "--num-slices",
        "5",
        "--case-id",
        "synthetic_demo",
        "--method",
        "small_shift",
        "--output",
        output_2d,
    )

    run_cli(
        "visualize-3d",
        "--fixed-mask",
        data / "fixed_mask.nii.gz",
        "--registered-mask",
        data / "small_shift_mask.nii.gz",
        "--config",
        ROOT / "configs" / "visualization_3d.yaml",
        "--case-id",
        "synthetic_demo",
        "--method",
        "small_shift",
        "--output",
        output_3d,
    )

    assets = ROOT / "docs" / "assets"

    assets.mkdir(
        parents=True,
        exist_ok=True,
    )

    figures = {
        output_2d / "axial" / "axial_slice_003.png": "synthetic_axial.png",
        output_2d / "coronal" / "coronal_slice_003.png": "synthetic_coronal.png",
        output_2d / "sagittal" / "sagittal_slice_003.png": "synthetic_sagittal.png",
        output_3d / "views" / "isometric.png": "synthetic_3d.png",
        output_3d
        / "distance_maps"
        / "tumor"
        / "isometric.png": "synthetic_surface_distance.png",
    }

    for source, filename in figures.items():
        if not source.is_file():
            raise FileNotFoundError(source)

        destination = assets / filename

        shutil.copy2(
            source,
            destination,
        )

        print(f"Created: {destination}")

    print("Documentation figures generated successfully.")


if __name__ == "__main__":
    main()
