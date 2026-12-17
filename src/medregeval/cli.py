"""Command-line interface for MedRegEval."""

import typer

from medregeval import __version__

app = typer.Typer(
    name="medregeval",
    help=(
        "Standardized medical image registration evaluation and visualization toolkit."
    ),
    no_args_is_help=True,
)


@app.command()
def version() -> None:
    """Display the installed MedRegEval version."""
    typer.echo(f"MedRegEval v{__version__}")


@app.command()
def info() -> None:
    """Display information about the toolkit."""
    typer.echo("MedRegEval")
    typer.echo("-" * 40)
    typer.echo(f"Version: {__version__}")
    typer.echo("Status: Initial development")
    typer.echo("Purpose: Medical image registration evaluation")
    typer.echo("Planned features:")
    typer.echo("  - Quantitative evaluation metrics")
    typer.echo("  - Single-case and batch evaluation")
    typer.echo("  - Standardized 2D slice visualization")
    typer.echo("  - Reproducible 3D rendering")


if __name__ == "__main__":
    app()
