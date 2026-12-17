from pathlib import Path

import numpy as np
import pandas as pd

METRIC_DIRECTIONS = {
    "dice": "higher",
    "iou": "higher",
    "hd95_mm": "lower",
    "assd_mm": "lower",
}

REQUIRED_COLUMNS = {
    "case_id",
    "method",
    "label",
    "dice",
    "iou",
    "hd95_mm",
    "assd_mm",
}


def load_metrics(path: str | Path) -> pd.DataFrame:
    """Load and validate per-case evaluation metrics."""

    data = pd.read_csv(
        path,
        dtype={
            "case_id": str,
            "method": str,
            "label": str,
        },
    )

    return validate_metrics(data)


def validate_metrics(data: pd.DataFrame) -> pd.DataFrame:
    """Validate metric columns, identifiers and ranges."""

    data = data.copy()

    missing = REQUIRED_COLUMNS - set(data.columns)

    if missing:
        raise ValueError(f"Missing required columns: {sorted(missing)}")

    if data.empty:
        raise ValueError("Metrics table is empty.")

    identifiers = ["case_id", "method", "label"]

    for column in identifiers:
        if data[column].isna().any():
            raise ValueError(f"Missing identifiers in {column}.")

        data[column] = data[column].astype(str).str.strip()

        if data[column].eq("").any():
            raise ValueError(f"Empty identifiers in {column}.")

    if data.duplicated(identifiers).any():
        raise ValueError("Duplicate case-method-label combinations.")

    for metric in METRIC_DIRECTIONS:
        data[metric] = pd.to_numeric(
            data[metric],
            errors="raise",
        )

        values = data[metric].dropna()

        if not np.isfinite(values).all():
            raise ValueError(f"Infinite values in {metric}.")

        if (values < 0).any():
            raise ValueError(f"Negative values in {metric}.")

        if metric in {"dice", "iou"}:
            if (values > 1).any():
                raise ValueError(f"{metric} must be between 0 and 1.")

    return data


def matched_metric_table(
    data: pd.DataFrame,
    label: str,
    metric: str,
    methods: list[str],
) -> pd.DataFrame:
    """Return cases with valid values for every method."""

    if metric not in METRIC_DIRECTIONS:
        raise ValueError(f"Unsupported metric: {metric}")

    if not methods or len(methods) != len(set(methods)):
        raise ValueError("Invalid method list.")

    subset = data.loc[data["label"].eq(label) & data["method"].isin(methods)]

    table = subset.pivot(
        index="case_id",
        columns="method",
        values=metric,
    )

    table = table.reindex(columns=methods)

    return table.dropna().sort_index()


def coverage_table(
    data: pd.DataFrame,
    methods: list[str],
) -> pd.DataFrame:
    """Report missing and undefined metric observations."""

    rows = []

    for label in sorted(data["label"].unique()):
        subset = data.loc[data["label"].eq(label) & data["method"].isin(methods)]

        cases = set(subset["case_id"])

        for method in methods:
            method_data = subset.loc[subset["method"].eq(method)]

            for metric in METRIC_DIRECTIONS:
                rows.append(
                    {
                        "label": label,
                        "method": method,
                        "metric": metric,
                        "n_observed_cases": len(cases),
                        "n_present": len(method_data),
                        "n_missing": len(cases) - len(method_data),
                        "n_valid": int(method_data[metric].notna().sum()),
                        "n_undefined": int(method_data[metric].isna().sum()),
                    }
                )

    return pd.DataFrame(rows)
