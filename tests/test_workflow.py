import json

import numpy as np
import pandas as pd
import pytest
import SimpleITK as sitk
import yaml

from medregeval.workflow import run_workflow


def create_test_inputs(tmp_path):
    array = np.zeros(
        (16, 16, 16),
        dtype=np.uint8,
    )

    array[4:12, 4:12, 4:12] = 1

    fixed = tmp_path / "fixed.nii.gz"

    registered = tmp_path / "registered.nii.gz"

    sitk.WriteImage(
        sitk.GetImageFromArray(array),
        str(fixed),
    )

    sitk.WriteImage(
        sitk.GetImageFromArray(array),
        str(registered),
    )

    manifest = tmp_path / "manifest.csv"

    pd.DataFrame(
        [
            {
                "case_id": "001",
                "method": method,
                "fixed_mask": str(fixed),
                "registered_mask": str(registered),
            }
            for method in ["a", "b"]
        ]
    ).to_csv(
        manifest,
        index=False,
    )

    config = tmp_path / "workflow.yaml"

    config.write_text(
        yaml.safe_dump(
            {
                "title": "Integration test",
                "evaluation": {"labels": {"organ": 1}},
                "comparison": {
                    "methods": ["a", "b"],
                    "baseline": "a",
                    "statistics": {"bootstrap_resamples": 10},
                    "plots": {"enabled": False},
                },
            }
        ),
        encoding="utf-8",
    )

    return manifest, config


def test_complete_workflow(tmp_path):
    pytest.importorskip("jinja2")
    pytest.importorskip("tabulate")

    manifest, config = create_test_inputs(tmp_path)

    output = run_workflow(
        manifest,
        config,
        tmp_path / "results",
    )

    metadata = json.loads(
        (output / "workflow_metadata.json").read_text(encoding="utf-8")
    )

    assert metadata["status"] == "completed"

    assert metadata["evaluation_rows"] == 2

    metrics = pd.read_csv(output / "evaluation" / "metrics_per_case.csv")

    assert metrics["dice"].eq(1).all()

    assert metrics["hd95_mm"].eq(0).all()

    assert (output / "comparison" / "research_report.html").exists()


def test_existing_output_rejected(tmp_path):
    manifest, config = create_test_inputs(tmp_path)

    output = tmp_path / "results"

    output.mkdir()

    (output / "existing.txt").write_text("Do not overwrite.")

    with pytest.raises(FileExistsError):
        run_workflow(
            manifest,
            config,
            output,
        )
