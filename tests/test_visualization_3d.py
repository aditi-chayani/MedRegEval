import json
import os

import numpy as np
import pytest
import SimpleITK as sitk

pytest.importorskip("pyvista")

from medregeval.visualization.three_d.pipeline import (  # noqa: E402
    visualize_case_3d,
)

pytestmark = pytest.mark.skipif(
    os.environ.get("MEDREGEVAL_TEST_RENDERING") != "1",
    reason="Enable explicit 3D rendering tests.",
)


def test_visualization_pipeline(tmp_path):
    array = np.zeros(
        (20, 20, 20),
        dtype=np.uint8,
    )

    array[5:15, 5:15, 5:15] = 1

    image = sitk.GetImageFromArray(array)

    path = tmp_path / "fixed.nii.gz"

    sitk.WriteImage(image, str(path))

    config = {
        "labels": {
            "organ": 1,
        },
        "camera": {
            "views": ["isometric"],
            "window_size": [400, 300],
        },
        "mesh": {
            "export_formats": ["vtp"],
        },
        "distance_map": {
            "enabled": True,
            "maximum_mm": 10,
        },
    }

    output = visualize_case_3d(
        fixed_mask_path=path,
        registered_mask_path=path,
        output_directory=tmp_path / "first",
        config=config,
    )

    assert (output / "views" / "isometric.png").exists()

    assert (output / "meshes" / "fixed_organ.vtp").exists()

    assert (output / "distance_maps" / "organ" / "isometric.png").exists()

    plan_path = output / "camera_plan.json"

    assert plan_path.exists()

    reused = visualize_case_3d(
        fixed_mask_path=path,
        output_directory=tmp_path / "reused",
        config=config,
        plan_path=plan_path,
    )

    first_plan = json.loads(plan_path.read_text())

    reused_plan = json.loads((reused / "camera_plan.json").read_text())

    assert first_plan == reused_plan
