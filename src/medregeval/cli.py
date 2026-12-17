"""Command-line interface for MedRegEval."""

from pathlib import Path

import pandas as pd
import typer
import yaml

from medregeval import __version__
from medregeval.evaluation import evaluate_batch, evaluate_case
from medregeval.reporting.export import export_results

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


if __name__ == "__main__":
    app()
