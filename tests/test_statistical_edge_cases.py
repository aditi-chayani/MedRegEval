"""Scientific regression tests for statistical comparisons."""

import numpy as np
import pandas as pd
import pytest

from medregeval.comparison.significance import (
    holm_correction,
    rank_biserial,
    run_friedman_tests,
    run_pairwise_tests,
)
from medregeval.comparison.statistics import (
    baseline_improvements,
    bootstrap_mean_ci,
    describe_values,
)
from medregeval.comparison.validation import (
    matched_metric_table,
    validate_metrics,
)


def make_metrics(n_cases=12, tied=False):
    """Generate deterministic paired synthetic observations."""
    rows = []

    methods = ["affine", "bspline", "deep"]

    for index in range(n_cases):
        for method_index, method in enumerate(methods):
            improvement = 0.0 if tied else method_index * 0.1

            dice = 0.55 + index * 0.005 + improvement

            rows.append(
                {
                    "case_id": f"case_{index:03d}",
                    "method": method,
                    "label": "organ",
                    "dice": dice,
                    "iou": dice / (2 - dice),
                    "hd95_mm": (10.0 + index * 0.1 - improvement * 10),
                    "assd_mm": (5.0 + index * 0.05 - improvement * 5),
                }
            )

    return pd.DataFrame(rows)


def test_holm_known_values():
    p_values = [0.01, 0.04, 0.03]

    expected = [0.03, 0.06, 0.06]

    np.testing.assert_allclose(
        holm_correction(p_values),
        expected,
    )


def test_holm_preserves_missing_values():
    p_values = [0.01, np.nan, 0.04]

    expected = [0.02, np.nan, 0.04]

    np.testing.assert_allclose(
        holm_correction(p_values),
        expected,
        equal_nan=True,
    )


@pytest.mark.parametrize(
    "values",
    [[-0.1, 0.5], [0.5, 1.1]],
)
def test_holm_rejects_invalid_probabilities(values):
    with pytest.raises(ValueError):
        holm_correction(values)


def test_rank_biserial_positive():
    assert rank_biserial([1, 2, 3, 4]) == pytest.approx(1.0)


def test_rank_biserial_negative():
    assert rank_biserial([-1, -2, -3, -4]) == pytest.approx(-1.0)


def test_rank_biserial_balanced():
    assert rank_biserial([-1, 1, -2, 2]) == pytest.approx(0.0)


def test_rank_biserial_all_zero():
    assert rank_biserial([0, 0, 0]) == pytest.approx(0.0)


def test_bootstrap_reproducibility():
    values = [1, 2, 3, 4, 5]

    first = bootstrap_mean_ci(
        values,
        n_resamples=500,
        seed=42,
    )

    second = bootstrap_mean_ci(
        values,
        n_resamples=500,
        seed=42,
    )

    assert first == second


def test_bootstrap_constant_values():
    lower, upper = bootstrap_mean_ci(
        [3, 3, 3, 3],
        n_resamples=100,
    )

    assert lower == pytest.approx(3.0)
    assert upper == pytest.approx(3.0)


def test_bootstrap_single_observation():
    lower, upper = bootstrap_mean_ci([1])

    assert np.isnan(lower)
    assert np.isnan(upper)


def test_descriptive_statistics_known_values():
    result = describe_values(
        [1, 2, 3, 4, 5],
        n_resamples=100,
    )

    assert result["n"] == 5
    assert result["mean"] == pytest.approx(3.0)
    assert result["median"] == pytest.approx(3.0)

    assert result["std"] == pytest.approx(np.sqrt(2.5))

    assert result["q25"] == pytest.approx(2.0)
    assert result["q75"] == pytest.approx(4.0)


def test_matched_cases_exclude_missing_method():
    data = make_metrics()

    data = data.loc[~(data["case_id"].eq("case_000") & data["method"].eq("deep"))]

    table = matched_metric_table(
        data,
        label="organ",
        metric="dice",
        methods=["affine", "bspline", "deep"],
    )

    assert len(table) == 11
    assert "case_000" not in table.index


def test_matched_cases_exclude_undefined_metric():
    data = make_metrics()

    data.loc[
        data["case_id"].eq("case_001") & data["method"].eq("deep"),
        "hd95_mm",
    ] = np.nan

    table = matched_metric_table(
        data,
        label="organ",
        metric="hd95_mm",
        methods=["affine", "bspline", "deep"],
    )

    assert len(table) == 11
    assert "case_001" not in table.index


def test_pairwise_all_tied():
    data = make_metrics(tied=True)

    results = run_pairwise_tests(
        data,
        methods=["affine", "bspline", "deep"],
        minimum_cases=10,
    )

    assert results["status"].eq("all_tied").all()
    assert results["p_value"].eq(1.0).all()
    assert not results["significant"].any()


def test_friedman_all_tied():
    data = make_metrics(tied=True)

    results = run_friedman_tests(
        data,
        methods=["affine", "bspline", "deep"],
        minimum_cases=10,
    )

    assert results["status"].eq("all_tied").all()
    assert results["p_value"].eq(1.0).all()


def test_insufficient_cases():
    data = make_metrics(n_cases=3)

    methods = ["affine", "bspline", "deep"]

    friedman = run_friedman_tests(
        data,
        methods=methods,
        minimum_cases=10,
    )

    pairwise = run_pairwise_tests(
        data,
        methods=methods,
        minimum_cases=10,
    )

    assert friedman["status"].eq("insufficient_data").all()

    assert pairwise["status"].eq("insufficient_data").all()

    assert friedman["p_value"].isna().all()
    assert pairwise["p_value"].isna().all()


def test_friedman_detects_systematic_difference():
    data = make_metrics()

    results = run_friedman_tests(
        data,
        methods=["affine", "bspline", "deep"],
        minimum_cases=10,
    )

    assert results["status"].eq("ok").all()
    assert results["p_value"].lt(0.05).all()


def test_baseline_improvement_direction():
    data = make_metrics()

    results = baseline_improvements(
        data,
        methods=["affine", "bspline", "deep"],
        baseline="affine",
        n_resamples=100,
    )

    assert results["mean"].gt(0).all()


def test_pairwise_improvement_direction():
    data = make_metrics()

    results = run_pairwise_tests(
        data,
        methods=["affine", "bspline", "deep"],
        minimum_cases=10,
    )

    assert results["mean_improvement_b"].gt(0).all()
    assert results["rank_biserial_b"].gt(0).all()


def test_duplicate_metrics_rejected():
    data = make_metrics()

    duplicate = pd.concat(
        [data, data.iloc[[0]]],
        ignore_index=True,
    )

    with pytest.raises(
        ValueError,
        match="Duplicate",
    ):
        validate_metrics(duplicate)


@pytest.mark.parametrize(
    ("metric", "value"),
    [
        ("dice", 1.1),
        ("iou", -0.1),
        ("hd95_mm", -1.0),
        ("assd_mm", np.inf),
    ],
)
def test_invalid_metric_values_rejected(metric, value):
    data = make_metrics()

    data.loc[0, metric] = value

    with pytest.raises(ValueError):
        validate_metrics(data)
