"""Generate synthetic 3D segmentation data for MedRegEval."""

import csv
from pathlib import Path

import numpy as np
import SimpleITK as sitk
from scipy.ndimage import shift

from medregeval.io import write_image

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "data" / "synthetic"


def create_segmentation(
    shape: tuple[int, int, int] = (64, 96, 96),
) -> np.ndarray:
    """Create an ellipsoidal organ with an internal lesion."""
    z, y, x = np.indices(shape)

    organ = (((z - 32) / 20) ** 2 + ((y - 48) / 26) ** 2 + ((x - 48) / 18) ** 2) <= 1

    tumor = (((z - 32) / 7) ** 2 + ((y - 43) / 8) ** 2 + ((x - 53) / 7) ** 2) <= 1

    segmentation = np.zeros(shape, dtype=np.uint8)
    segmentation[organ] = 1
    segmentation[tumor & organ] = 2

    return segmentation


def save_mask(
    array: np.ndarray,
    filename: str,
) -> Path:
    """Save a synthetic segmentation with physical metadata."""
    image = sitk.GetImageFromArray(array)

    image.SetSpacing((0.8, 0.8, 1.5))
    image.SetOrigin((0.0, 0.0, 0.0))

    return write_image(image, OUTPUT / filename)


def main() -> None:
    """Generate reference masks and demonstration manifest."""
    OUTPUT.mkdir(parents=True, exist_ok=True)

    fixed = create_segmentation()

    save_mask(fixed, "fixed.nii.gz")

    methods = {
        "identity": (0, 0, 0),
        "small_shift": (1, 2, 2),
        "medium_shift": (3, 4, 5),
        "large_shift": (6, 8, 10),
    }

    manifest_rows = []

    for method, displacement in methods.items():
        registered = shift(
            fixed,
            shift=displacement,
            order=0,
            mode="constant",
            cval=0,
            prefilter=False,
        )

        filename = f"{method}.nii.gz"

        save_mask(registered, filename)

        manifest_rows.append(
            {
                "case_id": "synthetic_001",
                "method": method,
                "fixed_mask": "fixed.nii.gz",
                "registered_mask": filename,
            }
        )

    manifest_path = OUTPUT / "manifest.csv"

    with manifest_path.open(
        "w",
        newline="",
        encoding="utf-8",
    ) as file:
        writer = csv.DictWriter(
            file,
            fieldnames=[
                "case_id",
                "method",
                "fixed_mask",
                "registered_mask",
            ],
        )

        writer.writeheader()
        writer.writerows(manifest_rows)

    print(f"Synthetic data generated in: {OUTPUT}")
    print(f"Manifest: {manifest_path}")


if __name__ == "__main__":
    main()
