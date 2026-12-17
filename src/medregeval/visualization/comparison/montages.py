import hashlib
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd
from PIL import Image

from .plots import save_figure


def plan_fingerprint(path: str | Path) -> str:
    """Hash a normalized visualization plan."""

    content = json.loads(Path(path).read_text(encoding="utf-8"))

    normalized = json.dumps(
        content,
        sort_keys=True,
        separators=(",", ":"),
    )

    return hashlib.sha256(normalized.encode()).hexdigest()


def load_visual_manifest(
    manifest_path: str | Path,
) -> pd.DataFrame:
    """Load image and visualization-plan references."""

    manifest_path = Path(manifest_path).resolve()

    data = pd.read_csv(
        manifest_path,
        dtype=str,
        keep_default_na=False,
    )

    required = {
        "case_id",
        "method",
        "visual_type",
        "view_id",
        "image_path",
        "plan_path",
    }

    missing = required - set(data.columns)

    if missing:
        raise ValueError(f"Missing visual columns: {sorted(missing)}")

    for column in required:
        if data[column].str.strip().eq("").any():
            raise ValueError(f"Empty visual manifest field: {column}")

    keys = [
        "case_id",
        "method",
        "visual_type",
        "view_id",
    ]

    if data.duplicated(keys).any():
        raise ValueError("Duplicate visual manifest entries.")

    for column in ["image_path", "plan_path"]:
        data[column] = data[column].map(
            lambda value: str(
                (manifest_path.parent / Path(value).expanduser()).resolve()
            )
        )

    return data


def create_comparison_montage(
    manifest: pd.DataFrame,
    case_id: str,
    visual_type: str,
    methods: list[str],
    view_ids: list[str],
    output: str | Path,
    formats=("png", "pdf", "svg"),
    dpi: int = 300,
):
    """Assemble comparable views into a research figure."""

    if not methods or not view_ids:
        raise ValueError("Methods and views cannot be empty.")

    subset = manifest.loc[
        manifest["case_id"].eq(case_id)
        & manifest["visual_type"].eq(visual_type)
        & manifest["method"].isin(methods)
        & manifest["view_id"].isin(view_ids)
    ]

    if subset.empty:
        raise ValueError("No matching visual entries.")

    fingerprints = {plan_fingerprint(path) for path in subset["plan_path"].unique()}

    if len(fingerprints) != 1:
        raise ValueError("Visualization plans do not match.")

    image_sizes = set()

    for path in subset["image_path"]:
        with Image.open(path) as image:
            image_sizes.add(image.size)

    if len(image_sizes) != 1:
        raise ValueError("Source image resolutions differ.")

    figure, axes = plt.subplots(
        len(view_ids),
        len(methods),
        figsize=(
            3.4 * len(methods),
            3.1 * len(view_ids),
        ),
        squeeze=False,
    )

    try:
        for row_index, view in enumerate(view_ids):
            for col_index, method in enumerate(methods):
                axis = axes[row_index, col_index]

                axis.set_axis_off()

                if row_index == 0:
                    axis.set_title(
                        method,
                        fontsize=11,
                        fontweight="bold",
                    )

                selected = subset.loc[
                    subset["view_id"].eq(view) & subset["method"].eq(method)
                ]

                if selected.empty:
                    axis.text(
                        0.5,
                        0.5,
                        "Missing view",
                        ha="center",
                        va="center",
                        transform=axis.transAxes,
                    )
                else:
                    path = selected.iloc[0]["image_path"]

                    with Image.open(path) as image:
                        axis.imshow(image.convert("RGB"))

                if col_index == 0:
                    axis.text(
                        -0.06,
                        0.5,
                        view,
                        rotation=90,
                        va="center",
                        ha="right",
                        transform=axis.transAxes,
                    )

        figure.suptitle(
            f"{case_id} | {visual_type}",
            fontsize=14,
        )

        figure.tight_layout()

        return save_figure(
            figure,
            output,
            formats,
            dpi,
        )

    except Exception:
        plt.close(figure)
        raise
