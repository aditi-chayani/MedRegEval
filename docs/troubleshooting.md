# Troubleshooting

## Command Not Found

Activate the virtual environment and reinstall
MedRegEval using an editable installation.

## Geometry Mismatch

Verify image size, spacing, origin and direction.

Do not resample images simply to suppress an error
when physical alignment is uncertain.

## Missing Optional Dependencies

Install the required optional dependency group.

## Undefined Surface Distances

Surface distance metrics are undefined when either
required anatomical surface is empty.

## 3D Rendering Errors

Check PyVista, VTK and the graphics environment.

Successful imports do not guarantee successful rendering.

## Statistical Tests Not Available

Check the number of matched cases and the presence
of valid metric observations.

## Output Directory Already Exists

Choose a new experiment output directory.

Existing research results are protected from
accidental replacement.