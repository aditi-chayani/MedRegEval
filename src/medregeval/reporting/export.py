"""Evaluation summaries and reproducible result exports."""

import json
import platform
from datetime import UTC, datetime
from importlib.metadata import version
from pathlib import Path

import pandas as pd

from medregeval import __version__

METRIC_COLUMNS = [
    "dice",
    "iou",
    "hd95_mm",
    "assd_mm",
]


def summarize_results(results: pd.DataFrame) -> pd.DataFrame:
    """Calculate descriptive statistics per method and label."""
    rows = []

    if results.empty:
        return pd.DataFrame()

    groups = results.groupby(
        ["method", "label"],
        sort=True,
    )

    for (method, label), group in groups:
        for metric in METRIC_COLUMNS:
            values = group[metric].dropna()

            rows.append(
                {
                    "method": method,
                    "label": label,
                    "metric": metric,
                    "n_cases": len(group),
                    "n_valid": len(values),
                    "n_undefined": len(group) - len(values),
                    "mean": values.mean(),
                    "std": values.std(ddof=1),
                    "median": values.median(),
                    "q25": values.quantile(0.25),
                    "q75": values.quantile(0.75),
                    "min": values.min(),
                    "max": values.max(),
                }
            )

    return pd.DataFrame(rows)


def summarize_matched_cases(
    results: pd.DataFrame,
    expected_methods: list[str] | None = None,
) -> pd.DataFrame:
    """Summarize metrics on cases valid for every method."""
    if results.empty:
        return pd.DataFrame()

    methods = (
        expected_methods
        if expected_methods is not None
        else sorted(results["method"].unique())
    )

    rows = []

    for label, group in results.groupby("label"):
        for metric in METRIC_COLUMNS:
            table = group.pivot(
                index="case_id",
                columns="method",
                values=metric,
            )

            table = table.reindex(columns=methods)
            matched = table.dropna()

            for method in methods:
                values = matched[method]

                rows.append(
                    {
                        "method": method,
                        "label": label,
                        "metric": metric,
                        "n_matched_cases": len(values),
                        "mean": values.mean(),
                        "std": values.std(ddof=1),
                        "median": values.median(),
                        "q25": values.quantile(0.25),
                        "q75": values.quantile(0.75),
                    }
                )

    return pd.DataFrame(rows)


def export_results(
    results: pd.DataFrame,
    output_directory: str | Path,
    errors: pd.DataFrame | None = None,
    settings: dict | None = None,
    overwrite: bool = False,
) -> Path:
    """Export evaluation results and run metadata."""
    output_directory = Path(output_directory)

    if output_directory.exists() and any(output_directory.iterdir()) and not overwrite:
        raise FileExistsError(f"Output directory is not empty: {output_directory}")

    output_directory.mkdir(parents=True, exist_ok=True)

    results.to_csv(
        output_directory / "metrics_per_case.csv",
        index=False,
    )

    results.to_json(
        output_directory / "metrics_per_case.json",
        orient="records",
        indent=2,
        double_precision=15,
    )

    summary = summarize_results(results)

    summary.to_csv(
        output_directory / "summary_by_method.csv",
        index=False,
    )

    expected_methods = None

    if settings is not None:
        expected_methods = settings.get("expected_methods")

    matched = summarize_matched_cases(
        results,
        expected_methods,
    )

    matched.to_csv(
        output_directory / "summary_matched_cases.csv",
        index=False,
    )

    if errors is None:
        errors = pd.DataFrame(
            columns=[
                "case_id",
                "method",
                "error_type",
                "message",
            ]
        )

    errors.to_csv(
        output_directory / "errors.csv",
        index=False,
    )

    metadata = {
        "medregeval_version": __version__,
        "created_utc": datetime.now(UTC).isoformat(),
        "python_version": platform.python_version(),
        "platform": platform.system(),
        "dependencies": {
            name: version(name)
            for name in [
                "numpy",
                "scipy",
                "SimpleITK",
                "pandas",
            ]
        },
        "result_rows": len(results),
        "failed_evaluations": len(errors),
        "metric_conventions": {
            "dice": "binary foreground overlap",
            "iou": "binary foreground intersection over union",
            "hd95": "maximum of directional 95th percentiles",
            "assd": "pooled mean of directional distances",
            "surface": "6-connected boundary voxel centres",
            "distance_units": "mm",
            "empty_surface_policy": "undefined",
            "both_empty_overlap_policy": "undefined",
            "standard_deviation": "sample, ddof=1",
        },
        "settings": settings or {},
    }

    with (output_directory / "run_metadata.json").open(
        "w",
        encoding="utf-8",
    ) as file:
        json.dump(
            metadata,
            file,
            indent=2,
            allow_nan=False,
        )

    return output_directory
