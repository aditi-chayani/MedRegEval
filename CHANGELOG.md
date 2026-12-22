
# Changelog

All notable changes to MedRegEval will be documented in this file.

## [1.0.0rc2] — Scientific Validation Release Candidate

### Added

- Independent coordinate-based reference tests for overlap and surface-distance metrics.
- Analytical metric validation utilities.
- Physical image geometry regression tests.
- Statistical edge-case and reproducibility tests.
- Configuration consistency and release metadata tests.
- Comprehensive full-dependency research integration workflow.
- Synthetic documentation figure-generation utilities.
- Expanded scientific methodology, data-format, validation and limitations documentation.

### Changed

- Standardized provisional anatomical label definitions across default evaluation and 3D visualization configurations.
- Improved README and research usage documentation.
- Aligned software citation metadata with the package version.

### Validation status

This release candidate is intended for internal research review and scientific validation. Dataset-specific validation and collaborator feedback remain necessary before the stable release.

## [1.0.0rc1]

### Added

- Validated workflow configuration schemas.
- Integrated research evaluation workflow.
- Installation diagnostic command.
- Configuration validation command.
- Input file fingerprinting.
- Reproducibility metadata.
- Runtime tracking.
- Performance benchmarking.
- MkDocs technical documentation.
- Automatically generated Python API reference.
- Research software citation metadata.
- Security and contribution documentation.
- GitHub issue and pull request templates.
- Package build automation.
- Cross-platform installation testing.
- End-to-end workflow integration tests.

### Scientific Validation

- Standardized metric conventions.
- Explicit handling of missing and undefined results.
- Matched-case multi-method evaluation.
- Reference-based visualization consistency.

### Limitations

- Research use only.
- No clinical validation.
- Patient-clustered statistical inference is not implemented.
- Integrated visualization uses existing visualization outputs.

## [0.5.0]

### Added

- Multi-method comparison engine.
- Matched and available-case statistical summaries.
- Missing and undefined metric coverage reports.
- Bootstrap confidence intervals.
- Friedman omnibus statistical tests.
- Paired Wilcoxon signed-rank tests.
- Holm multiple-testing correction.
- Rank-biserial effect size.
- Baseline improvement analysis.
- Metric-specific method rankings.
- Box plots, violin plots and paired case plots.
- Case-level performance heatmaps.
- Pairwise significance matrices.
- Standardized 2D and 3D comparison montages.
- HTML and Markdown research reports.
- Publication-format figure exports.
- Synthetic comparison dataset generator.
- Comparison and reporting tests.
- Dedicated reporting CI workflow.
- compare and compare-views CLI commands.

## [0.4.0]

### Added

- Physical-coordinate 3D surface reconstruction.
- Multi-label anatomical mesh extraction.
- Standardized anatomical camera views.
- Custom camera directions.
- Orthographic projection.
- Reusable reference-based camera plans.
- Transparent fixed and registered surface overlays.
- Optional display mesh smoothing and reduction.
- Unsigned point-to-surface distance visualization.
- Configurable shared distance colour scales.
- PNG, VTP and STL exports.
- Interactive and off-screen rendering.
- Mesh and surface-distance metadata.
- Automated 3D visualization tests.
- Dedicated 3D GitHub Actions workflow.
- visualize-3d command-line interface.

## [0.3.0]

### Added

- Standardized anatomical 2D slice extraction.
- Canonical LPS orientation handling.
- Configurable slice sampling strategies.
- Reference-based ROI slice selection.
- CT windowing and percentile normalization.
- Segmentation contour rendering.
- Checkerboard and image fusion.
- Display intensity difference maps.
- Physical aspect ratio correction.
- Paginated slice montages.
- Reusable visualization plans.
- PNG and PDF exports.
- CSV and JSON visualization metadata.
- Synthetic visualization test data generator.
- Automated visualization tests.
- visualize-2d command-line interface.

## [0.2.0] - Quantitative Evaluation Engine

### Added

- Scalar 3D medical image input and output.
- Physical image geometry validation.
- Explicit reference-grid resampling.
- Multi-label segmentation extraction.
- Dice and IoU metrics.
- HD95 and ASSD in physical millimetres.
- Empty-mask handling.
- Single-case evaluation.
- Batch and multi-method evaluation.
- CSV and JSON reporting.
- Matched-case statistical summaries.
- Synthetic demonstration data generator.
- Automated metric validation tests.

## [0.1.0] - Initial Development

### Added

- Initial Python package structure.
- Package installation configuration.
- Basic command-line interface.
- Default configuration schema.
- Initial automated tests.
- GitHub Actions workflow.
- Repository documentation.
