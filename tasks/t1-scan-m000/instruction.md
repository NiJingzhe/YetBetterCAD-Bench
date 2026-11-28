# Scan to CAD

A machined part was scanned on a turntable with a structured-light 3D scanner. Rebuild it as a solid CAD model.

## Input

`/workspace/inputs/scan.ply` is a binary little-endian PLY point cloud with 40000 points. Each vertex has:

- `x`, `y`, `z` (float32, millimetres)
- `nx`, `ny`, `nz` (float32, surface normal pointing toward the sensor)
- `view` (int16, index of the sensor position that captured it)

Like a real scan, it has holes where the sensor could not see (deep pockets, narrow gaps, hidden faces), dropped points at sharp edges, and a little measurement noise.

## Output

Write the reconstructed part as a STEP file to `/workspace/answer.step`.

- Keep the scan's coordinate system and units (mm). Do not move, rotate or scale the part.
- The file must contain closed solid geometry, not just surfaces.

## Tools

Python 3 with CadQuery 2.8 (OpenCASCADE), NumPy and SciPy are installed.

## Scoring

`reward = IoU^4 x (0.5 + 0.5 x topology)`. IoU is the voxel volume IoU between your solid and the reference, computed in place (no re-alignment). Topology compares the B-rep structure (face, edge, vertex and solid counts and the mix of surface types), so a bounding box scores close to 0.
