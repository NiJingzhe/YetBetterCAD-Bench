# Predict the result of 3 CAD operations

The code uses the SimpleCADAPI Python SDK (`scad`); `before` is the solid before the operation(s) and `after` is the resulting solid.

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

Operations, applied in order: `step_1` takes `before`, each step takes the previous step's result, and `step_3` returns `after`.
```python
def step_1(FLANGE_LENGTH, LENGTH, NECK_LENGTH, NECK_R, SHAFT_R, START_Y, TRANSITION_LENGTH, before):
    _shoulder_y = START_Y + LENGTH - FLANGE_LENGTH - NECK_LENGTH
    _cap = ql.faces().where(ql.and_(ql.prop('geom.type', '==', 'PLANE'), ql.prop('geom.normal.y', '>', 0.999), ql.prop('geom.center.y', '>', _shoulder_y - 0.01), ql.prop('geom.center.y', '<', _shoulder_y + 0.01)))
    _shaft = ql.faces().where(ql.prop('geom.type', '==', 'CYLINDER'))
    _edges = _cap.shared_boundary(_shaft, to_kind='edge').exactly(1).resolve(before)
    s1 = scad.chamfer_rsolid(solid=before, edges=_edges, distance=SHAFT_R - NECK_R, angle=math.degrees(math.atan(TRANSITION_LENGTH / (SHAFT_R - NECK_R))), reference_direction=(0.0, 1.0, 0.0))
    return (s1,)

def step_2(AXIS_X, AXIS_Z, FLANGE_LENGTH, LENGTH, NECK_LENGTH, NECK_R, START_Y, s1):
    _tool = scad.make_cylinder_rsolid(radius=NECK_R, height=NECK_LENGTH + 0.05, bottom_face_center=(AXIS_X, START_Y + LENGTH - FLANGE_LENGTH - NECK_LENGTH - 0.05, AXIS_Z), axis=(0.0, 1.0, 0.0))
    s2 = scad.union_rsolid(s1, _tool)
    return (s2,)

def step_3(AXIS_X, AXIS_Z, FLANGE_LENGTH, FLANGE_R, LENGTH, START_Y, s2):
    _tool = scad.make_cylinder_rsolid(radius=FLANGE_R, height=FLANGE_LENGTH, bottom_face_center=(AXIS_X, START_Y + LENGTH - FLANGE_LENGTH, AXIS_Z), axis=(0.0, 1.0, 0.0))
    after = scad.union_rsolid(s2, _tool)
    return (after,)
```

Image 1 shows `before`. Image 2 shows four candidate results A-D. Each image shows the part in panels: two opposite isometric views (camera at +X,-Y,+Z, then at -X,+Y,-Z; Z up), an X-ray wireframe from the first view's direction (visible edges solid, hidden edges dashed) and, when the change is small, a DETAIL panel that zooms on the orange box drawn in one of the views. All images in this question share the same scale, framing and zoom box.
Which candidate is `after`, the result of applying all 3 operations to `before`?

## Files

- Image 1: `/workspace/inputs/image1.png`
- Image 2: `/workspace/inputs/image2.png`

## Answer

Write a single letter (A, B, C or D) to `/workspace/answer.txt`.
