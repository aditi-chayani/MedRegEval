import json
import time
from pathlib import Path

import pandas as pd

from medregeval.configuration import (
    load_workflow_config,
)
from medregeval.evaluation import evaluate_batch
from medregeval.reporting.export import (
    export_results,
)
from medregeval.utils.reproducibility import (
    configuration_sha256,
    environment_metadata,
    file_sha256,
    save_json,
)


def validate_manifest(
    manifest_path: Path,
    methods: list[str],
) -> pd.DataFrame:
    """Validate required manifest inputs."""

    manifest = pd.read_csv(
        manifest_path,
        dtype=str,
        keep_default_na=False,
    )

    required = {
        "case_id",
        "method",
        "fixed_mask",
        "registered_mask",
    }

    missing = required - set(manifest.columns)

    if missing:
        raise ValueError(f"Missing manifest columns: {sorted(missing)}")

    if manifest.empty:
        raise ValueError("Manifest is empty.")

    for column in required:
        if manifest[column].str.strip().eq("").any():
            raise ValueError(f"Empty manifest values: {column}")

    if manifest.duplicated(["case_id", "method"]).any():
        raise ValueError("Duplicate case-method entries.")

    if set(manifest["method"]) != set(methods):
        raise ValueError("Manifest methods must match configured methods.")

    return manifest


def input_inventory(
    manifest: pd.DataFrame,
    base_directory: Path,
) -> list[dict]:
    """Fingerprint unique input files."""

    inventory = []
    seen = set()

    for column in [
        "fixed_mask",
        "registered_mask",
    ]:
        for value in manifest[column]:
            path = (base_directory / Path(value).expanduser()).resolve()

            if path in seen:
                continue

            seen.add(path)

            if not path.is_file():
                inventory.append(
                    {
                        "path": str(path),
                        "status": "missing",
                    }
                )

                continue

            inventory.append(
                {
                    "path": str(path),
                    "status": "available",
                    "size_bytes": path.stat().st_size,
                    "sha256": file_sha256(path),
                }
            )

    return inventory


def run_workflow(
    manifest_path: str | Path,
    config_path: str | Path,
    output_directory: str | Path,
) -> Path:
    """Execute the complete research evaluation workflow."""

    start = time.perf_counter()

    manifest_path = Path(manifest_path).resolve()

    config_path = Path(config_path).resolve()

    output = Path(output_directory).resolve()

    config = load_workflow_config(config_path)

    settings = config.model_dump(mode="json")

    manifest = validate_manifest(
        manifest_path,
        config.comparison.methods,
    )

    if output.exists() and any(output.iterdir()):
        raise FileExistsError(f"Output directory is not empty: {output}")

    output.mkdir(
        parents=True,
        exist_ok=True,
    )

    metadata = {
        "status": "running",
        "environment": environment_metadata(),
        "manifest_sha256": file_sha256(manifest_path),
        "configuration_sha256": configuration_sha256(settings),
        "configuration": settings,
    }

    metadata_path = output / "workflow_metadata.json"

    save_json(
        metadata,
        metadata_path,
    )

    try:
        inventory = input_inventory(
            manifest,
            manifest_path.parent,
        )

        save_json(
            {"inputs": inventory},
            output / "input_inventory.json",
        )

        if not config.evaluation.continue_on_error:
            if any(item["status"] == "missing" for item in inventory):
                raise FileNotFoundError("One or more input files are missing.")

        print("Stage 1: Evaluating registration outputs")

        results, errors = evaluate_batch(
            manifest_path=manifest_path,
            labels=config.evaluation.labels,
            mismatch_policy=(config.evaluation.geometry.mismatch_policy),
            continue_on_error=(config.evaluation.continue_on_error),
        )

        evaluation_output = export_results(
            results=results,
            output_directory=output / "evaluation",
            errors=errors,
            settings={
                "labels": config.evaluation.labels,
                "expected_methods": config.comparison.methods,
                "mismatch_policy": (config.evaluation.geometry.mismatch_policy),
            },
        )

        metadata["evaluation_rows"] = len(results)

        metadata["failed_evaluations"] = len(errors)

        if results.empty:
            raise RuntimeError("No valid evaluation results.")

        if config.comparison.enabled:
            print("Stage 2: Comparing registration methods")

            from medregeval.comparison.pipeline import (
                compare_methods,
            )

            comparison_settings = config.comparison.model_dump(exclude={"enabled"})

            comparison_settings.update(
                {
                    "title": config.title,
                    "labels": list(config.evaluation.labels),
                }
            )

            report_output = compare_methods(
                metrics_path=(evaluation_output / "metrics_per_case.csv"),
                output_directory=output / "comparison",
                config=comparison_settings,
            )

            if config.visualization.enabled:
                print("Stage 3: Assembling visual comparisons")

                attach_visualizations(
                    config,
                    config_path,
                    report_output,
                )

        elif config.visualization.enabled:
            raise ValueError("Visual report assembly requires comparison.")

        metadata["status"] = "completed_with_errors" if len(errors) else "completed"

    except Exception as error:
        metadata["status"] = "failed"

        metadata["error_type"] = type(error).__name__

        metadata["error_message"] = str(error)

        raise

    finally:
        metadata["runtime_seconds"] = round(
            time.perf_counter() - start,
            3,
        )

        save_json(
            metadata,
            metadata_path,
        )

    return output


def attach_visualizations(
    config,
    config_path: Path,
    report_output: Path,
) -> None:
    """Assemble existing standardized visualizations."""

    from medregeval.reporting.research_report import (
        generate_research_report,
    )
    from medregeval.visualization.comparison.montages import (
        create_comparison_montage,
        load_visual_manifest,
    )

    manifest_path = (config_path.parent / Path(config.visualization.manifest)).resolve()

    visual_manifest = load_visual_manifest(manifest_path)

    montage_output = report_output / "figures" / "montages"

    for index, montage in enumerate(
        config.visualization.montages,
        start=1,
    ):
        create_comparison_montage(
            manifest=visual_manifest,
            case_id=montage.case_id,
            visual_type=montage.visual_type,
            methods=montage.methods,
            view_ids=montage.views,
            output=(montage_output / f"montage_{index:03d}"),
        )

    metadata = json.loads(
        (report_output / "run_metadata.json").read_text(encoding="utf-8")
    )

    tables = {
        path.stem.replace("_", " ").title(): pd.read_csv(path)
        for path in sorted((report_output / "tables").glob("*.csv"))
        if path.stem != "matched_case_ids"
    }

    figures = sorted((report_output / "figures").rglob("*.png"))

    generate_research_report(
        output_directory=report_output,
        title=config.title,
        metadata=metadata,
        tables=tables,
        figures=figures,
    )
