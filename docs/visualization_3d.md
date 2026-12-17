# Standardized 3D Visualization

## Overview

MedRegEval provides reproducible three-dimensional visualization of volumetric medical segmentation masks using PyVista and VTK.

The visualization engine is independent of the registration algorithm and supports configurable anatomical labels.

## Installation

Install optional 3D visualization dependencies:

`python -m pip install -e ".[viz3d]"`

## Surface Reconstruction

Segmentation surfaces are extracted using marching cubes and transformed into physical LPS coordinates using the image origin, spacing and direction matrix.

Surface meshes can be exported in VTP or STL format. VTP is recommended because it supports additional mesh attributes.

## Camera Standardization

The following anatomical views are supported:

- Anterior
- Posterior
- Left
- Right
- Superior
- Inferior
- Isometric
- Custom viewing directions

Orthographic camera settings are derived from the fixed reference segmentation and saved in a reusable JSON camera plan.

The same camera plan should be used for every registration method associated with a given reference case.

## Surface-Distance Visualization

Unsigned distances are computed from registered mesh vertices to the closest points on the fixed triangular surface.

These distances are expressed in millimetres and visualized using a shared colour scale.

Vertex-sampled surface-distance summaries are not interchangeable with the boundary-voxel HD95 and ASSD metrics implemented in the quantitative evaluation engine.

## Reproducibility

The camera plan records reference geometry bounds, camera positions, focal points, projection settings, physical magnification, rendering styles and the reference segmentation fingerprint.

Optional smoothing and mesh reduction affect display meshes only.

## Limitations

- The current implementation requires aligned scalar 3D segmentation masks.
- Automatic registration and resampling are not performed.
- Camera plans are case-specific.
- Large registered displacements may extend outside the fixed-reference camera framing.
- Rendering appearance can vary across graphics drivers and VTK versions.
- The current implementation supports surface rendering rather than CT or MRI volume rendering.
- Surface-distance maps are unsigned and directed from registered to fixed.
- STL files do not encode physical units or anatomical coordinate conventions; exported coordinates should be interpreted as LPS millimetres.

MedRegEval is intended for research use and is not a validated clinical diagnostic tool.