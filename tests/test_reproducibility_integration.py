"""End-to-end numerical reproducibility tests."""

import json

import numpy as np
import pandas as pd
import pytest
import SimpleITK as sitk
import yaml

from medregeval.workflow.runner import run_workflow


def create_synthetic_study(directory):
    """Create a small deterministic multi-method study."""
    directory.mkdir(parents=True, exist_ok=True)

    rows = []

    methods = ["identity", "shifted"]

    for index in range(3):
        fixed_array = np.zeros(
            (16, 16, 16),
            dtype=np.uint8,
        )

        fixed_array[
            3:10,
            3:10,
            3:10,
        ] = 1

        fixed = sitk.GetImageFromArray(fixed_array)
        fixed.SetSpacing((0.8, 0.8, 2.0))

        fixed_path = directory / f"fixed_{index}.nii.gz"

        sitk.WriteImage(fixed, str(fixed_path))

        for method in methods:
            if method == "identity":
                registered_array = fixed_array.copy()

            else:
                registered_array = np.roll(
                    fixed_array,
                    shift=index + 1,
                    axis=0,
                )

            registered = sitk.GetImageFromArray(registered_array)

            registered.CopyInformation(fixed)

            registered_path = directory / f"{method}_{index}.nii.gz"

            sitk.WriteImage(
                registered,
                str(registered_path),
            )

            rows.append(
                {
                    "case_id": f"case_{index:03d}",
                    "method": method,
                    "fixed_mask": fixed_path.name,
                    "registered_mask": registered_path.name,
                }
            )

    manifest_path = directory / "manifest.csv"

    pd.DataFrame(rows).to_csv(
        manifest_path,
        index=False,
    )

    config = {
        "schema_version": "1.0",
        "title": "Synthetic reproducibility study",
        "evaluation": {
            "labels": {"organ": 1},
            "geometry": {
                "mismatch_policy": "error",
            },
            "continue_on_error": False,
        },
        "comparison": {
            "enabled": True,
            "methods": methods,
            "baseline": "identity",
            "ranking_statistic": "mean",
            "statistics": {
                "alpha": 0.05,
                "minimum_cases": 10,
                "bootstrap_resamples": 100,
                "seed": 42,
            },
            "plots": {
                "enabled": False,
            },
        },
        "visualization": {
            "enabled": False,
        },
    }

    config_path = directory / "workflow.yaml"

    config_path.write_text(
        yaml.safe_dump(config),
        encoding="utf-8",
    )

    return manifest_path, config_path


def test_complete_workflow_reproducibility(tmp_path):
    pytest.importorskip("jinja2")
    pytest.importorskip("tabulate")

    manifest, config = create_synthetic_study(tmp_path / "inputs")

    first = run_workflow(
        manifest,
        config,
        tmp_path / "run_a",
    )

    second = run_workflow(
        manifest,
        config,
        tmp_path / "run_b",
    )

    first_metrics = pd.read_csv(first / "evaluation" / "metrics_per_case.csv")

    second_metrics = pd.read_csv(second / "evaluation" / "metrics_per_case.csv")

    pd.testing.assert_frame_equal(
        first_metrics,
        second_metrics,
    )

    assert len(first_metrics) == 6

    identity = first_metrics.loc[first_metrics["method"].eq("identity")]

    assert identity["dice"].eq(1.0).all()
    assert identity["iou"].eq(1.0).all()
    assert identity["hd95_mm"].eq(0.0).all()
    assert identity["assd_mm"].eq(0.0).all()

    first_tables = sorted((first / "comparison" / "tables").glob("*.csv"))

    assert first_tables

    for path in first_tables:
        other = second / "comparison" / "tables" / path.name

        pd.testing.assert_frame_equal(
            pd.read_csv(path),
            pd.read_csv(other),
        )

    first_metadata = json.loads(
        (first / "workflow_metadata.json").read_text(encoding="utf-8")
    )

    second_metadata = json.loads(
        (second / "workflow_metadata.json").read_text(encoding="utf-8")
    )

    assert first_metadata["status"] == "completed"
    assert second_metadata["status"] == "completed"

    for key in [
        "manifest_sha256",
        "configuration_sha256",
        "evaluation_rows",
    ]:
        assert first_metadata[key] == second_metadata[key]

    assert (first / "comparison" / "research_report.html").is_file()


def test_missing_input_fails_workflow(tmp_path):
    manifest, config = create_synthetic_study(tmp_path / "inputs")

    data = pd.read_csv(manifest)

    data.loc[0, "registered_mask"] = "missing.nii.gz"

    data.to_csv(manifest, index=False)

    output = tmp_path / "failed_run"

    with pytest.raises(FileNotFoundError):
        run_workflow(
            manifest,
            config,
            output,
        )

    metadata = json.loads(
        (output / "workflow_metadata.json").read_text(encoding="utf-8")
    )

    assert metadata["status"] == "failed"


def test_existing_output_is_protected(tmp_path):
    manifest, config = create_synthetic_study(tmp_path / "inputs")

    output = tmp_path / "existing_output"

    output.mkdir()

    marker = output / "important.txt"

    marker.write_text(
        "Do not overwrite",
        encoding="utf-8",
    )

    with pytest.raises(FileExistsError):
        run_workflow(
            manifest,
            config,
            output,
        )

    assert marker.read_text(encoding="utf-8") == "Do not overwrite"
