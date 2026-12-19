"""Command-line interface for MedRegEval."""

import json
from pathlib import Path
from typing import Annotated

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
    typer.echo("  - Multi-method matched-case comparison")
    typer.echo("  - Descriptive statistical analysis")
    typer.echo("  - Bootstrap confidence intervals")
    typer.echo("  - Friedman and Wilcoxon tests")
    typer.echo("  - Holm multiple-testing correction")
    typer.echo("  - Metric-specific method rankings")
    typer.echo("  - Baseline improvement analysis")
    typer.echo("  - Publication-quality statistical figures")
    typer.echo("  - Standardized 2D and 3D comparison montages")
    typer.echo("  - Automated HTML and Markdown reports")
    typer.echo("  - Validated workflow configurations")
    typer.echo("  - Integrated evaluation workflows")
    typer.echo("  - Installation diagnostics")
    typer.echo("  - Reproducibility metadata")
    typer.echo("  - Input file fingerprinting")
    typer.echo("  - Performance benchmarking")
    typer.echo("  - Technical documentation and API reference")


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


@app.command("compare")
def compare(
    metrics: Annotated[
        Path,
        typer.Option(help="Per-case metrics CSV."),
    ],
    config: Annotated[
        Path,
        typer.Option(help="Comparison YAML configuration."),
    ],
    output: Annotated[
        Path,
        typer.Option(help="Report output directory."),
    ],
) -> None:
    """Compare registration methods and generate reports."""

    try:
        from medregeval.comparison.pipeline import (
            compare_methods,
        )
    except ImportError as error:
        typer.echo(
            'Install reporting dependencies: python -m pip install -e ".[reporting]"',
            err=True,
        )

        raise typer.Exit(code=1) from error

    try:
        with config.open(encoding="utf-8") as file:
            settings = yaml.safe_load(file)

        if not isinstance(settings, dict):
            raise ValueError("Invalid comparison configuration.")

        result = compare_methods(
            metrics_path=metrics,
            output_directory=output,
            config=settings,
        )

        typer.echo("Method comparison completed successfully.")

        typer.echo(f"Results saved to: {result}")

        typer.echo(f"Research report: {result / 'research_report.html'}")

    except Exception as error:
        typer.echo(
            f"Error: {error}",
            err=True,
        )

        raise typer.Exit(code=1) from error


@app.command("compare-views")
def compare_views(
    manifest: Annotated[
        Path,
        typer.Option(),
    ],
    case_id: Annotated[
        str,
        typer.Option(),
    ],
    visual_type: Annotated[
        str,
        typer.Option(),
    ],
    methods: Annotated[
        str,
        typer.Option(help="Comma-separated method names."),
    ],
    views: Annotated[
        str,
        typer.Option(help="Comma-separated view IDs."),
    ],
    output: Annotated[
        Path,
        typer.Option(),
    ],
) -> None:
    """Assemble standardized multi-method figures."""

    try:
        from medregeval.visualization.comparison.montages import (
            create_comparison_montage,
            load_visual_manifest,
        )

        if visual_type not in {"2d", "3d"}:
            raise ValueError("Visual type must be 2d or 3d.")

        method_list = [value.strip() for value in methods.split(",") if value.strip()]

        view_list = [value.strip() for value in views.split(",") if value.strip()]

        if len(method_list) != len(set(method_list)):
            raise ValueError("Duplicate methods.")

        if len(view_list) != len(set(view_list)):
            raise ValueError("Duplicate views.")

        for extension in [".png", ".pdf", ".svg"]:
            if output.with_suffix(extension).exists():
                raise FileExistsError("Montage output already exists.")

        data = load_visual_manifest(manifest)

        paths = create_comparison_montage(
            manifest=data,
            case_id=case_id,
            visual_type=visual_type,
            methods=method_list,
            view_ids=view_list,
            output=output,
        )

        for path in paths:
            typer.echo(f"Saved: {path}")

    except Exception as error:
        typer.echo(
            f"Error: {error}",
            err=True,
        )

        raise typer.Exit(code=1) from error


@app.command("doctor")
def doctor(
    json_output: Annotated[
        Path | None,
        typer.Option(help="Optional diagnostics JSON file."),
    ] = None,
) -> None:
    """Check the MedRegEval installation."""

    from medregeval.utils.diagnostics import (
        run_diagnostics,
    )

    result = run_diagnostics()

    typer.echo("MedRegEval System Diagnostics")
    typer.echo("=" * 40)

    typer.echo(f"Python: {result['python_version']}")

    typer.echo(f"OS: {result['operating_system']}")

    typer.echo("\nCore dependencies:")

    for item in result["core_dependencies"]:
        typer.echo(
            f"  {item['name']:<20} {item['status']:<15} {item['version'] or '-'}"
        )

    typer.echo("\nOptional dependencies:")

    for item in result["optional_dependencies"]:
        typer.echo(
            f"  {item['name']:<20} {item['status']:<15} {item['version'] or '-'}"
        )

    if json_output is not None:
        json_output.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        json_output.write_text(
            json.dumps(result, indent=2),
            encoding="utf-8",
        )

    if not result["healthy"]:
        typer.echo(
            "\nCore installation has problems.",
            err=True,
        )

        raise typer.Exit(code=1)

    typer.echo("\nCore installation is healthy.")


@app.command("run")
def run(
    manifest: Annotated[
        Path,
        typer.Option(help="Evaluation dataset manifest."),
    ],
    config: Annotated[
        Path,
        typer.Option(help="Validated workflow configuration."),
    ],
    output: Annotated[
        Path,
        typer.Option(help="Experiment output directory."),
    ],
) -> None:
    """Run an integrated research evaluation."""

    from medregeval.workflow import (
        run_workflow,
    )

    try:
        result = run_workflow(
            manifest_path=manifest,
            config_path=config,
            output_directory=output,
        )

        metadata = json.loads(
            (result / "workflow_metadata.json").read_text(encoding="utf-8")
        )

        typer.echo(f"Workflow status: {metadata['status']}")

        typer.echo(f"Results saved to: {result}")

        if metadata["status"] != "completed":
            raise typer.Exit(code=1)

    except typer.Exit:
        raise

    except Exception as error:
        typer.echo(
            f"Workflow failed: {error}",
            err=True,
        )

        raise typer.Exit(code=1) from error


@app.command("validate-config")
def validate_config(
    config: Annotated[
        Path,
        typer.Option(),
    ],
) -> None:
    """Validate an integrated workflow configuration."""

    from medregeval.configuration import (
        load_workflow_config,
    )

    try:
        settings = load_workflow_config(config)

        typer.echo("Configuration is valid.")

        typer.echo(settings.model_dump_json(indent=2))

    except Exception as error:
        typer.echo(
            f"Invalid configuration: {error}",
            err=True,
        )

        raise typer.Exit(code=1) from error


if __name__ == "__main__":
    app()
