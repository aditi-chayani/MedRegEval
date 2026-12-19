from typing import Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    StrictInt,
    field_validator,
    model_validator,
)


class StrictConfig(BaseModel):
    """Base model rejecting unknown configuration fields."""

    model_config = ConfigDict(
        extra="forbid",
        validate_assignment=True,
    )


class GeometryConfig(StrictConfig):
    mismatch_policy: Literal[
        "error",
        "resample",
    ] = "error"


class EvaluationConfig(StrictConfig):
    labels: dict[
        str,
        StrictInt | list[StrictInt],
    ]

    geometry: GeometryConfig = Field(default_factory=GeometryConfig)

    continue_on_error: bool = False

    @field_validator("labels")
    @classmethod
    def validate_labels(cls, labels):
        if not labels:
            raise ValueError("At least one anatomical label is required.")

        for name, values in labels.items():
            if not name.strip():
                raise ValueError("Label names cannot be empty.")

            values = [values] if isinstance(values, int) else values

            if not values:
                raise ValueError(f"Empty label definition: {name}")

            if any(value < 0 for value in values):
                raise ValueError("Label values must be nonnegative.")

            if len(values) != len(set(values)):
                raise ValueError(f"Duplicate label values: {name}")

        return labels


class StatisticsConfig(StrictConfig):
    alpha: float = Field(
        default=0.05,
        gt=0,
        lt=1,
    )

    minimum_cases: int = Field(
        default=10,
        ge=2,
    )

    bootstrap_resamples: int = Field(
        default=2000,
        ge=1,
        le=100000,
    )

    seed: int = Field(
        default=42,
        ge=0,
    )


class PlotConfig(StrictConfig):
    enabled: bool = True

    dpi: int = Field(
        default=300,
        ge=72,
        le=1200,
    )

    formats: list[Literal["png", "pdf", "svg"]] = Field(
        default_factory=lambda: [
            "png",
            "pdf",
            "svg",
        ],
        min_length=1,
    )

    @field_validator("formats")
    @classmethod
    def validate_formats(cls, formats):
        if len(formats) != len(set(formats)):
            raise ValueError("Duplicate export formats.")

        return formats


class ComparisonConfig(StrictConfig):
    enabled: bool = True

    methods: list[str] = Field(
        min_length=2,
    )

    baseline: str

    ranking_statistic: Literal[
        "mean",
        "median",
    ] = "mean"

    statistics: StatisticsConfig = Field(default_factory=StatisticsConfig)

    plots: PlotConfig = Field(default_factory=PlotConfig)

    @model_validator(mode="after")
    def validate_methods(self):
        if any(not method.strip() for method in self.methods):
            raise ValueError("Method names cannot be empty.")

        if len(self.methods) != len(set(self.methods)):
            raise ValueError("Duplicate method names.")

        if self.baseline not in self.methods:
            raise ValueError("Baseline must be a selected method.")

        return self


class MontageConfig(StrictConfig):
    case_id: str

    visual_type: Literal["2d", "3d"]

    methods: list[str] = Field(
        min_length=1,
    )

    views: list[str] = Field(
        min_length=1,
    )


class VisualizationConfig(StrictConfig):
    enabled: bool = False

    manifest: str | None = None

    montages: list[MontageConfig] = Field(default_factory=list)

    @model_validator(mode="after")
    def validate_visualization(self):
        if self.enabled and not self.manifest:
            raise ValueError("Visualization manifest is required.")

        return self


class WorkflowConfig(StrictConfig):
    schema_version: Literal["1.0"] = "1.0"

    title: str = Field(
        min_length=1,
    )

    evaluation: EvaluationConfig

    comparison: ComparisonConfig

    visualization: VisualizationConfig = Field(default_factory=VisualizationConfig)
