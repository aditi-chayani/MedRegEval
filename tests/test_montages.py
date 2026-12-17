import json

import pandas as pd
import pytest
from PIL import Image

from medregeval.visualization.comparison.montages import (
    create_comparison_montage,
)


def create_manifest(tmp_path):
    plan = tmp_path / "plan.json"

    plan.write_text(
        json.dumps({"view": "isometric"}),
        encoding="utf-8",
    )

    rows = []

    for method in ["a", "b"]:
        image = tmp_path / f"{method}.png"

        Image.new(
            "RGB",
            (100, 100),
            "white",
        ).save(image)

        rows.append(
            {
                "case_id": "001",
                "method": method,
                "visual_type": "3d",
                "view_id": "isometric",
                "image_path": str(image),
                "plan_path": str(plan),
            }
        )

    return pd.DataFrame(rows)


def test_montage_creation(tmp_path):
    manifest = create_manifest(tmp_path)

    paths = create_comparison_montage(
        manifest,
        "001",
        "3d",
        ["a", "b"],
        ["isometric"],
        tmp_path / "comparison",
        formats=["png"],
        dpi=72,
    )

    assert paths[0].exists()


def test_mismatched_plans(tmp_path):
    manifest = create_manifest(tmp_path)

    other_plan = tmp_path / "other.json"

    other_plan.write_text(
        '{"view": "different"}',
        encoding="utf-8",
    )

    manifest.loc[
        1,
        "plan_path",
    ] = str(other_plan)

    with pytest.raises(ValueError):
        create_comparison_montage(
            manifest,
            "001",
            "3d",
            ["a", "b"],
            ["isometric"],
            tmp_path / "comparison",
        )
