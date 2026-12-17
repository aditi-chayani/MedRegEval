"""Basic installation and command-line interface tests."""

from importlib.metadata import version

from typer.testing import CliRunner

import medregeval
from medregeval.cli import app

runner = CliRunner()


def test_package_import() -> None:
    """Verify that MedRegEval can be imported."""
    assert medregeval is not None


def test_package_version() -> None:
    """Verify that the version matches package metadata."""
    assert medregeval.__version__ == version("medregeval")


def test_cli_version() -> None:
    """Verify that the version command works."""
    result = runner.invoke(app, ["version"])

    assert result.exit_code == 0
    assert medregeval.__version__ in result.output


def test_cli_info() -> None:
    """Verify that the information command works."""
    result = runner.invoke(app, ["info"])

    assert result.exit_code == 0
    assert "MedRegEval" in result.output


def test_cli_help() -> None:
    """Verify that the help command works."""
    result = runner.invoke(app, ["--help"])

    assert result.exit_code == 0
    assert "version" in result.output
    assert "info" in result.output
