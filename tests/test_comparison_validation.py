import numpy as np
import pandas as pd
import pytest

from medregeval.comparison.validation import (
    matched_metric_table,
    validate_metrics,
)


def create_data():
    return pd.DataFrame(
        [
            ["001", "a", "kidney", 0.8, 0.67, 5, 2],
            ["001", "b", "kidney", 0.9, 0.82, 3, 1],
            ["002", "a", "kidney", 0.7, 0.54, 6, 3],
            ["002", "b", "kidney", 0.8, 0.67, 4, 2],
        ],
        columns=[
            "case_id",
            "method",
            "label",
            "dice",
            "iou",
            "hd95_mm",
            "assd_mm",
        ],
    )


def test_valid_data():
    data = validate_metrics(create_data())

    assert len(data) == 4


def test_duplicate_observations():
    data = create_data()

    data = pd.concat(
        [data, data.iloc[[0]]],
        ignore_index=True,
    )

    with pytest.raises(ValueError):
        validate_metrics(data)


def test_invalid_dice():
    data = create_data()

    data.loc[0, "dice"] = 1.5

    with pytest.raises(ValueError):
        validate_metrics(data)


def test_negative_distance():
    data = create_data()

    data.loc[0, "hd95_mm"] = -2

    with pytest.raises(ValueError):
        validate_metrics(data)


def test_missing_case():
    data = create_data().iloc[:3]

    table = matched_metric_table(
        data,
        "kidney",
        "dice",
        ["a", "b"],
    )

    assert len(table) == 1


def test_undefined_metric():
    data = create_data()

    data.loc[3, "hd95_mm"] = np.nan

    table = matched_metric_table(
        data,
        "kidney",
        "hd95_mm",
        ["a", "b"],
    )

    assert len(table) == 1


def test_zero_dice_is_valid():
    data = create_data()

    data.loc[3, "dice"] = 0.0

    table = matched_metric_table(
        data,
        "kidney",
        "dice",
        ["a", "b"],
    )

    assert len(table) == 2
