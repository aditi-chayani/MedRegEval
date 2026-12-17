import pandas as pd

from .validation import METRIC_DIRECTIONS


def rank_methods(
    summary: pd.DataFrame,
    statistic: str = "mean",
) -> pd.DataFrame:
    """Rank methods within each label and metric."""

    if statistic not in {"mean", "median"}:
        raise ValueError("Ranking statistic must be mean or median.")

    if not summary["cohort"].eq("matched").all():
        raise ValueError("Ranking requires matched-case summaries.")

    groups = []

    for (_, metric), group in summary.groupby(
        ["label", "metric"],
        sort=False,
    ):
        group = group.copy()

        ascending = METRIC_DIRECTIONS[metric] == "lower"

        group["rank"] = group[statistic].rank(
            method="min",
            ascending=ascending,
            na_option="keep",
        )

        group["ranking_statistic"] = statistic

        groups.append(
            group.sort_values(
                "rank",
                na_position="last",
            )
        )

    if not groups:
        return pd.DataFrame()

    return pd.concat(
        groups,
        ignore_index=True,
    )
