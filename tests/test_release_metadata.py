"""Ensure release metadata remains internally consistent."""

import tomllib
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]


def test_citation_version_matches_package():
    with (ROOT / "pyproject.toml").open("rb") as handle:
        project = tomllib.load(handle)

    citation = yaml.safe_load((ROOT / "CITATION.cff").read_text(encoding="utf-8"))

    assert citation["version"] == project["project"]["version"]


def test_readme_has_research_disclaimer():
    readme = (ROOT / "README.md").read_text(encoding="utf-8").lower()

    assert "research use only" in readme


def test_readme_documents_evaluation_scope():
    readme = (ROOT / "README.md").read_text(encoding="utf-8").lower()

    assert "does not perform image registration" in readme
