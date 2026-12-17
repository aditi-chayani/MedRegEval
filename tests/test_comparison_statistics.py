import numpy as np
import pytest

from medregeval.comparison.statistics import (
    bootstrap_mean_ci,
    describe_values,
)


def test_mean():
    result = describe_values(
        [1, 2, 3],
        n_resamples=100,
    )

    assert result["mean"] == 2


def test_sample_standard_deviation():
    result = describe_values(
        [1, 2, 3],
        n_resamples=100,
    )

    assert result["std"] == pytest.approx(1)


def test_median():
    result = describe_values(
        [1, 2, 100],
        n_resamples=100,
    )

    assert result["median"] == 2


def test_undefined_values_excluded():
    result = describe_values(
        [1, np.nan, 3],
        n_resamples=100,
    )

    assert result["n"] == 2

    assert result["mean"] == 2


def test_empty_values():
    result = describe_values([])

    assert result["n"] == 0

    assert np.isnan(result["mean"])


def test_bootstrap_reproducibility():
    first = bootstrap_mean_ci(
        [1, 2, 3, 4, 5],
        seed=42,
        n_resamples=100,
    )

    second = bootstrap_mean_ci(
        [1, 2, 3, 4, 5],
        seed=42,
        n_resamples=100,
    )

    assert first == second


def test_constant_bootstrap():
    lower, upper = bootstrap_mean_ci(
        [5, 5, 5, 5],
        n_resamples=100,
    )

    assert lower == 5

    assert upper == 5
