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
def step_1(AXIS_X, AXIS_Z, FLANGE_R, GROOVE_HALF_ANGLE, GROOVE_LENGTH, ROOT_PHASE, ROOT_R, SHAFT_R, START_Y, before):
    _phase = math.radians(ROOT_PHASE)
    _reach = FLANGE_R - ROOT_R + SHAFT_R
    _half_width = _reach * math.tan(math.radians(GROOVE_HALF_ANGLE))
    _s = scad.make_sketch_rsketch(name='serration_groove', plane={'origin': (AXIS_X + ROOT_R * math.cos(_phase), START_Y - 1.0, AXIS_Z + ROOT_R * math.sin(_phase)), 'x_axis': (math.cos(_phase), 0.0, math.sin(_phase)), 'y_axis': (-math.sin(_phase), 0.0, math.cos(_phase))})
    for _id, _x, _y in (('root', 0.0, 0.0), ('upper', _reach, _half_width), ('lower', _reach, -_half_width)):
        _s = scad.add_point_rsketch(sketch=_s, point_id=_id, x=_x, y=_y)
    _s = scad.add_line_rsketch(sketch=_s, entity_id='upper_flank', start='root', end='upper')
    _s = scad.add_line_rsketch(sketch=_s, entity_id='outside', start='upper', end='lower')
    _s = scad.add_line_rsketch(sketch=_s, entity_id='lower_flank', start='lower', end='root')
    _s = scad.constrain_fix_rsketch(sketch=_s, target='root')
    _s = scad.constrain_vertical_rsketch(sketch=_s, line='outside')
    _s = scad.constrain_equal_length_rsketch(sketch=_s, a='upper_flank', b='lower_flank')
    _s = scad.constrain_distance_x_rsketch(sketch=_s, a='root', b='upper', value=_reach)
    _s = scad.constrain_distance_y_rsketch(sketch=_s, a='root', b='upper', value=_half_width)
    _face = scad.make_face_from_sketch_rface(sketch=_s, profile='upper_flank', require_fully_constrained=True)
    _tool = scad.extrude_rsolid(profile=_face, direction=(0.0, 1.0, 0.0), distance=GROOVE_LENGTH + 1.0)
    _tools = scad.radial_pattern_rsolidlist(shape=_tool, center=(AXIS_X, START_Y, AXIS_Z), axis=(0.0, 1.0, 0.0), count=64, total_rotation_angle=360.0)
    s1 = scad.cut_rsolid(before, _tools)
    return (s1,)

def step_2(AXIS_X, AXIS_Z, BORE_R, LENGTH, START_Y, s1):
    _tool = scad.make_cylinder_rsolid(radius=BORE_R, height=LENGTH + 4.0, bottom_face_center=(AXIS_X, START_Y - 2.0, AXIS_Z), axis=(0.0, 1.0, 0.0))
    s2 = scad.cut_rsolid(s1, _tool)
    return (s2,)

def step_3(AXIS_X, AXIS_Z, CROSS_ANGLE, CROSS_R, FLANGE_LENGTH, FLANGE_R, LENGTH, START_Y, s2):
    _a = math.radians(CROSS_ANGLE)
    _direction = (math.cos(_a), 0.0, math.sin(_a))
    _tool = scad.make_cylinder_rsolid(radius=CROSS_R, height=FLANGE_R + 2.0, bottom_face_center=(AXIS_X - (FLANGE_R + 1.0) * _direction[0], START_Y + LENGTH - FLANGE_LENGTH / 2, AXIS_Z - (FLANGE_R + 1.0) * _direction[2]), axis=_direction)
    after = scad.cut_rsolid(s2, _tool)
    return (after,)
```

Image 1 shows `before`. Image 2 shows four candidate results A-D. Each image shows the part in panels: two opposite isometric views (camera at +X,-Y,+Z, then at -X,+Y,-Z; Z up), an X-ray wireframe from the first view's direction (visible edges solid, hidden edges dashed) and, when the change is small, a DETAIL panel that zooms on the orange box drawn in one of the views. All images in this question share the same scale, framing and zoom box.
Which candidate is `after`, the result of applying all 3 operations to `before`?

## Files

- Image 1: `/workspace/inputs/image1.png`
- Image 2: `/workspace/inputs/image2.png`

## Answer

Write a single letter (A, B, C or D) to `/workspace/answer.txt`.
