"""Tests for segmentation overlap metrics."""

import numpy as np
import pytest

from medregeval.metrics import dice_score, iou_score


def test_identical_masks():
    mask = np.zeros((10, 10, 10), dtype=bool)
    mask[2:6, 2:6, 2:6] = True

    assert dice_score(mask, mask) == 1.0
    assert iou_score(mask, mask) == 1.0


def test_disjoint_masks():
    first = np.zeros((10, 10, 10), dtype=bool)
    second = np.zeros_like(first)

    first[1:3, 1:3, 1:3] = True
    second[6:8, 6:8, 6:8] = True

    assert dice_score(first, second) == 0.0
    assert iou_score(first, second) == 0.0


def test_known_partial_overlap():
    first = np.zeros((10, 10, 10), dtype=bool)
    second = np.zeros_like(first)

    first[2:6, 2:6, 2:6] = True
    second[4:8, 2:6, 2:6] = True

    assert dice_score(first, second) == pytest.approx(0.5)
    assert iou_score(first, second) == pytest.approx(1 / 3)


def test_both_empty():
    mask = np.zeros((10, 10, 10), dtype=bool)

    assert np.isnan(dice_score(mask, mask))
    assert np.isnan(iou_score(mask, mask))


def test_one_empty():
    first = np.zeros((10, 10, 10), dtype=bool)
    second = np.ones_like(first)

    assert dice_score(first, second) == 0.0
    assert iou_score(first, second) == 0.0


def test_shape_mismatch():
    first = np.zeros((5, 5, 5))
    second = np.zeros((6, 6, 6))

    with pytest.raises(ValueError):
        dice_score(first, second)


def test_nonbinary_input():
    first = np.full((5, 5, 5), 2)
    second = np.ones_like(first)

    with pytest.raises(ValueError):
        dice_score(first, second)


def test_dice_iou_relationship():
    first = np.zeros((10, 10, 10), dtype=bool)
    second = np.zeros_like(first)

    first[2:7, 2:7, 2:7] = True
    second[3:8, 3:8, 3:8] = True

    dice = dice_score(first, second)
    iou = iou_score(first, second)

    assert iou == pytest.approx(dice / (2 - dice))
