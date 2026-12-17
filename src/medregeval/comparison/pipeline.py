import hashlib
import json
import platform
import re
from datetime import UTC, datetime
from importlib.metadata import version
from pathlib import Path

import pandas as pd

from medregeval.reporting.research_report import (
    generate_research_report,
)
from medregeval.visualization.comparison.plots import (
    plot_case_heatmap,
    plot_distributions,
    plot_paired_comparison,
    plot_significance_matrix,
)

from .ranking import rank_methods
from .significance import (
    run_friedman_tests,
    run_pairwise_tests,
)
from .statistics import (
    baseline_improvements,
    summarize_methods,
)
from .validation import (
    METRIC_DIRECTIONS,
    coverage_table,
    load_metrics,
    matched_metric_table,
)


def safe_name(value: str) -> str:
    """Validate identifiers used in output filenames."""

    if not re.fullmatch(
        r"[A-Za-z0-9_-]+",
        value,
    ):
        raise ValueError(f"Unsafe output identifier: {value}")

    return value


def compare_methods(
    metrics_path: str | Path,
    output_directory: str | Path,
    config: dict,
) -> Path:
    """Generate a complete multi-method research report."""

    metrics_path = Path(metrics_path)

    data = load_metrics(metrics_path)

    methods = config.get(
        "methods",
        sorted(data["method"].unique()),
    )

    if not isinstance(methods, list):
        raise ValueError("Methods must be a list.")

    if len(methods) < 2:
        raise ValueError("At least two methods are required.")

    if len(methods) != len(set(methods)):
        raise ValueError("Duplicate methods.")

    unknown = set(methods) - set(data["method"])

    if unknown:
        raise ValueError(f"Methods not found: {sorted(unknown)}")

    baseline = config.get(
        "baseline",
        methods[0],
    )

    if baseline not in methods:
        raise ValueError("Invalid baseline.")

    data = data.loc[data["method"].isin(methods)].copy()

    labels = config.get(
        "labels",
        sorted(data["label"].unique()),
    )

    if not isinstance(labels, list) or not labels:
        raise ValueError("Invalid labels.")

    if set(labels) - set(data["label"]):
        raise ValueError("Unknown anatomical labels.")

    data = data.loc[data["label"].isin(labels)].copy()

    for label in labels:
        safe_name(label)

    statistics = config.get("statistics", {})

    seed = int(statistics.get("seed", 42))

    resamples = int(
        statistics.get(
            "bootstrap_resamples",
            2000,
        )
    )

    alpha = float(statistics.get("alpha", 0.05))

    minimum_cases = int(statistics.get("minimum_cases", 10))

    if not 0 < alpha < 1:
        raise ValueError("Invalid alpha.")

    if minimum_cases < 2 or resamples < 1:
        raise ValueError("Invalid statistical configuration.")

    output = Path(output_directory)

    if output.exists() and any(output.iterdir()):
        raise FileExistsError(f"Output directory is not empty: {output}")

    output.mkdir(
        parents=True,
        exist_ok=True,
    )

    tables_directory = output / "tables"

    tables_directory.mkdir()

    available = summarize_methods(
        data,
        methods,
        matched=False,
        n_resamples=resamples,
        seed=seed,
    )

    matched = summarize_methods(
        data,
        methods,
        matched=True,
        n_resamples=resamples,
        seed=seed,
    )

    coverage = coverage_table(
        data,
        methods,
    )

    improvements = baseline_improvements(
        data,
        methods,
        baseline,
        n_resamples=resamples,
        seed=seed,
    )

    friedman = run_friedman_tests(
        data,
        methods,
        minimum_cases=minimum_cases,
    )

    pairwise = run_pairwise_tests(
        data,
        methods,
        alpha=alpha,
        minimum_cases=minimum_cases,
    )

    rankings = rank_methods(
        matched,
        statistic=config.get(
            "ranking_statistic",
            "mean",
        ),
    )

    cohort_rows = []

    for label in labels:
        for metric in METRIC_DIRECTIONS:
            table = matched_metric_table(
                data,
                label,
                metric,
                methods,
            )

            for case_id in table.index:
                cohort_rows.append(
                    {
                        "case_id": case_id,
                        "label": label,
                        "metric": metric,
                    }
                )

    cohorts = pd.DataFrame(
        cohort_rows,
        columns=[
            "case_id",
            "label",
            "metric",
        ],
    )

    tables = {
        "available_summary": available,
        "matched_summary": matched,
        "coverage": coverage,
        "baseline_improvements": improvements,
        "friedman_tests": friedman,
        "pairwise_tests": pairwise,
        "method_rankings": rankings,
        "matched_case_ids": cohorts,
    }

    for name, table in tables.items():
        table.to_csv(
            tables_directory / f"{name}.csv",
            index=False,
        )

    plot_settings = config.get("plots", {})

    formats = tuple(
        plot_settings.get(
            "formats",
            ["png", "pdf", "svg"],
        )
    )

    dpi = int(plot_settings.get("dpi", 300))

    figures = []

    if plot_settings.get("enabled", True):
        for label in labels:
            for metric in METRIC_DIRECTIONS:
                prefix = f"{label}_{metric}"

                folder = output / "figures" / label

                for kind in ["box", "violin"]:
                    figures.extend(
                        plot_distributions(
                            data,
                            label,
                            metric,
                            methods,
                            folder / f"{prefix}_{kind}",
                            kind=kind,
                            formats=formats,
                            dpi=dpi,
                        )
                    )

                figures.extend(
                    plot_paired_comparison(
                        data,
                        label,
                        metric,
                        methods,
                        folder / f"{prefix}_paired",
                        formats=formats,
                        dpi=dpi,
                    )
                )

                figures.extend(
                    plot_case_heatmap(
                        data,
                        label,
                        metric,
                        methods,
                        folder / f"{prefix}_heatmap",
                        formats=formats,
                        dpi=dpi,
                    )
                )

                figures.extend(
                    plot_significance_matrix(
                        pairwise,
                        label,
                        metric,
                        methods,
                        folder / f"{prefix}_significance",
                        formats=formats,
                        dpi=dpi,
                    )
                )

    metadata = {
        "generated_at": datetime.now(UTC).isoformat(),
        "package_version": version("medregeval"),
        "python_version": platform.python_version(),
        "platform": platform.platform(),
        "n_cases": int(data["case_id"].nunique()),
        "methods": methods,
        "labels": labels,
        "baseline": baseline,
        "input_sha256": hashlib.sha256(metrics_path.read_bytes()).hexdigest(),
        "dependencies": {
            package: version(package)
            for package in [
                "numpy",
                "scipy",
                "pandas",
                "matplotlib",
                "jinja2",
            ]
        },
        "configuration": config,
        "comparison_cohort": ("complete cases per label and metric"),
        "pairwise_correction": "holm_global",
        "bootstrap_unit": "case",
    }

    (output / "run_metadata.json").write_text(
        json.dumps(
            metadata,
            indent=2,
        ),
        encoding="utf-8",
    )

    report_tables = {
        "Matched-case summary": matched,
        "Available-case summary": available,
        "Evaluation coverage": coverage,
        "Baseline improvements": improvements,
        "Friedman tests": friedman,
        "Pairwise statistical tests": pairwise,
        "Method rankings": rankings,
    }

    generate_research_report(
        output,
        title=config.get(
            "title",
            "Medical Image Evaluation Report",
        ),
        metadata=metadata,
        tables=report_tables,
        figures=figures,
    )

    return output
