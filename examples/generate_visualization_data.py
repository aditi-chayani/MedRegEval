from pathlib import Path

import numpy as np
import SimpleITK as sitk
from scipy.ndimage import gaussian_filter, shift

ROOT = Path(__file__).resolve().parents[1]

OUTPUT = ROOT / "data" / "visualization_synthetic"


def save_volume(
    array: np.ndarray,
    filename: str,
) -> None:
    image = sitk.GetImageFromArray(array)

    image.SetSpacing((0.8, 0.8, 1.5))
    image.SetOrigin((0.0, 0.0, 0.0))

    sitk.WriteImage(
        image,
        str(OUTPUT / filename),
        True,
    )


def main() -> None:
    OUTPUT.mkdir(parents=True, exist_ok=True)

    rng = np.random.default_rng(42)

    shape = (64, 96, 96)

    z, y, x = np.indices(shape)

    body = (((z - 32) / 31) ** 2 + ((y - 48) / 44) ** 2 + ((x - 48) / 44) ** 2) <= 1

    kidney = (((z - 32) / 20) ** 2 + ((y - 48) / 26) ** 2 + ((x - 48) / 18) ** 2) <= 1

    tumor = (((z - 32) / 7) ** 2 + ((y - 43) / 8) ** 2 + ((x - 53) / 7) ** 2) <= 1

    tumor &= kidney

    image = np.full(shape, -1000, dtype=np.float32)

    image[body] = -80
    image[kidney] = 110
    image[tumor] = 45

    image = gaussian_filter(image, sigma=0.8)

    image += rng.normal(
        0,
        5,
        size=shape,
    ).astype(np.float32)

    mask = np.zeros(shape, dtype=np.uint8)

    mask[kidney] = 1
    mask[tumor] = 2

    save_volume(image, "fixed_image.nii.gz")
    save_volume(mask, "fixed_mask.nii.gz")

    transformations = {
        "identity": (0, 0, 0),
        "small_shift": (1, 2, 2),
        "medium_shift": (3, 4, 5),
        "large_shift": (6, 8, 10),
    }

    for name, displacement in transformations.items():
        registered_image = shift(
            image,
            displacement,
            order=1,
            mode="constant",
            cval=-1000,
            prefilter=False,
        )

        registered_mask = shift(
            mask,
            displacement,
            order=0,
            mode="constant",
            cval=0,
            prefilter=False,
        )

        save_volume(
            registered_image.astype(np.float32),
            f"{name}_image.nii.gz",
        )

        save_volume(
            registered_mask.astype(np.uint8),
            f"{name}_mask.nii.gz",
        )

    print(f"Synthetic volumes saved to {OUTPUT}")


if __name__ == "__main__":
    main()
