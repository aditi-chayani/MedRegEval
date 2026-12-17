import pandas as pd
import pytest

pytest.importorskip("jinja2")
pytest.importorskip("tabulate")

from medregeval.comparison.pipeline import (  # noqa: E402
    compare_methods,
)


def test_complete_report(tmp_path):
    rows = []

    for index in range(12):
        for method, dice in [
            ("a", 0.7),
            ("b", 0.8),
        ]:
            rows.append(
                {
                    "case_id": f"{index:03d}",
                    "method": method,
                    "label": "kidney",
                    "dice": dice,
                    "iou": dice / (2 - dice),
                    "hd95_mm": 10 * (1 - dice),
                    "assd_mm": 3 * (1 - dice),
                }
            )

    metrics = tmp_path / "metrics.csv"

    pd.DataFrame(rows).to_csv(
        metrics,
        index=False,
    )

    config = {
        "methods": ["a", "b"],
        "baseline": "a",
        "labels": ["kidney"],
        "statistics": {
            "bootstrap_resamples": 50,
            "minimum_cases": 10,
        },
        "plots": {
            "enabled": True,
            "formats": ["png"],
            "dpi": 72,
        },
    }

    output = compare_methods(
        metrics,
        tmp_path / "report",
        config,
    )

    assert (output / "research_report.html").exists()

    assert (output / "research_report.md").exists()

    assert (output / "tables" / "matched_summary.csv").exists()

    assert (output / "figures" / "kidney" / "kidney_dice_box.png").exists()

    assert (output / "run_metadata.json").exists()
