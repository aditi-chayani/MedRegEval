from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from medregeval.comparison.validation import (
    METRIC_DIRECTIONS,
    matched_metric_table,
)

METRIC_LABELS = {
    "dice": "Dice coefficient",
    "iou": "Intersection over Union",
    "hd95_mm": "HD95 (mm)",
    "assd_mm": "ASSD (mm)",
}


def save_figure(
    figure,
    output: str | Path,
    formats=("png", "pdf", "svg"),
    dpi: int = 300,
) -> list[Path]:
    """Export one figure in multiple formats."""

    output = Path(output)

    output.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    paths = []

    try:
        for extension in formats:
            if extension not in {"png", "pdf", "svg"}:
                raise ValueError(f"Unsupported format: {extension}")

            path = output.with_suffix(f".{extension}")

            figure.savefig(
                path,
                dpi=dpi,
                bbox_inches="tight",
                facecolor="white",
            )

            paths.append(path)

        return paths

    finally:
        plt.close(figure)


def plot_distributions(
    data: pd.DataFrame,
    label: str,
    metric: str,
    methods: list[str],
    output: str | Path,
    kind: str = "box",
    formats=("png", "pdf", "svg"),
    dpi: int = 300,
):
    """Plot metric distributions on common cases."""

    table = matched_metric_table(
        data,
        label,
        metric,
        methods,
    )

    if table.empty:
        return []

    values = [table[method].to_numpy() for method in methods]

    figure, axis = plt.subplots(figsize=(9, 5.5))

    positions = np.arange(1, len(methods) + 1)

    if kind == "box":
        boxes = axis.boxplot(
            values,
            positions=positions,
            patch_artist=True,
            showfliers=False,
        )

        for box in boxes["boxes"]:
            box.set_facecolor("#99D5CF")
            box.set_edgecolor("#176B65")

    elif kind == "violin":
        for position, sample in zip(
            positions,
            values,
            strict=True,
        ):
            if len(sample) > 1 and np.ptp(sample) > 0:
                axis.violinplot(
                    [sample],
                    positions=[position],
                    showmedians=True,
                )
            else:
                axis.scatter(
                    [position],
                    [sample[0]],
                    marker="_",
                    s=200,
                )

    else:
        plt.close(figure)
        raise ValueError("Unknown plot type.")

    rng = np.random.default_rng(42)

    for position, sample in zip(
        positions,
        values,
        strict=True,
    ):
        jitter = rng.uniform(
            -0.08,
            0.08,
            len(sample),
        )

        axis.scatter(
            position + jitter,
            sample,
            s=14,
            alpha=0.45,
            color="#334155",
        )

    axis.set_xticks(
        positions,
        labels=methods,
        rotation=20,
        ha="right",
    )

    axis.set_ylabel(METRIC_LABELS[metric])

    axis.set_title(f"{label.title()} | {METRIC_LABELS[metric]} | n={len(table)}")

    if metric in {"dice", "iou"}:
        axis.set_ylim(-0.02, 1.02)

    axis.grid(
        axis="y",
        alpha=0.2,
    )

    axis.spines[["top", "right"]].set_visible(False)

    figure.tight_layout()

    return save_figure(
        figure,
        output,
        formats,
        dpi,
    )


def plot_paired_comparison(
    data: pd.DataFrame,
    label: str,
    metric: str,
    methods: list[str],
    output: str | Path,
    formats=("png", "pdf", "svg"),
    dpi: int = 300,
):
    """Connect observations belonging to the same case."""

    table = matched_metric_table(
        data,
        label,
        metric,
        methods,
    )

    if table.empty:
        return []

    figure, axis = plt.subplots(figsize=(9, 5.5))

    positions = np.arange(len(methods))

    for row in table.to_numpy():
        axis.plot(
            positions,
            row,
            color="#64748B",
            alpha=0.22,
            linewidth=0.8,
            marker="o",
            markersize=3,
        )

    axis.plot(
        positions,
        table.mean().to_numpy(),
        color="#0F766E",
        linewidth=3,
        marker="o",
        label="Mean",
    )

    axis.set_xticks(
        positions,
        labels=methods,
        rotation=20,
        ha="right",
    )

    axis.set_ylabel(METRIC_LABELS[metric])

    axis.set_title(f"{label.title()} | Paired comparison | n={len(table)}")

    if metric in {"dice", "iou"}:
        axis.set_ylim(-0.02, 1.02)

    axis.legend()

    axis.grid(axis="y", alpha=0.2)

    figure.tight_layout()

    return save_figure(
        figure,
        output,
        formats,
        dpi,
    )


def plot_case_heatmap(
    data: pd.DataFrame,
    label: str,
    metric: str,
    methods: list[str],
    output: str | Path,
    formats=("png", "pdf", "svg"),
    dpi: int = 300,
):
    """Visualize case-level performance and missing values."""

    subset = data.loc[data["label"].eq(label) & data["method"].isin(methods)]

    table = subset.pivot(
        index="case_id",
        columns="method",
        values=metric,
    ).reindex(columns=methods)

    table = table.sort_index()

    if table.empty:
        return []

    values = table.to_numpy(dtype=float)

    if not np.isfinite(values).any():
        return []

    figure, axis = plt.subplots(
        figsize=(
            max(6, len(methods) * 1.5),
            max(5, len(table) * 0.24),
        )
    )

    cmap_name = "viridis" if METRIC_DIRECTIONS[metric] == "higher" else "viridis_r"

    cmap = plt.get_cmap(cmap_name).copy()

    cmap.set_bad("#D1D5DB")

    limits = {"vmin": 0, "vmax": 1} if metric in {"dice", "iou"} else {"vmin": 0}

    image = axis.imshow(
        np.ma.masked_invalid(values),
        aspect="auto",
        cmap=cmap,
        **limits,
    )

    axis.set_xticks(
        range(len(methods)),
        labels=methods,
        rotation=25,
        ha="right",
    )

    axis.set_yticks(
        range(len(table)),
        labels=table.index,
        fontsize=7,
    )

    axis.set_title(f"{label.title()} | {METRIC_LABELS[metric]}")

    figure.colorbar(
        image,
        ax=axis,
        label=METRIC_LABELS[metric],
    )

    figure.tight_layout()

    return save_figure(
        figure,
        output,
        formats,
        dpi,
    )


def plot_significance_matrix(
    tests: pd.DataFrame,
    label: str,
    metric: str,
    methods: list[str],
    output: str | Path,
    formats=("png", "pdf", "svg"),
    dpi: int = 300,
):
    """Plot Holm-adjusted pairwise p-values."""

    matrix = np.full(
        (len(methods), len(methods)),
        np.nan,
    )

    subset = tests.loc[tests["label"].eq(label) & tests["metric"].eq(metric)]

    for row in subset.itertuples():
        first = methods.index(row.method_a)
        second = methods.index(row.method_b)

        matrix[first, second] = row.p_holm
        matrix[second, first] = row.p_holm

    figure, axis = plt.subplots(figsize=(7, 6))

    cmap = plt.get_cmap("viridis_r").copy()
    cmap.set_bad("#E5E7EB")

    image = axis.imshow(
        np.ma.masked_invalid(matrix),
        cmap=cmap,
        vmin=0,
        vmax=1,
    )

    axis.set_xticks(
        range(len(methods)),
        labels=methods,
        rotation=30,
        ha="right",
    )

    axis.set_yticks(
        range(len(methods)),
        labels=methods,
    )

    for first in range(len(methods)):
        for second in range(len(methods)):
            value = matrix[first, second]

            if np.isfinite(value):
                axis.text(
                    second,
                    first,
                    f"{value:.3g}",
                    ha="center",
                    va="center",
                    color=("white" if value > 0.55 else "black"),
                )

    axis.set_title(f"{label.title()} | Adjusted p-values")

    figure.colorbar(image, ax=axis)

    figure.tight_layout()

    return save_figure(
        figure,
        output,
        formats,
        dpi,
    )
