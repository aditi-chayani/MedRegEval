"""Regression tests for consistent anatomical label definitions."""

from pathlib import Path

import numpy as np
import yaml

from medregeval.preprocessing.labels import (
    extract_label,
    normalize_label_values,
)

ROOT = Path(__file__).resolve().parents[1]


def read_config(filename):
    """Read a repository configuration."""
    path = ROOT / "configs" / filename

    with path.open(encoding="utf-8") as handle:
        return yaml.safe_load(handle)


def test_default_project_label_consistency():
    """Project evaluation and 3D visualization must agree."""
    evaluation = read_config("tumor_ablation.yaml")["labels"]
    workflow = read_config("workflow.yaml")["evaluation"]["labels"]
    visualization = read_config("visualization_3d.yaml")["labels"]

    assert set(evaluation) == set(workflow)
    assert set(evaluation) == set(visualization)

    for name in evaluation:
        expected = normalize_label_values(evaluation[name])

        assert normalize_label_values(workflow[name]) == expected
        assert normalize_label_values(visualization[name]) == expected


def test_distinct_anatomical_regions():
    """Single labels and combined labels must remain distinct."""
    labels = np.zeros((8, 8, 8), dtype=np.uint8)

    labels[1:7, 1:7, 1:7] = 1
    labels[3:5, 3:5, 3:5] = 2

    kidney = extract_label(labels, 1)
    tumor = extract_label(labels, 2)
    combined = extract_label(labels, [1, 2])

    assert not np.any(kidney & tumor)

    np.testing.assert_array_equal(
        combined,
        kidney | tumor,
    )

    assert combined.sum() == kidney.sum() + tumor.sum()


def test_visualization_roi_labels_are_valid():
    """The default ROI labels must use known foreground IDs."""
    config = read_config("visualization_2d.yaml")
    evaluation = read_config("tumor_ablation.yaml")["labels"]

    known_ids = set()

    for values in evaluation.values():
        known_ids.update(normalize_label_values(values))

    roi = config["sampling"]["roi_labels"]

    if roi is not None:
        assert set(normalize_label_values(roi)) <= known_ids
