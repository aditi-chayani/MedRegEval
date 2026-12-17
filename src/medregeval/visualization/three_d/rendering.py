from pathlib import Path

import pyvista as pv

from .camera import apply_camera

DEFAULT_FIXED_COLOR = "#159D91"
DEFAULT_REGISTERED_COLOR = "#F59E0B"


def add_anatomical_axes(plotter: pv.Plotter) -> None:
    """Display positive physical LPS coordinate axes."""

    plotter.add_axes(
        xlabel="L",
        ylabel="P",
        zlabel="S",
        line_width=2,
    )


def render_overlay(
    fixed_meshes: dict,
    registered_meshes: dict,
    camera: dict,
    output_path: str | Path,
    window_size: tuple[int, int] = (1920, 1080),
    styles: dict | None = None,
    title: str = "",
    interactive: bool = False,
) -> Path:
    """Render fixed and registered anatomical surfaces."""

    styles = styles or {}

    plotter = pv.Plotter(
        off_screen=not interactive,
        window_size=window_size,
    )

    try:
        plotter.set_background("white")

        plotter.enable_anti_aliasing("ssaa")

        legend = []

        for name, mesh in fixed_meshes.items():
            if mesh is None:
                continue

            style = styles.get(name, {})

            color = style.get(
                "fixed_color",
                DEFAULT_FIXED_COLOR,
            )

            opacity = style.get("fixed_opacity", 0.30)

            plotter.add_mesh(
                mesh,
                color=color,
                opacity=opacity,
                smooth_shading=True,
                reset_camera=False,
            )

            legend.append([f"Fixed: {name}", color])

        for name, mesh in registered_meshes.items():
            if mesh is None:
                continue

            style = styles.get(name, {})

            color = style.get(
                "registered_color",
                DEFAULT_REGISTERED_COLOR,
            )

            opacity = style.get(
                "registered_opacity",
                0.60,
            )

            plotter.add_mesh(
                mesh,
                color=color,
                opacity=opacity,
                smooth_shading=True,
                reset_camera=False,
            )

            legend.append([f"Registered: {name}", color])

        if not legend:
            raise ValueError("No surfaces to render.")

        if title:
            plotter.add_text(
                title,
                position="upper_left",
                font_size=12,
                color="black",
            )

        plotter.add_legend(
            legend,
            bcolor="white",
            border=True,
            size=(0.25, 0.20),
            loc="lower right",
        )

        add_anatomical_axes(plotter)

        plotter.enable_depth_peeling()

        apply_camera(plotter, camera)

        path = Path(output_path)

        path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        if interactive:
            plotter.show(
                screenshot=str(path),
                auto_close=False,
            )
        else:
            plotter.show(
                screenshot=str(path),
                auto_close=False,
                interactive=False,
            )

        return path

    finally:
        plotter.close()


def render_distance_map(
    mesh: pv.PolyData,
    camera: dict,
    output_path: str | Path,
    window_size: tuple[int, int] = (1920, 1080),
    maximum_distance: float = 10.0,
    title: str = "",
) -> Path:
    """Render an unsigned surface-distance map."""

    if maximum_distance <= 0:
        raise ValueError("Invalid maximum distance.")

    if "distance_mm" not in mesh.point_data:
        raise ValueError("Mesh has no distance map.")

    plotter = pv.Plotter(
        off_screen=True,
        window_size=window_size,
    )

    try:
        plotter.set_background("white")

        plotter.enable_anti_aliasing("ssaa")

        plotter.add_mesh(
            mesh,
            scalars="distance_mm",
            cmap="viridis",
            clim=(0, maximum_distance),
            smooth_shading=True,
            reset_camera=False,
            scalar_bar_args={
                "title": "Surface distance (mm)",
                "vertical": True,
                "color": "black",
                "n_labels": 5,
                "position_x": 0.86,
                "position_y": 0.15,
                "height": 0.65,
                "width": 0.08,
            },
        )

        if title:
            plotter.add_text(
                title,
                position="upper_left",
                font_size=12,
                color="black",
            )

        add_anatomical_axes(plotter)

        apply_camera(plotter, camera)

        path = Path(output_path)

        path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        plotter.show(
            screenshot=str(path),
            auto_close=False,
            interactive=False,
        )

        return path

    finally:
        plotter.close()
