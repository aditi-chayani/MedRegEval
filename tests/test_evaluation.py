"""End-to-end tests for evaluation and reporting."""

import json

import numpy as np
import pandas as pd
import pytest
import SimpleITK as sitk

from medregeval.evaluation import evaluate_batch, evaluate_case
from medregeval.io import write_image
from medregeval.reporting.export import export_results


def create_test_masks(tmp_path):
    array = np.zeros((10, 10, 10), dtype=np.uint8)
    array[2:8, 2:8, 2:8] = 1
    array[4:6, 4:6, 4:6] = 2

    image = sitk.GetImageFromArray(array)
    image.SetSpacing((0.8, 0.8, 1.5))

    fixed_path = tmp_path / "fixed.nii.gz"
    registered_path = tmp_path / "registered.nii.gz"

    write_image(image, fixed_path)
    write_image(image, registered_path)

    return fixed_path, registered_path


def test_single_case(tmp_path):
    fixed, registered = create_test_masks(tmp_path)

    results = evaluate_case(
        fixed,
        registered,
        labels={"organ": 1, "lesion": 2},
        case_id="test_001",
        method="identity",
    )

    assert len(results) == 2

    for row in results:
        assert row["status"] == "ok"
        assert row["dice"] == 1.0
        assert row["iou"] == 1.0
        assert row["hd95_mm"] == 0.0
        assert row["assd_mm"] == 0.0


def test_batch_and_export(tmp_path):
    fixed, registered = create_test_masks(tmp_path)

    manifest = pd.DataFrame(
        [
            {
                "case_id": "test_001",
                "method": "identity",
                "fixed_mask": fixed.name,
                "registered_mask": registered.name,
            }
        ]
    )

    manifest_path = tmp_path / "manifest.csv"
    manifest.to_csv(manifest_path, index=False)

    results, errors = evaluate_batch(
        manifest_path,
        labels={"organ": 1, "lesion": 2},
    )

    assert len(results) == 2
    assert errors.empty

    output = export_results(
        results,
        tmp_path / "results",
        errors=errors,
    )

    assert (output / "metrics_per_case.csv").exists()
    assert (output / "summary_by_method.csv").exists()
    assert (output / "summary_matched_cases.csv").exists()
    assert (output / "run_metadata.json").exists()


def test_empty_label_json_export(tmp_path):
    fixed, registered = create_test_masks(tmp_path)

    results = evaluate_case(
        fixed,
        registered,
        labels={"missing": 99},
    )

    assert results[0]["status"] == "both_empty"
    assert np.isnan(results[0]["dice"])

    output = export_results(
        pd.DataFrame(results),
        tmp_path / "empty_results",
    )

    with (output / "metrics_per_case.json").open() as file:
        records = json.load(file)

    assert records[0]["dice"] is None


def test_duplicate_manifest_rows(tmp_path):
    row = {
        "case_id": "test_001",
        "method": "identity",
        "fixed_mask": "fixed.nii.gz",
        "registered_mask": "registered.nii.gz",
    }

    path = tmp_path / "manifest.csv"
    pd.DataFrame([row, row]).to_csv(path, index=False)

    with pytest.raises(ValueError, match="Duplicate"):
        evaluate_batch(path, labels={"organ": 1})
