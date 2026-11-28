# Identify a CAD operation

The code uses the SimpleCADAPI Python SDK (`scad`); `before` is the solid before this operation and the function returns the new solid `after`.

Parameters:
```python
def _():
    # ---- params ----
    HALF_X = scad.var("half_x", 152.4, unit="mm", comment="Outer half-length at the flange datum")
    HALF_Z = scad.var("half_z", 107.95, unit="mm", comment="Outer half-width at the flange datum")
    DEPTH = scad.var("depth", 120.65, unit="mm", comment="External depth below flange datum")
    FLOOR_T = scad.var("floor_t", 5.08, unit="mm", comment="Back wall thickness")
    WALL_T = scad.var("wall_t", 9.5173, unit="mm", comment="Normal wall thickness")
    DRAFT = scad.var("draft", 1.0, unit="deg", comment="Main wall and mounting pad draft")
    FLANGE_H = scad.var("flange_h", 12.7, unit="mm", comment="Height of flared mouth")
    FLARE = scad.var("flare", 15.0, unit="deg", comment="External flange flare")
    DIAGONAL = scad.var("diagonal", 216.0425, unit="mm", comment="Inner diagonal X plus Z intercept at datum")
    LEDGE_Y = scad.var("ledge_y", -104.14, unit="mm", comment="Corner mounting ledge elevation")
    POST_X = scad.var("post_x", 107.95, unit="mm", comment="Corner ledge hole half-spacing X")
    POST_Z = scad.var("post_z", 82.55, unit="mm", comment="Corner ledge hole half-spacing Z")
    POST_R = scad.var("post_r", 12.7, unit="mm", comment="Radius of corner ledge at its top")
    PAD_X = scad.var("pad_x", 120.65, unit="mm", comment="Back mounting pad half-spacing X")
    PAD_Z = scad.var("pad_z", 81.28, unit="mm", comment="Back mounting pad half-spacing Z")
    PAD_W = scad.var("pad_w", 25.4, unit="mm", comment="Square mounting pad width")
    PAD_H = scad.var("pad_h", 2.54, unit="mm", comment="Back mounting pad projection")
    MOUNT_R = scad.var("mount_r", 3.5687, unit="mm", comment="Mounting clearance hole radius")
    COUNTER_R = scad.var("counter_r", 5.5563, unit="mm", comment="Interior mounting counterbore radius")
    DRILL_R = scad.var("drill_r", 3.175, unit="mm", comment="Blind screw drilling radius")
    DRILL_DEPTH = scad.var("drill_depth", 7.62, unit="mm", comment="Straight depth of blind drilling and counterbores")
    DRILL_ANGLE = scad.var("drill_angle", 59.0, unit="deg", comment="Drill tip half-angle")
    LID_X = scad.var("lid_x", 142.875, unit="mm", comment="Lid screw half-spacing X")
    LID_Z = scad.var("lid_z", 98.425, unit="mm", comment="Lid screw half-spacing Z")
    GROOVE_X = scad.var("groove_x", 139.192, unit="mm", comment="Gasket arc center envelope X")
    GROOVE_Z = scad.var("groove_z", 94.742, unit="mm", comment="Gasket arc center envelope Z")
    GROOVE_CLIP = scad.var("groove_clip", 23.109, unit="mm", comment="Gasket diagonal center offset")
    GROOVE_IN_R = scad.var("groove_in_r", 7.1214, unit="mm", comment="Inner gasket arc radius at opening")
    GROOVE_OUT_R = scad.var("groove_out_r", 11.9286, unit="mm", comment="Outer gasket arc radius at opening")
    GROOVE_DEPTH = scad.var("groove_depth", 2.6416, unit="mm", comment="Gasket groove depth")
    GROOVE_DRAFT = scad.var("groove_draft", 2.0, unit="deg", comment="Gasket groove wall draft")
    SIDE_R = scad.var("side_r", 11.1125, unit="mm", comment="Left wall bore radius")
    SIDE_Y = scad.var("side_y", -75.692, unit="mm", comment="Left wall bore row elevation")
    SIDE_PITCH = scad.var("side_pitch", 47.625, unit="mm", comment="Left wall bore pitch")
    PORT_R = scad.var("port_r", 7.5413, unit="mm", comment="Opposed wall port radius")
    PORT_Y = scad.var("port_y", -78.1022, unit="mm", comment="Opposed wall port elevation")
    PORT_START = scad.var("port_start", 17.6, unit="mm", comment="First negative-Z port X")
    PORT_PITCH = scad.var("port_pitch", 44.0, unit="mm", comment="Port pair pitch")
    PORT_STAGGER = scad.var("port_stagger", 22.0, unit="mm", comment="Opposed port pair stagger")
    SMALL_R = scad.var("small_r", 2.1971, unit="mm", comment="Small wall mounting holes")
    SMALL_X = scad.var("small_x", -102.87, unit="mm", comment="Small hole pattern first X")
    SMALL_DX = scad.var("small_dx", 31.75, unit="mm", comment="Small hole pattern X pitch")
    SMALL_V = scad.var("small_v", -36.83, unit="mm", comment="Small hole first coordinate along wall")
    SMALL_DV = scad.var("small_dv", 24.13, unit="mm", comment="Small hole pitch along wall")
    GROOVE_R = scad.var("groove_r", 0.4318, unit="mm", comment="Gasket floor edge radius")
    INNER_R = scad.var("inner_r", 1.524, unit="mm", comment="Internal casting edge radius")
    OUTER_R = scad.var("outer_r", 3.048, unit="mm", comment="External casting edge radius")
    JUNCTION_R = scad.var("junction_r", 3.0249, unit="mm", comment="Flange blend junction radius")
    return COUNTER_R, DEPTH, DIAGONAL, DRAFT, DRILL_ANGLE, DRILL_DEPTH, DRILL_R, FLANGE_H, FLARE, FLOOR_T, GROOVE_CLIP, GROOVE_DEPTH, GROOVE_DRAFT, GROOVE_IN_R, GROOVE_OUT_R, GROOVE_R, GROOVE_X, GROOVE_Z, HALF_X, HALF_Z, INNER_R, JUNCTION_R, LEDGE_Y, LID_X, LID_Z, MOUNT_R, OUTER_R, PAD_H, PAD_W, PAD_X, PAD_Z, PORT_PITCH, PORT_R, PORT_STAGGER, PORT_START, PORT_Y, POST_R, POST_X, POST_Z, SIDE_PITCH, SIDE_R, SIDE_Y, SMALL_DV, SMALL_DX, SMALL_R, SMALL_V, SMALL_X, WALL_T

def _(external_casting_rounds):
    model = scad.Part(part_id="model", body=external_casting_rounds)
    return (model,)

# helper functions
def polygon_face(name, points, level):
    """Dimensioned polygon in the enclosure's XZ section."""
    _s = scad.make_sketch_rsketch(name=name, plane={"origin": (0.0, level, 0.0), "x_axis": (1.0, 0.0, 0.0), "y_axis": (0.0, 0.0, 1.0)})
    for _i, (_u, _v) in enumerate(points):
        _s = scad.add_point_rsketch(sketch=_s, point_id=f"p{_i}", x=_u, y=_v)
    for _i in range(len(points)):
        _s = scad.add_line_rsketch(sketch=_s, entity_id=f"e{_i}", start=f"p{_i}", end=f"p{(_i + 1) % len(points)}")
    _s = scad.constrain_fix_rsketch(sketch=_s, target="p0")
    if len(points) == 4:
        for _i in (0, 2):
            _s = scad.constrain_horizontal_rsketch(sketch=_s, line=f"e{_i}")
        for _i in (1, 3):
            _s = scad.constrain_vertical_rsketch(sketch=_s, line=f"e{_i}")
        _s = scad.constrain_length_rsketch(sketch=_s, line="e0", value=points[1][0] - points[0][0])
        _s = scad.constrain_length_rsketch(sketch=_s, line="e1", value=points[2][1] - points[1][1])
    else:
        for _i in range(1, len(points)):
            _dx = points[_i][0] - points[_i - 1][0]
            _dy = points[_i][1] - points[_i - 1][1]
            if abs(float(_dy)) < 1e-8:
                _s = scad.constrain_horizontal_rsketch(sketch=_s, line=f"e{_i - 1}")
                _s = scad.constrain_distance_x_rsketch(sketch=_s, a="p0", b=f"p{_i}", value=points[_i][0] - points[0][0])
            elif abs(float(_dx)) < 1e-8:
                _s = scad.constrain_vertical_rsketch(sketch=_s, line=f"e{_i - 1}")
                _s = scad.constrain_distance_y_rsketch(sketch=_s, a="p0", b=f"p{_i}", value=points[_i][1] - points[0][1])
            else:
                _s = scad.constrain_distance_x_rsketch(sketch=_s, a="p0", b=f"p{_i}", value=points[_i][0] - points[0][0])
                _s = scad.constrain_distance_y_rsketch(sketch=_s, a="p0", b=f"p{_i}", value=points[_i][1] - points[0][1])
    return scad.make_face_from_sketch_rface(sketch=_s, profile="e0", require_fully_constrained=True)
```

Image 1 shows `before`, image 2 shows `after`. Each image shows the part in four panels: two opposite isometric views (camera at +X,-Y,+Z, then at -X,+Y,-Z; Z up), an X-ray wireframe from the first view's direction (visible edges solid, hidden edges dashed), and a DETAIL panel that zooms on the orange box drawn in one of the views. All images in this question share the same scale, framing and zoom box.

Which operation turns `before` into `after`?

Option A:
```python
def step(DEPTH, DRAFT, FLANGE_H, FLOOR_T, HALF_X, HALF_Z, WALL_T, before):
    _slope = math.tan(math.radians(DRAFT))
    _wall = WALL_T / math.cos(math.radians(DRAFT))
    _y = -DEPTH + FLOOR_T
    _a = HALF_X - _wall + _y * _slope
    _h = HALF_Z - _wall + _y * _slope
    _d = HALF_X + math.sqrt(2.0) * _y * _slope
    _face = polygon_face(name='cavity_octagon', points=[(-_a, -(_d - _a)), (-(_d - _h), -_h), (_d - _h, -_h), (_a, -(_d - _a)), (_a, _d - _a), (_d - _h, _h), (-(_d - _h), _h), (-_a, _d - _a)], level=_y)
    _tool = scad.extrude_taper_rsolid(profile=_face, vector=(0.0, FLANGE_H + 3.0 - _y, 0.0), taper=-DRAFT)
    after = scad.cut_rsolid(before, _tool)
    return (after,)
```

Option B:
```python
def step(DEPTH, DIAGONAL, DRAFT, FLANGE_H, FLOOR_T, HALF_X, HALF_Z, WALL_T, before):
    _slope = math.tan(math.radians(DRAFT))
    _wall = WALL_T / math.cos(math.radians(DRAFT))
    _y = -DEPTH + FLOOR_T
    _a = HALF_X - _wall + _y * _slope
    _h = HALF_Z - _wall + _y * _slope
    _d = DIAGONAL + math.sqrt(2.0) * _y * _slope
    _face = polygon_face(name='cavity_octagon', points=[(-_a, -(_d - _a)), (-(_d - _h), -_h), (_d - _h, -_h), (_a, -(_d - _a)), (_a, _d - _a), (_d - _h, _h), (-(_d - _h), _h), (-_a, _d - _a)], level=_y)
    _tool = scad.extrude_taper_rsolid(profile=_face, vector=(0.0, FLANGE_H + 3.0 - _y, 0.0), taper=-DRAFT)
    after = scad.union_rsolid(before, _tool)
    return (after,)
```

Option C:
```python
def step(DEPTH, DIAGONAL, DRAFT, FLANGE_H, FLOOR_T, HALF_X, HALF_Z, WALL_T, before):
    _slope = math.tan(math.radians(DRAFT))
    _wall = WALL_T / math.cos(math.radians(DRAFT))
    _y = -DEPTH + FLOOR_T
    _a = HALF_X - _wall + _y * _slope
    _h = HALF_Z - _wall + _y * _slope
    _d = DIAGONAL + math.sqrt(2.0) * _y * _slope
    _face = polygon_face(name='cavity_octagon', points=[(-_a, -(_d - _a)), (-(_d - _h), -_h), (_d - _h, -_h), (_a, -(_d - _a)), (_a, _d - _a), (_d - _h, _h), (-(_d - _h), _h), (-_a, _d - _a)], level=_y)
    _tool = scad.extrude_taper_rsolid(profile=_face, vector=(0.0, FLANGE_H + 3.0 - _y, 0.0), taper=-DRAFT)
    after = scad.cut_rsolid(before, _tool)
    return (after,)
```

Option D:
```python
def step(DEPTH, DIAGONAL, DRAFT, FLANGE_H, FLOOR_T, GROOVE_X, HALF_X, WALL_T, before):
    _slope = math.tan(math.radians(DRAFT))
    _wall = WALL_T / math.cos(math.radians(DRAFT))
    _y = -DEPTH + FLOOR_T
    _a = HALF_X - _wall + _y * _slope
    _h = GROOVE_X - _wall + _y * _slope
    _d = DIAGONAL + math.sqrt(2.0) * _y * _slope
    _face = polygon_face(name='cavity_octagon', points=[(-_a, -(_d - _a)), (-(_d - _h), -_h), (_d - _h, -_h), (_a, -(_d - _a)), (_a, _d - _a), (_d - _h, _h), (-(_d - _h), _h), (-_a, _d - _a)], level=_y)
    _tool = scad.extrude_taper_rsolid(profile=_face, vector=(0.0, FLANGE_H + 3.0 - _y, 0.0), taper=-DRAFT)
    after = scad.cut_rsolid(before, _tool)
    return (after,)
```

## Files

- Image 1: `/workspace/inputs/image1.png`
- Image 2: `/workspace/inputs/image2.png`

## Answer

Write a single letter (A, B, C or D) to `/workspace/answer.txt`.
