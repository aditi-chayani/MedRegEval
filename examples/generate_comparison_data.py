from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]

OUTPUT = ROOT / "data" / "comparison_synthetic"


def main():
    rng = np.random.default_rng(42)

    methods = {
        "affine": 0.00,
        "bspline": 0.05,
        "voxelmorph": 0.07,
        "transmorph": 0.08,
    }

    rows = []

    for index in range(1, 37):
        case_id = f"synthetic_{index:03d}"

        difficulty = rng.normal(0, 0.05)

        for label in ["kidney", "tumor"]:
            base = 0.79 if label == "kidney" else 0.60

            for method, improvement in methods.items():
                dice = float(
                    np.clip(
                        base + difficulty + improvement + rng.normal(0, 0.035),
                        0.01,
                        0.99,
                    )
                )

                iou = dice / (2 - dice)

                hd95 = max(
                    0.1,
                    25 * (1 - dice) + rng.normal(0, 0.8),
                )

                assd = max(
                    0.01,
                    hd95
                    * rng.uniform(
                        0.15,
                        0.40,
                    ),
                )

                rows.append(
                    {
                        "case_id": case_id,
                        "method": method,
                        "label": label,
                        "dice": dice,
                        "iou": iou,
                        "hd95_mm": hd95,
                        "assd_mm": assd,
                        "status": "ok",
                    }
                )

    data = pd.DataFrame(rows)

    missing = data["case_id"].eq("synthetic_003") & data["method"].eq("voxelmorph")

    data = data.loc[~missing].copy()

    undefined = (
        data["case_id"].eq("synthetic_007")
        & data["method"].eq("transmorph")
        & data["label"].eq("tumor")
    )

    data.loc[
        undefined,
        ["dice", "iou"],
    ] = 0.0

    data.loc[
        undefined,
        ["hd95_mm", "assd_mm"],
    ] = np.nan

    data.loc[
        undefined,
        "status",
    ] = "registered_empty"

    OUTPUT.mkdir(
        parents=True,
        exist_ok=True,
    )

    path = OUTPUT / "metrics_per_case.csv"

    data.to_csv(
        path,
        index=False,
    )

    print(f"Saved synthetic metrics: {path}")
    print(f"Rows: {len(data)}")
    print("Synthetic software-testing data only.")


if __name__ == "__main__":
    main()
