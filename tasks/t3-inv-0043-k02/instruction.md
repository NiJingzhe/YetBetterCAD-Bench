# Identify a CAD operation

The code uses the SimpleCADAPI Python SDK (`scad`); `before` is the solid before this operation and the function returns the new solid `after`.

Parameters:
```python
def _():
    # ---- params ----
    AXIS_X = scad.var("axis_x", 52.6104, unit="mm", comment="Sleeve axis X datum")
    AXIS_Z = scad.var("axis_z", 77.0, unit="mm", comment="Sleeve axis Z datum")
    START_Y = scad.var("start_y", 64.5, unit="mm", comment="Serrated end datum")
    LENGTH = scad.var("length", 20.0, unit="mm", comment="Overall sleeve length")
    FLANGE_LENGTH = scad.var("flange_length", 6.0, unit="mm", comment="Flange length")
    FLANGE_R = scad.var("flange_r", 5.0, unit="mm", comment="Flange outside radius")
    SHAFT_R = scad.var("shaft_r", 4.0, unit="mm", comment="Serration crest radius")
    NECK_R = scad.var("neck_r", 3.8, unit="mm", comment="Relieved neck radius")
    NECK_LENGTH = scad.var("neck_length", 0.6831, unit="mm", comment="Straight neck before flange")
    GROOVE_LENGTH = scad.var("groove_length", 13.0, unit="mm", comment="Axial length of serrations")
    ROOT_R = scad.var("root_r", 3.6707, unit="mm", comment="Sharp V groove root radius")
    ROOT_PHASE = scad.var("root_phase", 2.6, unit="deg", comment="Angular placement of first groove")
    GROOVE_HALF_ANGLE = scad.var("groove_half_angle", 30.675, unit="deg", comment="Half included V angle")
    ROOT_FILLET = scad.var("root_fillet", 0.015, unit="mm", comment="Serration root fillet")
    TRANSITION_LENGTH = scad.var("transition_length", 1.319, unit="mm", comment="Axial neck chamfer leg")
    EDGE_BEVEL = scad.var("edge_bevel", 0.25, unit="mm", comment="Flange end chamfers")
    BORE_R = scad.var("bore_r", 2.5, unit="mm", comment="Concentric bore radius")
    CROSS_R = scad.var("cross_r", 1.2295, unit="mm", comment="Radial locking hole radius")
    CROSS_ANGLE = scad.var("cross_angle", -14.275, unit="deg", comment="Cross hole direction in XZ")
    MOUTH_BEVEL = scad.var("mouth_bevel", 0.25, unit="mm", comment="Cross hole mouth chamfer")
    return AXIS_X, AXIS_Z, BORE_R, CROSS_ANGLE, CROSS_R, EDGE_BEVEL, FLANGE_LENGTH, FLANGE_R, GROOVE_HALF_ANGLE, GROOVE_LENGTH, LENGTH, MOUTH_BEVEL, NECK_LENGTH, NECK_R, ROOT_FILLET, ROOT_PHASE, ROOT_R, SHAFT_R, START_Y, TRANSITION_LENGTH

def _(cross_hole_mouth):
    model = scad.Part(part_id="model", body=cross_hole_mouth)
    return (model,)
```

Image 1 shows `before`, image 2 shows `after`. Each image shows the part in three panels: two opposite isometric views (left: camera at +X,-Y,+Z; middle: camera at -X,+Y,-Z; Z up) and an X-ray wireframe from the left view's direction (visible edges solid, hidden edges dashed). All images in this question share the same scale and framing.

Which operation turns `before` into `after`?

Option A:
```python
def step(FLANGE_LENGTH, LENGTH, NECK_LENGTH, NECK_R, SHAFT_R, START_Y, TRANSITION_LENGTH, before):
    _shoulder_y = START_Y + LENGTH - FLANGE_LENGTH - NECK_LENGTH
    _cap = ql.faces().where(ql.and_(ql.prop('geom.type', '==', 'PLANE'), ql.prop('geom.normal.y', '>', 0.999), ql.prop('geom.center.y', '>', _shoulder_y - 0.01), ql.prop('geom.center.y', '<', _shoulder_y + 0.01)))
    _shaft = ql.faces().where(ql.prop('geom.type', '==', 'CYLINDER'))
    _edges = _cap.shared_boundary(_shaft, to_kind='edge').exactly(1).resolve(before)
    after = scad.chamfer_rsolid(solid=before, edges=_edges, distance=SHAFT_R - NECK_R, angle=math.degrees(math.atan(TRANSITION_LENGTH / (SHAFT_R - NECK_R))), reference_direction=(0.0, 1.0, 0.0))
    return (after,)
```

Option B:
```python
def step(FLANGE_LENGTH, LENGTH, NECK_LENGTH, NECK_R, SHAFT_R, START_Y, TRANSITION_LENGTH, before):
    _shoulder_y = START_Y + LENGTH - FLANGE_LENGTH - NECK_LENGTH
    _cap = ql.faces().where(ql.and_(ql.prop('geom.type', '==', 'PLANE'), ql.prop('geom.normal.y', '>', 0.999), ql.prop('geom.center.y', '>', _shoulder_y - 0.01), ql.prop('geom.center.y', '<', _shoulder_y + 0.01)))
    _shaft = ql.faces().where(ql.prop('geom.type', '==', 'CYLINDER'))
    _edges = _cap.shared_boundary(_shaft, to_kind='edge').exactly(1).resolve(before)
    after = scad.chamfer_rsolid(solid=before, edges=_edges, distance=SHAFT_R - NECK_R, angle=math.degrees(math.atan(TRANSITION_LENGTH / (SHAFT_R - NECK_R))), reference_direction=(0.0, -1.0, 0.0))
    return (after,)
```

Option C:
```python
def step(FLANGE_LENGTH, LENGTH, NECK_LENGTH, NECK_R, SHAFT_R, START_Y, before):
    _shoulder_y = START_Y + LENGTH - FLANGE_LENGTH - NECK_LENGTH
    _cap = ql.faces().where(ql.and_(ql.prop('geom.type', '==', 'PLANE'), ql.prop('geom.normal.y', '>', 0.999), ql.prop('geom.center.y', '>', _shoulder_y - 0.01), ql.prop('geom.center.y', '<', _shoulder_y + 0.01)))
    _shaft = ql.faces().where(ql.prop('geom.type', '==', 'CYLINDER'))
    _edges = _cap.shared_boundary(_shaft, to_kind='edge').exactly(1).resolve(before)
    after = scad.fillet_rsolid(solid=before, edges=_edges, radius=SHAFT_R - NECK_R)
    return (after,)
```

Option D:
```python
def step(FLANGE_LENGTH, FLANGE_R, LENGTH, NECK_LENGTH, NECK_R, SHAFT_R, START_Y, TRANSITION_LENGTH, before):
    _shoulder_y = START_Y + LENGTH - FLANGE_LENGTH - NECK_LENGTH
    _cap = ql.faces().where(ql.and_(ql.prop('geom.type', '==', 'PLANE'), ql.prop('geom.normal.y', '>', 0.999), ql.prop('geom.center.y', '>', _shoulder_y - 0.01), ql.prop('geom.center.y', '<', _shoulder_y + 0.01)))
    _shaft = ql.faces().where(ql.prop('geom.type', '==', 'CYLINDER'))
    _edges = _cap.shared_boundary(_shaft, to_kind='edge').exactly(1).resolve(before)
    after = scad.chamfer_rsolid(solid=before, edges=_edges, distance=FLANGE_R - NECK_R, angle=math.degrees(math.atan(TRANSITION_LENGTH / (SHAFT_R - NECK_R))), reference_direction=(0.0, 1.0, 0.0))
    return (after,)
```

## Files

- Image 1: `/workspace/inputs/image1.png`
- Image 2: `/workspace/inputs/image2.png`

## Answer

Write a single letter (A, B, C or D) to `/workspace/answer.txt`.
