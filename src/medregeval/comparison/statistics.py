import numpy as np
import pandas as pd

from .validation import (
    METRIC_DIRECTIONS,
    matched_metric_table,
)


def bootstrap_mean_ci(
    values,
    confidence: float = 0.95,
    n_resamples: int = 2000,
    seed: int = 42,
) -> tuple[float, float]:
    """Calculate a percentile bootstrap CI for the mean."""

    values = np.asarray(values, dtype=float)
    values = values[np.isfinite(values)]

    if not 0 < confidence < 1:
        raise ValueError("Invalid confidence level.")

    if n_resamples < 1:
        raise ValueError("Invalid bootstrap sample count.")

    if len(values) < 2:
        return np.nan, np.nan

    rng = np.random.default_rng(seed)

    means = np.empty(n_resamples)

    for index in range(n_resamples):
        sample = rng.choice(
            values,
            size=len(values),
            replace=True,
        )

        means[index] = sample.mean()

    alpha = 1 - confidence

    return (
        float(np.quantile(means, alpha / 2)),
        float(np.quantile(means, 1 - alpha / 2)),
    )


def describe_values(
    values,
    n_resamples: int = 2000,
    seed: int = 42,
) -> dict:
    """Calculate descriptive statistics for valid values."""

    values = np.asarray(values, dtype=float)
    values = values[np.isfinite(values)]

    if len(values) == 0:
        return {
            "n": 0,
            "mean": np.nan,
            "std": np.nan,
            "median": np.nan,
            "q25": np.nan,
            "q75": np.nan,
            "iqr": np.nan,
            "minimum": np.nan,
            "maximum": np.nan,
            "ci95_lower": np.nan,
            "ci95_upper": np.nan,
        }

    q25, q75 = np.quantile(
        values,
        [0.25, 0.75],
    )

    lower, upper = bootstrap_mean_ci(
        values,
        n_resamples=n_resamples,
        seed=seed,
    )

    return {
        "n": len(values),
        "mean": float(values.mean()),
        "std": (float(values.std(ddof=1)) if len(values) > 1 else np.nan),
        "median": float(np.median(values)),
        "q25": float(q25),
        "q75": float(q75),
        "iqr": float(q75 - q25),
        "minimum": float(values.min()),
        "maximum": float(values.max()),
        "ci95_lower": lower,
        "ci95_upper": upper,
    }


def summarize_methods(
    data: pd.DataFrame,
    methods: list[str],
    matched: bool = True,
    n_resamples: int = 2000,
    seed: int = 42,
) -> pd.DataFrame:
    """Summarize available or matched observations."""

    rows = []

    for label in sorted(data["label"].unique()):
        for metric in METRIC_DIRECTIONS:
            table = None

            if matched:
                table = matched_metric_table(
                    data,
                    label,
                    metric,
                    methods,
                )

            for method in methods:
                if matched:
                    values = table[method].to_numpy()
                else:
                    values = data.loc[
                        data["label"].eq(label) & data["method"].eq(method),
                        metric,
                    ].to_numpy()

                row = {
                    "label": label,
                    "metric": metric,
                    "method": method,
                    "cohort": ("matched" if matched else "available"),
                }

                row.update(
                    describe_values(
                        values,
                        n_resamples=n_resamples,
                        seed=seed,
                    )
                )

                rows.append(row)

    return pd.DataFrame(rows)


def baseline_improvements(
    data: pd.DataFrame,
    methods: list[str],
    baseline: str,
    n_resamples: int = 2000,
    seed: int = 42,
) -> pd.DataFrame:
    """Calculate paired improvements over a baseline."""

    if baseline not in methods:
        raise ValueError("Baseline is not in method list.")

    rows = []

    for label in sorted(data["label"].unique()):
        for metric, direction in METRIC_DIRECTIONS.items():
            table = matched_metric_table(
                data,
                label,
                metric,
                methods,
            )

            for method in methods:
                if method == baseline:
                    continue

                improvement = (table[method] - table[baseline]).to_numpy()

                if direction == "lower":
                    improvement = -improvement

                row = {
                    "label": label,
                    "metric": metric,
                    "baseline": baseline,
                    "method": method,
                }

                row.update(
                    describe_values(
                        improvement,
                        n_resamples=n_resamples,
                        seed=seed,
                    )
                )

                rows.append(row)

    return pd.DataFrame(rows)
