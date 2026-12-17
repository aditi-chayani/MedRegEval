"""Command-line interface for MedRegEval."""

from pathlib import Path

import pandas as pd
import typer
import yaml

from medregeval import __version__
from medregeval.evaluation import evaluate_batch, evaluate_case
from medregeval.reporting.export import export_results
from medregeval.visualization.two_d import visualize_case

app = typer.Typer(
    name="medregeval",
    help="Medical image registration evaluation and visualization.",
    no_args_is_help=True,
)


def load_config(config_path: Path) -> dict:
    """Load and validate the evaluation configuration."""
    with config_path.open("r", encoding="utf-8") as file:
        config = yaml.safe_load(file)

    if not isinstance(config, dict):
        raise ValueError("Configuration must be a YAML mapping.")

    labels = config.get("labels")

    if not isinstance(labels, dict) or not labels:
        raise ValueError("Configuration must contain at least one label.")

    geometry = config.get("geometry", {})

    if not isinstance(geometry, dict):
        raise ValueError("Geometry configuration must be a mapping.")

    policy = geometry.get("mismatch_policy", "error")

    if policy not in {"error", "resample"}:
        raise ValueError("Invalid geometry mismatch policy.")

    return config


@app.command()
def version() -> None:
    """Display the installed MedRegEval version."""
    typer.echo(f"MedRegEval v{__version__}")


@app.command()
def info() -> None:
    """Display information about the toolkit."""
    typer.echo("MedRegEval")
    typer.echo(f"Version: {__version__}")
    typer.echo("Available evaluation features:")
    typer.echo("  - Dice and IoU")
    typer.echo("  - HD95 and ASSD")
    typer.echo("  - Multi-label evaluation")
    typer.echo("  - Single-case and batch evaluation")
    typer.echo("  - CSV and JSON reporting")
    typer.echo("Planned: Standardized 2D and 3D visualization")
    typer.echo("Available features:")
    typer.echo("  - Dice and IoU")
    typer.echo("  - HD95 and ASSD")
    typer.echo("  - Single-case and batch evaluation")
    typer.echo("  - Standardized 2D slice visualization")
    typer.echo("  - Reference-based slice sampling")
    typer.echo("  - Segmentation contour comparison")
    typer.echo("  - Checkerboard and image fusion")
    typer.echo("  - Reusable visualization plans")
    typer.echo("  - PNG and PDF figure exports")
    typer.echo("Planned features:")
    typer.echo("  - Standardized 3D visualization")
    typer.echo("  - Multi-method reporting")
    typer.echo("  - Physical-coordinate 3D surface meshes")
    typer.echo("  - Standardized anatomical camera views")
    typer.echo("  - Orthographic 3D rendering")
    typer.echo("  - Multi-label surface overlays")
    typer.echo("  - Surface-distance visualization")
    typer.echo("  - Reusable 3D camera plans")
    typer.echo("  - VTP and STL mesh exports")


@app.command()
def evaluate(
    fixed_mask: Path = typer.Option(
        ...,
        exists=True,
        dir_okay=False,
        help="Fixed reference segmentation.",
    ),
    registered_mask: Path = typer.Option(
        ...,
        exists=True,
        dir_okay=False,
        help="Registered segmentation.",
    ),
    config: Path = typer.Option(
        ...,
        exists=True,
        dir_okay=False,
        help="YAML evaluation configuration.",
    ),
    output: Path = typer.Option(
        ...,
        help="Output directory.",
    ),
    case_id: str = typer.Option("case_001"),
    method: str = typer.Option("unknown"),
    overwrite: bool = typer.Option(False),
) -> None:
    """Evaluate one registered segmentation."""

    try:
        settings = load_config(config)

        policy = settings.get("geometry", {}).get("mismatch_policy", "error")

        results = evaluate_case(
            fixed_mask_path=fixed_mask,
            registered_mask_path=registered_mask,
            labels=settings["labels"],
            case_id=case_id,
            method=method,
            mismatch_policy=policy,
        )

        dataframe = pd.DataFrame(results)

        output_path = export_results(
            results=dataframe,
            output_directory=output,
            settings={
                "labels": settings["labels"],
                "mismatch_policy": policy,
                "expected_methods": [method],
            },
            overwrite=overwrite,
        )

        columns = [
            "label",
            "status",
            "dice",
            "iou",
            "hd95_mm",
            "assd_mm",
        ]

        typer.echo(dataframe[columns].to_string(index=False))

        typer.echo(f"\nResults saved to: {output_path}")

    except Exception as exc:
        typer.echo(f"Evaluation failed: {exc}", err=True)
        raise typer.Exit(code=1) from exc


@app.command()
def batch(
    manifest: Path = typer.Option(
        ...,
        exists=True,
        dir_okay=False,
        help="CSV manifest of cases and methods.",
    ),
    config: Path = typer.Option(
        ...,
        exists=True,
        dir_okay=False,
        help="YAML evaluation configuration.",
    ),
    output: Path = typer.Option(...),
    continue_on_error: bool = typer.Option(False),
    overwrite: bool = typer.Option(False),
) -> None:
    """Evaluate multiple cases and registration methods."""

    try:
        settings = load_config(config)

        policy = settings.get("geometry", {}).get("mismatch_policy", "error")

        results, errors = evaluate_batch(
            manifest_path=manifest,
            labels=settings["labels"],
            mismatch_policy=policy,
            continue_on_error=continue_on_error,
        )

        expected_methods = sorted(
            pd.read_csv(
                manifest,
                dtype=str,
                keep_default_na=False,
            )["method"]
            .str.strip()
            .unique()
            .tolist()
        )

        output_path = export_results(
            results=results,
            errors=errors,
            output_directory=output,
            settings={
                "labels": settings["labels"],
                "mismatch_policy": policy,
                "expected_methods": expected_methods,
            },
            overwrite=overwrite,
        )

        typer.echo(f"Result rows: {len(results)}")
        typer.echo(f"Failed evaluations: {len(errors)}")
        typer.echo(f"Results saved to: {output_path}")

        if not errors.empty:
            raise typer.Exit(code=1)

    except typer.Exit:
        raise

    except Exception as exc:
        typer.echo(f"Batch evaluation failed: {exc}", err=True)
        raise typer.Exit(code=1) from exc


@app.command("visualize-2d")
def visualize_2d(
    fixed_image: Path = typer.Option(...),
    output: Path = typer.Option(...),
    config: Path = typer.Option(...),
    registered_image: Path | None = typer.Option(None),
    fixed_mask: Path | None = typer.Option(None),
    registered_mask: Path | None = typer.Option(None),
    case_id: str = typer.Option("case_001"),
    method: str = typer.Option("unknown"),
    plan: Path | None = typer.Option(None),
    plane: str | None = typer.Option(None),
    num_slices: int | None = typer.Option(None),
    strategy: str | None = typer.Option(None),
) -> None:
    """Generate standardized 2D medical image views."""

    try:
        with config.open(encoding="utf-8") as file:
            settings = yaml.safe_load(file)

        if not isinstance(settings, dict):
            raise ValueError("Invalid visualization config.")

        if plan is not None and any(
            value is not None for value in (plane, num_slices, strategy)
        ):
            raise ValueError(
                "Sampling overrides cannot be combined "
                "with an existing visualization plan."
            )

        if plane is not None:
            settings["planes"] = [plane.lower()]

        sampling = settings.setdefault("sampling", {})

        if num_slices is not None:
            sampling["num_slices"] = num_slices

        if strategy is not None:
            sampling["strategy"] = strategy

        result = visualize_case(
            fixed_image_path=fixed_image,
            registered_image_path=registered_image,
            fixed_mask_path=fixed_mask,
            registered_mask_path=registered_mask,
            output_directory=output,
            config=settings,
            case_id=case_id,
            method=method,
            plan_path=plan,
        )

        typer.echo("Visualization completed successfully.")
        typer.echo(f"Results saved to: {result}")

    except Exception as error:
        typer.echo(f"Error: {error}", err=True)
        raise typer.Exit(code=1) from error


@app.command("visualize-3d")
def visualize_3d(
    fixed_mask: Path = typer.Option(...),
    output: Path = typer.Option(...),
    config: Path = typer.Option(...),
    registered_mask: Path | None = typer.Option(None),
    case_id: str = typer.Option("case_001"),
    method: str = typer.Option("unknown"),
    plan: Path | None = typer.Option(None),
    view: str | None = typer.Option(None),
    interactive: bool = typer.Option(False),
) -> None:
    """Generate standardized 3D anatomical views."""

    try:
        from medregeval.visualization.three_d import (
            visualize_case_3d,
        )
    except ImportError as error:
        typer.echo(
            'Install 3D dependencies: python -m pip install -e ".[viz3d]"',
            err=True,
        )

        raise typer.Exit(code=1) from error

    try:
        with config.open(encoding="utf-8") as file:
            settings = yaml.safe_load(file)

        if not isinstance(settings, dict):
            raise ValueError("Invalid 3D configuration.")

        if view is not None:
            if plan is not None:
                raise ValueError("Cannot override a saved camera plan.")

            settings.setdefault("camera", {})["views"] = [view.lower()]

        result = visualize_case_3d(
            fixed_mask_path=fixed_mask,
            registered_mask_path=registered_mask,
            output_directory=output,
            config=settings,
            case_id=case_id,
            method=method,
            plan_path=plan,
            interactive=interactive,
        )

        typer.echo("3D visualization completed successfully.")

        typer.echo(f"Results saved to: {result}")

    except Exception as error:
        typer.echo(f"Error: {error}", err=True)

        raise typer.Exit(code=1) from error


if __name__ == "__main__":
    app()
