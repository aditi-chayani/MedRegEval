import numpy as np
import pandas as pd

from medregeval.comparison.significance import (
    holm_correction,
    rank_biserial,
    run_friedman_tests,
    run_pairwise_tests,
)


def test_holm_correction():
    result = holm_correction([0.01, 0.04, 0.03])

    np.testing.assert_allclose(
        result,
        [0.03, 0.06, 0.06],
    )


def test_holm_preserves_nan():
    result = holm_correction([0.01, np.nan, 0.04])

    assert np.isnan(result[1])


def test_rank_biserial_positive():
    assert rank_biserial([1, 2, 3]) == 1


def test_rank_biserial_negative():
    assert rank_biserial([-1, -2, -3]) == -1


def test_rank_biserial_ties():
    assert rank_biserial([0, 0, 0]) == 0


def create_data():
    rows = []

    for index in range(12):
        for method in ["a", "b", "c"]:
            rows.append(
                {
                    "case_id": str(index),
                    "method": method,
                    "label": "kidney",
                    "dice": 0.8,
                    "iou": 0.67,
                    "hd95_mm": 5.0,
                    "assd_mm": 2.0,
                }
            )

    return pd.DataFrame(rows)


def test_identical_methods():
    result = run_pairwise_tests(
        create_data(),
        ["a", "b"],
    )

    assert result["p_value"].eq(1).all()

    assert not result["significant"].any()


def test_friedman_all_tied():
    result = run_friedman_tests(
        create_data(),
        ["a", "b", "c"],
    )

    assert result["p_value"].eq(1).all()


def test_insufficient_cases():
    result = run_pairwise_tests(
        create_data(),
        ["a", "b"],
        minimum_cases=100,
    )

    assert result["p_value"].isna().all()
