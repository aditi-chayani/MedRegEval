import importlib
import platform
import shutil
import sys
from importlib.metadata import (
    PackageNotFoundError,
    version,
)

CORE_DEPENDENCIES = {
    "numpy": "numpy",
    "scipy": "scipy",
    "SimpleITK": "SimpleITK",
    "nibabel": "nibabel",
    "pandas": "pandas",
    "matplotlib": "matplotlib",
    "scikit-image": "skimage",
    "PyYAML": "yaml",
    "pydantic": "pydantic",
    "pillow": "PIL",
    "typer": "typer",
}

OPTIONAL_DEPENDENCIES = {
    "pyvista": "pyvista",
    "vtk": "vtk",
    "jinja2": "jinja2",
    "tabulate": "tabulate",
    "mkdocs": "mkdocs",
}


def check_dependency(
    distribution: str,
    module: str,
) -> dict:
    """Check installation and importability."""

    try:
        installed_version = version(distribution)

    except PackageNotFoundError:
        return {
            "name": distribution,
            "status": "missing",
            "version": None,
        }

    try:
        importlib.import_module(module)

        status = "ok"
        error = None

    except Exception as exception:
        status = "import_failed"
        error = str(exception)

    return {
        "name": distribution,
        "status": status,
        "version": installed_version,
        "error": error,
    }


def run_diagnostics() -> dict:
    """Inspect the MedRegEval environment."""

    core = [
        check_dependency(name, module) for name, module in CORE_DEPENDENCIES.items()
    ]

    optional = [
        check_dependency(name, module) for name, module in OPTIONAL_DEPENDENCIES.items()
    ]

    python_supported = sys.version_info >= (3, 11)

    healthy = python_supported and all(item["status"] == "ok" for item in core)

    return {
        "python_version": platform.python_version(),
        "python_supported": python_supported,
        "operating_system": platform.system(),
        "architecture": platform.machine(),
        "git_available": shutil.which("git") is not None,
        "core_dependencies": core,
        "optional_dependencies": optional,
        "healthy": healthy,
    }
