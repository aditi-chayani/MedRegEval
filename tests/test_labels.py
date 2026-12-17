"""Tests for segmentation label handling."""

import numpy as np
import pytest

from medregeval.preprocessing.labels import (
    extract_label,
    get_unique_labels,
    validate_label_array,
)


def test_unique_labels():
    array = np.array([[[0, 1, 2, 3]]])

    assert get_unique_labels(array) == [0, 1, 2, 3]


def test_single_label():
    array = np.array([[[0, 1, 2, 3]]])

    result = extract_label(array, 2)

    assert result.sum() == 1
    assert result[0, 0, 2]


def test_combined_labels():
    array = np.array([[[0, 1, 2, 3]]])

    result = extract_label(array, [1, 2])

    assert result.sum() == 2


def test_probability_map_rejected():
    array = np.array([[[0.0, 0.5, 1.0]]])

    with pytest.raises(ValueError):
        validate_label_array(array)


def test_missing_label():
    array = np.zeros((5, 5, 5), dtype=np.uint8)

    result = extract_label(array, 2)

    assert result.sum() == 0
