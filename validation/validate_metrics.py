"""Run analytical scientific validation of MedRegEval metrics."""

import argparse
import json
from importlib.metadata import version
from pathlib import Path

import numpy as np

from medregeval.metrics.overlap import overlap_metrics
from medregeval.metrics.surface import surface_metrics


def check_case(name, fixed, registered, spacing, expected):
    """Compare calculated metrics with analytical expectations."""
    actual = {
        **overlap_metrics(fixed, registered),
        **surface_metrics(fixed, registered, spacing),
    }

    passed = all(
        np.isclose(
            actual[key],
            expected[key],
            rtol=1e-10,
            atol=1e-10,
            equal_nan=True,
        )
        for key in expected
    )

    def clean(values):
        return {
            key: float(value) if np.isfinite(value) else None
            for key, value in values.items()
        }

    return {
        "case": name,
        "spacing_zyx_mm": list(spacing),
        "expected": clean(expected),
        "actual": clean(actual),
        "passed": bool(passed),
    }


def run_validation():
    """Execute analytical metric validation cases."""
    cases = []

    fixed = np.zeros((12, 12, 12), dtype=bool)

    fixed[2, 2, 2] = True

    cases.append(
        check_case(
            "identical_masks",
            fixed,
            fixed.copy(),
            (1, 1, 1),
            {
                "dice": 1.0,
                "iou": 1.0,
                "hd95_mm": 0.0,
                "assd_mm": 0.0,
            },
        )
    )

    registered = np.zeros_like(fixed)

    registered[5, 6, 2] = True

    cases.append(
        check_case(
            "known_5mm_displacement",
            fixed,
            registered,
            (1, 1, 1),
            {
                "dice": 0.0,
                "iou": 0.0,
                "hd95_mm": 5.0,
                "assd_mm": 5.0,
            },
        )
    )

    registered = np.zeros_like(fixed)

    registered[4, 2, 2] = True

    cases.append(
        check_case(
            "anisotropic_spacing",
            fixed,
            registered,
            (3, 1, 0.5),
            {
                "dice": 0.0,
                "iou": 0.0,
                "hd95_mm": 6.0,
                "assd_mm": 6.0,
            },
        )
    )

    empty = np.zeros_like(fixed)

    cases.append(
        check_case(
            "both_empty",
            empty,
            empty,
            (1, 1, 1),
            {
                "dice": np.nan,
                "iou": np.nan,
                "hd95_mm": np.nan,
                "assd_mm": np.nan,
            },
        )
    )

    cases.append(
        check_case(
            "one_empty",
            fixed,
            empty,
            (1, 1, 1),
            {
                "dice": 0.0,
                "iou": 0.0,
                "hd95_mm": np.nan,
                "assd_mm": np.nan,
            },
        )
    )

    passed = sum(case["passed"] for case in cases)

    return {
        "package": "MedRegEval",
        "version": version("medregeval"),
        "validation_type": "analytical_synthetic",
        "total_cases": len(cases),
        "passed_cases": passed,
        "failed_cases": len(cases) - passed,
        "cases": cases,
        "limitations": (
            "Synthetic analytical validation only; "
            "not clinical or dataset-specific validation."
        ),
    }


def main():
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--output",
        type=Path,
        default=Path("outputs/validation/metric_validation.json"),
    )

    args = parser.parse_args()

    report = run_validation()

    args.output.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    args.output.write_text(
        json.dumps(
            report,
            indent=2,
            allow_nan=False,
        ),
        encoding="utf-8",
    )

    for case in report["cases"]:
        status = "PASS" if case["passed"] else "FAIL"

        print(f"{status}: {case['case']}")

    print(
        f"\nPassed {report['passed_cases']}/{report['total_cases']} validation cases."
    )

    print(f"Report: {args.output}")

    return 1 if report["failed_cases"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
