"""Batch and multi-method registration evaluation."""

from pathlib import Path

import pandas as pd

from medregeval.evaluation.single_case import evaluate_case

REQUIRED_COLUMNS = {
    "case_id",
    "method",
    "fixed_mask",
    "registered_mask",
}


def resolve_path(value: str, base_directory: Path) -> Path:
    """Resolve a manifest path relative to the manifest."""
    path = Path(value).expanduser()

    if not path.is_absolute():
        path = base_directory / path

    return path.resolve()


def evaluate_batch(
    manifest_path: str | Path,
    labels: dict[str, int | list[int]],
    mismatch_policy: str = "error",
    continue_on_error: bool = False,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Evaluate all cases and methods listed in a manifest."""
    manifest_path = Path(manifest_path).resolve()

    manifest = pd.read_csv(
        manifest_path,
        dtype=str,
        keep_default_na=False,
    )

    missing = REQUIRED_COLUMNS - set(manifest.columns)

    if missing:
        raise ValueError(f"Manifest is missing columns: {sorted(missing)}")

    if manifest.empty:
        raise ValueError("Manifest contains no cases.")

    for column in REQUIRED_COLUMNS:
        manifest[column] = manifest[column].str.strip()

        if manifest[column].eq("").any():
            raise ValueError(f"Empty value in column: {column}")

    if manifest.duplicated(["case_id", "method"]).any():
        raise ValueError("Duplicate case_id and method combinations.")

    base_directory = manifest_path.parent

    for column in ["fixed_mask", "registered_mask"]:
        manifest[column] = manifest[column].map(
            lambda value: str(resolve_path(value, base_directory))
        )

    fixed_counts = manifest.groupby("case_id")["fixed_mask"].nunique()

    if (fixed_counts > 1).any():
        raise ValueError("All methods for a case must use the same fixed mask.")

    results = []
    errors = []

    for row in manifest.itertuples(index=False):
        print(f"Evaluating {row.case_id} | {row.method}")

        try:
            case_results = evaluate_case(
                fixed_mask_path=row.fixed_mask,
                registered_mask_path=row.registered_mask,
                labels=labels,
                case_id=row.case_id,
                method=row.method,
                mismatch_policy=mismatch_policy,
            )

            results.extend(case_results)

        except Exception as exc:
            if not continue_on_error:
                raise

            errors.append(
                {
                    "case_id": row.case_id,
                    "method": row.method,
                    "error_type": type(exc).__name__,
                    "message": str(exc),
                }
            )

    return (
        pd.DataFrame(results),
        pd.DataFrame(
            errors,
            columns=[
                "case_id",
                "method",
                "error_type",
                "message",
            ],
        ),
    )
