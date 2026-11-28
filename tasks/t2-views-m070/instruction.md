# Views to CAD

Rebuild a mechanical part as a solid CAD model from a sheet of four rendered views.

## Input

`/workspace/inputs/views.png` shows the same part in four panels:

| Position | View | Camera |
| --- | --- | --- |
| top-left | FRONT | looking along +Y |
| top-right | RIGHT | looking along -X |
| bottom-left | TOP | looking along -Z (Y up on the page) |
| bottom-right | ISOMETRIC | camera at +X, -Y, +Z |

FRONT, RIGHT and TOP are orthographic and share one scale. Z is up in FRONT, RIGHT and ISOMETRIC. Dark lines are CAD edges and silhouettes; each panel has an axis triad.

The part's axis-aligned bounding box, in millimetres: min (-3966.381, -1809.433, -25.400), max (2150.991, 1466.543, 4320.000).

## Output

Write the part as a STEP file to `/workspace/answer.step`, in the same coordinate system and units (mm), with closed solid geometry.

## Tools

Python 3 with CadQuery 2.8 (OpenCASCADE), NumPy and SciPy are installed.

## Scoring

`reward = IoU^4 x (0.5 + 0.5 x topology)`. IoU is the voxel volume IoU between your solid and the reference, computed in place (no re-alignment). Topology compares the B-rep structure (face, edge, vertex and solid counts and the mix of surface types), so a bounding box scores close to 0.
