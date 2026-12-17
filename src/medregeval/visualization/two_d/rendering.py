from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D

from .orientation import ORIENTATION_MARKERS
from .overlays import blend_images, checkerboard, difference_map

FIXED_COLOR = "#2DD4BF"
REGISTERED_COLOR = "#FB923C"


def add_orientation_markers(ax, plane: str) -> None:
    left, right, top, bottom = ORIENTATION_MARKERS[plane]

    positions = [
        (0.03, 0.5, left),
        (0.97, 0.5, right),
        (0.5, 0.97, top),
        (0.5, 0.03, bottom),
    ]

    for x, y, marker in positions:
        ax.text(
            x,
            y,
            marker,
            transform=ax.transAxes,
            color="white",
            fontsize=9,
            fontweight="bold",
            ha="center",
            va="center",
            bbox={
                "facecolor": "black",
                "alpha": 0.6,
                "edgecolor": "none",
                "pad": 1,
            },
        )


def draw_contour(
    ax,
    mask: np.ndarray,
    color: str,
    linestyle: str = "-",
) -> None:
    binary = mask.astype(bool)

    if not binary.any():
        return

    padded = np.pad(
        binary.astype(float),
        1,
        constant_values=0,
    )

    rows, cols = binary.shape

    ax.contour(
        np.arange(-1, cols + 1),
        np.arange(-1, rows + 1),
        padded,
        levels=[0.5],
        colors=[color],
        linewidths=1.3,
        linestyles=linestyle,
    )


def draw_panel(
    ax,
    image: np.ndarray,
    title: str,
    plane: str,
    aspect: float,
    fixed_mask: np.ndarray | None = None,
    registered_mask: np.ndarray | None = None,
    cmap: str = "gray",
) -> None:
    ax.imshow(
        image,
        cmap=cmap,
        vmin=0,
        vmax=1,
        aspect=aspect,
        interpolation="nearest",
        origin="upper",
    )

    if fixed_mask is not None:
        draw_contour(ax, fixed_mask, FIXED_COLOR)

    if registered_mask is not None:
        draw_contour(
            ax,
            registered_mask,
            REGISTERED_COLOR,
            "--",
        )

    rows, cols = image.shape[:2]

    ax.set_xlim(-0.5, cols - 0.5)
    ax.set_ylim(rows - 0.5, -0.5)

    add_orientation_markers(ax, plane)

    ax.set_title(title, fontsize=10, pad=8)
    ax.axis("off")


def save_slice_figure(
    fixed: np.ndarray,
    output_path: str | Path,
    plane: str,
    aspect: float,
    title: str,
    registered: np.ndarray | None = None,
    fixed_mask: np.ndarray | None = None,
    registered_mask: np.ndarray | None = None,
    dpi: int = 300,
    tiles: int = 8,
    alpha: float = 0.5,
) -> None:
    """Export a standardized multi-panel slice figure."""

    panels = [("Fixed reference", fixed, fixed_mask, None, "gray")]

    if registered is not None:
        panels.extend(
            [
                (
                    "Registered",
                    registered,
                    None,
                    registered_mask,
                    "gray",
                ),
                (
                    "Segmentation comparison",
                    fixed,
                    fixed_mask,
                    registered_mask,
                    "gray",
                ),
                (
                    "Checkerboard",
                    checkerboard(fixed, registered, tiles),
                    None,
                    None,
                    "gray",
                ),
                (
                    "Image fusion",
                    blend_images(fixed, registered, alpha),
                    None,
                    None,
                    "gray",
                ),
                (
                    "Display intensity difference",
                    difference_map(fixed, registered),
                    None,
                    None,
                    "magma",
                ),
            ]
        )
    elif registered_mask is not None:
        panels.append(
            (
                "Segmentation comparison",
                fixed,
                fixed_mask,
                registered_mask,
                "gray",
            )
        )

    ncols = min(3, len(panels))
    nrows = int(np.ceil(len(panels) / ncols))

    fig, axes = plt.subplots(
        nrows,
        ncols,
        figsize=(4 * ncols, 4 * nrows + 0.8),
        squeeze=False,
        layout="constrained",
    )

    try:
        for ax, panel in zip(
            axes.flat,
            panels,
            strict=False,
        ):
            name, image, fm, rm, cmap = panel

            draw_panel(
                ax,
                image,
                name,
                plane,
                aspect,
                fm,
                rm,
                cmap,
            )

        for ax in list(axes.flat)[len(panels) :]:
            ax.axis("off")

        fig.suptitle(
            title,
            fontsize=12,
            fontweight="bold",
        )

        handles = []

        if fixed_mask is not None:
            handles.append(
                Line2D(
                    [0],
                    [0],
                    color=FIXED_COLOR,
                    label="Fixed mask",
                )
            )

        if registered_mask is not None:
            handles.append(
                Line2D(
                    [0],
                    [0],
                    color=REGISTERED_COLOR,
                    linestyle="--",
                    label="Registered mask",
                )
            )

        if handles:
            fig.legend(
                handles=handles,
                loc="outside lower center",
                ncol=len(handles),
                frameon=False,
            )

        path = Path(output_path)
        path.parent.mkdir(parents=True, exist_ok=True)

        fig.savefig(
            path,
            dpi=dpi,
            facecolor="white",
        )
    finally:
        plt.close(fig)


def save_montage(
    images: list[np.ndarray],
    labels: list[str],
    output_path: str | Path,
    plane: str,
    aspect: float,
    columns: int = 5,
    dpi: int = 300,
) -> None:
    """Export numbered slices in a contact sheet."""

    if not images or len(images) != len(labels):
        raise ValueError("Invalid montage inputs.")

    if columns < 1:
        raise ValueError("Columns must be positive.")

    columns = min(columns, len(images))
    rows = int(np.ceil(len(images) / columns))

    fig, axes = plt.subplots(
        rows,
        columns,
        figsize=(3 * columns, 3 * rows),
        squeeze=False,
        layout="constrained",
    )

    try:
        for ax, image, label in zip(
            axes.flat,
            images,
            labels,
            strict=False,
        ):
            draw_panel(
                ax,
                image,
                label,
                plane,
                aspect,
            )

        for ax in list(axes.flat)[len(images) :]:
            ax.axis("off")

        path = Path(output_path)
        path.parent.mkdir(parents=True, exist_ok=True)

        fig.savefig(
            path,
            dpi=dpi,
            facecolor="white",
        )
    finally:
        plt.close(fig)
