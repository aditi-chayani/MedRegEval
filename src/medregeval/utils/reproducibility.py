import hashlib
import json
import platform
import subprocess
import sys
from datetime import UTC, datetime
from importlib.metadata import (
    PackageNotFoundError,
    version,
)
from pathlib import Path


def file_sha256(
    path: str | Path,
    chunk_size: int = 1024 * 1024,
) -> str:
    """Calculate a file fingerprint using SHA-256."""

    if chunk_size < 1:
        raise ValueError("Chunk size must be positive.")

    digest = hashlib.sha256()

    with Path(path).open("rb") as file:
        while chunk := file.read(chunk_size):
            digest.update(chunk)

    return digest.hexdigest()


def configuration_sha256(
    config: dict,
) -> str:
    """Hash a normalized configuration."""

    normalized = json.dumps(
        config,
        sort_keys=True,
        separators=(",", ":"),
        allow_nan=False,
    )

    return hashlib.sha256(normalized.encode("utf-8")).hexdigest()


def dependency_versions() -> dict:
    """Collect installed dependency versions."""

    packages = [
        "medregeval",
        "numpy",
        "scipy",
        "SimpleITK",
        "nibabel",
        "pandas",
        "matplotlib",
        "scikit-image",
        "pydantic",
        "typer",
        "pyvista",
        "vtk",
        "jinja2",
        "pillow",
    ]

    versions = {}

    for package in packages:
        try:
            versions[package] = version(package)

        except PackageNotFoundError:
            versions[package] = None

    return versions


def git_commit(
    repository: str | Path,
) -> str | None:
    """Return the Git revision when available."""

    repository = Path(repository)

    if not (repository / ".git").exists():
        return None

    try:
        result = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            cwd=repository,
            capture_output=True,
            text=True,
            check=True,
            timeout=5,
        )

        return result.stdout.strip()

    except (
        OSError,
        subprocess.SubprocessError,
    ):
        return None


def environment_metadata() -> dict:
    """Collect software environment metadata."""

    repository = Path(__file__).resolve().parents[3]

    return {
        "timestamp_utc": datetime.now(UTC).isoformat(),
        "python_version": sys.version,
        "operating_system": platform.system(),
        "platform_release": platform.release(),
        "architecture": platform.machine(),
        "git_commit": git_commit(repository),
        "dependencies": dependency_versions(),
    }


def save_json(
    data: dict,
    path: str | Path,
) -> Path:
    """Write JSON metadata to disk."""

    path = Path(path)

    path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    temporary = path.with_suffix(path.suffix + ".tmp")

    temporary.write_text(
        json.dumps(
            data,
            indent=2,
            allow_nan=False,
        ),
        encoding="utf-8",
    )

    temporary.replace(path)

    return path
