# Multi-Method Comparison and Research Reporting

## Overview

MedRegEval provides standardized quantitative and qualitative comparison of medical image evaluation methods.

The comparison engine consumes per-case evaluation metrics and existing visualization outputs, allowing researchers to compare different algorithms without repeating registration or segmentation.

## Installation

Install the optional reporting dependencies:

`python -m pip install -e ".[reporting]"`

## Input Requirements

The quantitative input is a CSV file containing case identifiers, method names, anatomical labels, Dice, IoU, HD95 and ASSD.

Each case-method-label combination must be unique.

## Matched-Case Evaluation

Matched comparisons use cases with valid observations for every selected method, separately for each anatomical label and metric.

Available-case summaries and missing-observation counts are exported separately.

Undefined metrics are not replaced with zero.

## Statistical Analysis

The comparison engine supports:

- Mean, standard deviation, median and interquartile range
- Percentile bootstrap confidence intervals
- Paired baseline improvements
- Friedman omnibus tests
- Wilcoxon signed-rank tests
- Holm multiple-testing correction
- Matched-pairs rank-biserial correlation
- Metric-specific descriptive rankings

Statistical inference assumes independent evaluation units. Repeated measurements from the same patient require additional analysis.

## Visualization

Supported quantitative figures include box plots, violin plots, paired case plots, case-level heatmaps and pairwise significance matrices.

Figures can be exported in PNG, PDF and SVG formats.

Standardized 2D and 3D comparison montages are assembled from existing visualization outputs and validated against shared visualization plans.

## Commands

Quantitative comparison:

`medregeval compare --metrics metrics_per_case.csv --config configs/comparison.yaml --output outputs/comparison`

Qualitative comparison:

`medregeval compare-views --help`

## Reproducibility

Reports record the software version, dependency versions, input file fingerprint, statistical configuration, selected methods, anatomical labels and matched case identifiers.

## Limitations

The current statistical implementation is exploratory and does not provide clustered patient-level inference, clinical equivalence testing or formal non-inferiority analysis.

Matched-case analysis may exclude difficult cases when method failures are not random. Missing observations and evaluation failures should therefore be reported alongside performance estimates.

A statistically significant difference does not establish clinical relevance.

MedRegEval is intended for research use and is not a validated clinical diagnostic tool.