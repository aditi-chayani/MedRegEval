import pandas as pd

from medregeval.comparison.ranking import (
    rank_methods,
)


def create_summary(metric, values):
    return pd.DataFrame(
        {
            "label": ["kidney", "kidney"],
            "metric": [metric, metric],
            "method": ["a", "b"],
            "cohort": ["matched", "matched"],
            "mean": values,
        }
    )


def test_higher_is_better():
    data = create_summary(
        "dice",
        [0.7, 0.9],
    )

    ranked = rank_methods(data)

    assert ranked.iloc[0]["method"] == "b"

    assert ranked.iloc[0]["rank"] == 1


def test_lower_is_better():
    data = create_summary(
        "hd95_mm",
        [3, 7],
    )

    ranked = rank_methods(data)

    assert ranked.iloc[0]["method"] == "a"


def test_tied_methods():
    data = create_summary(
        "dice",
        [0.8, 0.8],
    )

    ranked = rank_methods(data)

    assert ranked["rank"].eq(1).all()
