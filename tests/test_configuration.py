import pytest
from pydantic import ValidationError

from medregeval.configuration.schemas import (
    WorkflowConfig,
)


def valid_configuration():
    return {
        "title": "Test workflow",
        "evaluation": {
            "labels": {
                "kidney": 1,
                "tumor": 2,
            }
        },
        "comparison": {
            "methods": ["affine", "bspline"],
            "baseline": "affine",
        },
    }


def test_valid_configuration():
    config = WorkflowConfig.model_validate(valid_configuration())

    assert config.evaluation.labels["kidney"] == 1


def test_invalid_alpha():
    settings = valid_configuration()

    settings["comparison"]["statistics"] = {"alpha": 1.5}

    with pytest.raises(ValidationError):
        WorkflowConfig.model_validate(settings)


def test_invalid_baseline():
    settings = valid_configuration()

    settings["comparison"]["baseline"] = "unknown"

    with pytest.raises(ValidationError):
        WorkflowConfig.model_validate(settings)


def test_unknown_configuration_field():
    settings = valid_configuration()

    settings["unknown_field"] = True

    with pytest.raises(ValidationError):
        WorkflowConfig.model_validate(settings)


def test_negative_label():
    settings = valid_configuration()

    settings["evaluation"]["labels"] = {"kidney": -1}

    with pytest.raises(ValidationError):
        WorkflowConfig.model_validate(settings)


def test_duplicate_methods():
    settings = valid_configuration()

    settings["comparison"]["methods"] = [
        "affine",
        "affine",
    ]

    with pytest.raises(ValidationError):
        WorkflowConfig.model_validate(settings)


def test_missing_visual_manifest():
    settings = valid_configuration()

    settings["visualization"] = {"enabled": True}

    with pytest.raises(ValidationError):
        WorkflowConfig.model_validate(settings)
