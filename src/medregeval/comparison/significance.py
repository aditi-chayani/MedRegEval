from itertools import combinations

import numpy as np
import pandas as pd
from scipy.stats import (
    friedmanchisquare,
    rankdata,
    wilcoxon,
)

from .validation import (
    METRIC_DIRECTIONS,
    matched_metric_table,
)


def holm_correction(p_values) -> np.ndarray:
    """Adjust p-values using the Holm procedure."""

    values = np.asarray(p_values, dtype=float)

    adjusted = np.full(values.shape, np.nan)

    valid_indices = np.flatnonzero(np.isfinite(values))

    if len(valid_indices) == 0:
        return adjusted

    valid = values[valid_indices]

    if np.any((valid < 0) | (valid > 1)):
        raise ValueError("Invalid p-values.")

    order = np.argsort(valid)

    sorted_values = valid[order]

    count = len(sorted_values)

    corrected = np.maximum.accumulate(sorted_values * np.arange(count, 0, -1))

    corrected = np.minimum(corrected, 1.0)

    adjusted[valid_indices[order]] = corrected

    return adjusted


def rank_biserial(differences) -> float:
    """Calculate matched-pairs rank-biserial correlation."""

    differences = np.asarray(
        differences,
        dtype=float,
    )

    differences = differences[np.isfinite(differences) & (differences != 0)]

    if len(differences) == 0:
        return 0.0

    ranks = rankdata(np.abs(differences))

    positive = ranks[differences > 0].sum()

    negative = ranks[differences < 0].sum()

    return float((positive - negative) / (positive + negative))


def run_friedman_tests(
    data: pd.DataFrame,
    methods: list[str],
    minimum_cases: int = 10,
) -> pd.DataFrame:
    """Run omnibus matched-method comparisons."""

    rows = []

    for label in sorted(data["label"].unique()):
        for metric in METRIC_DIRECTIONS:
            table = matched_metric_table(
                data,
                label,
                metric,
                methods,
            )

            n = len(table)

            row = {
                "label": label,
                "metric": metric,
                "n_matched": n,
                "n_methods": len(methods),
                "statistic": np.nan,
                "p_value": np.nan,
                "status": "insufficient_data",
            }

            if len(methods) >= 3 and n >= minimum_cases:
                values = table.to_numpy()

                if np.all(np.ptp(values, axis=1) == 0):
                    row.update(
                        {
                            "statistic": 0.0,
                            "p_value": 1.0,
                            "status": "all_tied",
                        }
                    )
                else:
                    result = friedmanchisquare(
                        *[table[method].to_numpy() for method in methods]
                    )

                    row.update(
                        {
                            "statistic": float(result.statistic),
                            "p_value": float(result.pvalue),
                            "status": "ok",
                        }
                    )

            rows.append(row)

    result = pd.DataFrame(rows)

    result["p_holm"] = holm_correction(result["p_value"])

    return result


def run_pairwise_tests(
    data: pd.DataFrame,
    methods: list[str],
    alpha: float = 0.05,
    minimum_cases: int = 10,
) -> pd.DataFrame:
    """Run paired Wilcoxon tests with Holm correction."""

    rows = []

    for label in sorted(data["label"].unique()):
        for metric, direction in METRIC_DIRECTIONS.items():
            table = matched_metric_table(
                data,
                label,
                metric,
                methods,
            )

            for first, second in combinations(methods, 2):
                differences = (table[second] - table[first]).to_numpy()

                if direction == "lower":
                    differences = -differences

                n = len(differences)

                row = {
                    "label": label,
                    "metric": metric,
                    "method_a": first,
                    "method_b": second,
                    "n_matched": n,
                    "mean_improvement_b": (float(differences.mean()) if n else np.nan),
                    "median_improvement_b": (
                        float(np.median(differences)) if n else np.nan
                    ),
                    "rank_biserial_b": (rank_biserial(differences) if n else np.nan),
                    "statistic": np.nan,
                    "p_value": np.nan,
                    "status": "insufficient_data",
                }

                if n >= minimum_cases:
                    if np.all(differences == 0):
                        row.update(
                            {
                                "statistic": 0.0,
                                "p_value": 1.0,
                                "status": "all_tied",
                            }
                        )
                    else:
                        result = wilcoxon(
                            differences,
                            alternative="two-sided",
                            zero_method="wilcox",
                            method="auto",
                        )

                        row.update(
                            {
                                "statistic": float(result.statistic),
                                "p_value": float(result.pvalue),
                                "status": "ok",
                            }
                        )

                rows.append(row)

    result = pd.DataFrame(rows)

    if result.empty:
        return result

    result["p_holm"] = holm_correction(result["p_value"])

    result["significant"] = result["p_holm"].notna() & result["p_holm"].lt(alpha)

    return result
