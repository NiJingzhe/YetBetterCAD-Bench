# Identify a CAD operation

The code uses the SimpleCADAPI Python SDK (`scad`); `before` is the solid before this operation and the function returns the new solid `after`.

Parameters:
```python
def _():
    # ---- params ----
    BACK_X = scad.var("back_x", -16.0, unit="mm", comment="Rear datum")
    FRONT_X = scad.var("front_x", -3.0, unit="mm", comment="Front wall datum and foot rear corner centres")
    BODY_HALF = scad.var("body_half", 6.0, unit="mm", comment="Symmetric main body half width")
    CORNER_FLAT = scad.var("corner_flat", 2.0, unit="mm", comment="45 degree corner setback")
    BODY_BASE = scad.var("body_base", 8.5, unit="mm", comment="Main extrusion base")
    TOP_Z = scad.var("top_z", 36.0, unit="mm", comment="Top rim")
    SLOPE_SUM = scad.var("slope_sum", 2.5, unit="mm", comment="Underside datum x plus z")
    FOOT_Z = scad.var("foot_z", 7.0, unit="mm", comment="Mounting foot bottom")
    FOOT_TOP = scad.var("foot_top", 18.0, unit="mm", comment="Mounting foot top")
    FOOT_LENGTH = scad.var("foot_length", 10.0, unit="mm", comment="Foot overall length")
    FOOT_HALF = scad.var("foot_half", 4.0, unit="mm", comment="Foot half width")
    ROUND_R = scad.var("round_r", 3.0, unit="mm", comment="Foot and cavity corner radius")
    BODY_R = scad.var("body_r", 2.0, unit="mm", comment="Main body edge radius")
    RIM_CH = scad.var("rim_ch", 1.0, unit="mm", comment="Rim and underside chamfer")
    FOOT_CH = scad.var("foot_ch", 1.5, unit="mm", comment="Mounting foot chamfer")
    FLOOR_CH = scad.var("floor_ch", 1.414, unit="mm", comment="Pocket valley chamfer")
    POCKET_X = scad.var("pocket_x", -9.6677, unit="mm", comment="Pocket centre along x")
    POCKET_W = scad.var("pocket_w", 9.6, unit="mm", comment="Pocket width along x")
    POCKET_HALF = scad.var("pocket_half", 4.5, unit="mm", comment="Pocket half width along y")
    FLOOR_Z = scad.var("floor_z", 18.055, unit="mm", comment="Sharp outer V floor height; the inset is one step lower")
    FLOOR_STEP = scad.var("floor_step", 0.3, unit="mm", comment="Inset floor relief width and depth")
    WING_START = scad.var("wing_start", 25.0, unit="mm", comment="Wing lower elevation")
    WING_HEIGHT = scad.var("wing_height", 9.0, unit="mm", comment="Wing vertical height")
    WING_FRONT = scad.var("wing_front", 2.5, unit="mm", comment="Wing front datum")
    WING_HALF = scad.var("wing_half", 8.5, unit="mm", comment="Overall half width across wings")
    WING_DIAG = scad.var("wing_diag", -19.1, unit="mm", comment="Rear wing diagonal x minus absolute y")
    WING_R = scad.var("wing_r", 6.0, unit="mm", comment="Wing outer rear bend")
    EDGE_R = scad.var("edge_r", 1.0, unit="mm", comment="Wing exposed edge rounding")
    SLOT_BACK = scad.var("slot_back", -2.9, unit="mm", comment="Wing slot back wall")
    SLOT_DEPTH = scad.var("slot_depth", 0.45, unit="mm", comment="Wing slot normal depth")
    SLOT_BOTTOM = scad.var("slot_bottom", 25.5, unit="mm", comment="Wing slot bottom")
    SLOT_TOP = scad.var("slot_top", 32.2, unit="mm", comment="Wing slot top")
    SLOT_BEVEL = scad.var("slot_bevel", 0.4, unit="mm", comment="Wing slot mouth bevel")
    HOLE_R = scad.var("hole_r", 0.75, unit="mm", comment="Front and rear small bores")
    HOLE_LOW = scad.var("hole_low", 23.0, unit="mm", comment="Lower paired bore elevation")
    HOLE_PITCH = scad.var("hole_pitch", 9.0, unit="mm", comment="Vertical bore spacing")
    BORE_STOP = scad.var("bore_stop", -4.67, unit="mm", comment="Front bore end and connecting recess floor")
    RECESS_X = scad.var("recess_x", -4.87, unit="mm", comment="Connecting recess opening datum")
    RECESS_HALF = scad.var("recess_half", 1.0, unit="mm", comment="Connecting recess half width")
    RECESS_BOTTOM = scad.var("recess_bottom", 22.0, unit="mm", comment="Connecting recess lower edge")
    RECESS_HEIGHT = scad.var("recess_height", 11.0, unit="mm", comment="Connecting recess height")
    FOOT_BORE_R = scad.var("foot_bore_r", 1.18, unit="mm", comment="Vertical mounting bore")
    return BACK_X, FRONT_X, BODY_HALF, CORNER_FLAT, BODY_BASE, TOP_Z, SLOPE_SUM, FOOT_Z, FOOT_TOP, FOOT_LENGTH, FOOT_HALF, ROUND_R, BODY_R, RIM_CH, FOOT_CH, FLOOR_CH, POCKET_X, POCKET_W, POCKET_HALF, FLOOR_Z, FLOOR_STEP, WING_START, WING_HEIGHT, WING_FRONT, WING_HALF, WING_DIAG, WING_R, EDGE_R, SLOT_BACK, SLOT_DEPTH, SLOT_BOTTOM, SLOT_TOP, SLOT_BEVEL, HOLE_R, HOLE_LOW, HOLE_PITCH, BORE_STOP, RECESS_X, RECESS_HALF, RECESS_BOTTOM, RECESS_HEIGHT, FOOT_BORE_R

def _(wing_edge_rounds):
    model = scad.Part(part_id="model", body=wing_edge_rounds)
    return (model,)

# helper functions
def polygon_face(name, points, origin, x_axis, y_axis):
    """A dimensioned chain anchored to its sketch datum."""
    _s = scad.make_sketch_rsketch(name=name, plane={"origin": origin, "x_axis": x_axis, "y_axis": y_axis})
    for _i, (_x, _y) in enumerate(points):
        _s = scad.add_point_rsketch(sketch=_s, point_id=f"p{_i}", x=_x, y=_y)
    for _i in range(len(points)):
        _s = scad.add_line_rsketch(sketch=_s, entity_id=f"e{_i}", start=f"p{_i}", end=f"p{(_i + 1) % len(points)}")
    _s = scad.constrain_fix_rsketch(sketch=_s, target="p0")
    for _i in range(1, len(points)):
        _dx = points[_i][0] - points[_i - 1][0]
        _dy = points[_i][1] - points[_i - 1][1]
        if abs(float(_dx)) < 0.000001:
            _s = scad.constrain_vertical_rsketch(sketch=_s, line=f"e{_i - 1}")
        else:
            _s = scad.constrain_distance_x_rsketch(sketch=_s, a=f"p{_i - 1}", b=f"p{_i}", value=_dx)
        if abs(float(_dy)) < 0.000001:
            _s = scad.constrain_horizontal_rsketch(sketch=_s, line=f"e{_i - 1}")
        else:
            _s = scad.constrain_distance_y_rsketch(sketch=_s, a=f"p{_i - 1}", b=f"p{_i}", value=_dy)
    return scad.make_face_from_sketch_rface(sketch=_s, profile="e0", require_fully_constrained=True)

def rounded_rectangle(name, cx, width, half_height, radius, z):
    """Symmetric rounded outline with tangent arcs and equal opposite sides."""
    _s = scad.make_sketch_rsketch(name=name, plane={"origin": (0, 0, z), "x_axis": (1, 0, 0), "y_axis": (0, 1, 0)})
    _left, _right = cx - width / 2, cx + width / 2
    _p = [(_left + radius, -half_height), (_right - radius, -half_height), (_right, -half_height + radius), (_right, half_height - radius), (_right - radius, half_height), (_left + radius, half_height), (_left, half_height - radius), (_left, -half_height + radius)]
    for _i, (_x, _y) in enumerate(_p):
        _s = scad.add_point_rsketch(sketch=_s, point_id=f"p{_i}", x=_x, y=_y)
    for _i, (_x, _y) in enumerate([(_right - radius, -half_height + radius), (_right - radius, half_height - radius), (_left + radius, half_height - radius), (_left + radius, -half_height + radius)]):
        _s = scad.add_point_rsketch(sketch=_s, point_id=f"c{_i}", x=_x, y=_y)
    for _i in range(8):
        if _i % 2 == 0:
            _s = scad.add_line_rsketch(sketch=_s, entity_id=f"e{_i}", start=f"p{_i}", end=f"p{_i + 1}")
        else:
            _s = scad.add_arc_rsketch(sketch=_s, entity_id=f"e{_i}", start=f"p{_i}", end=f"p{(_i + 1) % 8}", center=f"c{_i // 2}")
    _s = scad.constrain_fix_rsketch(sketch=_s, target="p0")
    for _i in (0, 4):
        _s = scad.constrain_horizontal_rsketch(sketch=_s, line=f"e{_i}")
    for _i in (2, 6):
        _s = scad.constrain_vertical_rsketch(sketch=_s, line=f"e{_i}")
    _s = scad.constrain_length_rsketch(sketch=_s, line="e0", value=width - 2 * radius)
    _s = scad.constrain_length_rsketch(sketch=_s, line="e2", value=2 * (half_height - radius))
    _s = scad.constrain_equal_length_rsketch(sketch=_s, a="e0", b="e4")
    _s = scad.constrain_equal_length_rsketch(sketch=_s, a="e2", b="e6")
    for _i in (1, 3, 5, 7):
        _s = scad.constrain_tangent_rsketch(sketch=_s, a=f"e{_i}", b=f"e{_i - 1}", at_a="start")
        _s = scad.constrain_tangent_rsketch(sketch=_s, a=f"e{_i}", b=f"e{(_i + 1) % 8}", at_a="end")
        _s = scad.constrain_radius_rsketch(sketch=_s, circle=f"e{_i}", value=radius)
    return scad.make_face_from_sketch_rface(sketch=_s, profile="e0", require_fully_constrained=True)
```

Image 1 shows `before`, image 2 shows `after`. Each image shows the part in four panels: two opposite isometric views (camera at +X,-Y,+Z, then at -X,+Y,-Z; Z up), an X-ray wireframe from the first view's direction (visible edges solid, hidden edges dashed), and a DETAIL panel that zooms on the orange box drawn in one of the views. All images in this question share the same scale, framing and zoom box.

Which operation turns `before` into `after`?

Option A:
```python
def step(FLOOR_Z, POCKET_HALF, POCKET_W, POCKET_X, ROUND_R, TOP_Z, before):
    _points = [(-POCKET_HALF, FLOOR_Z + POCKET_HALF), (0, FLOOR_Z), (POCKET_HALF, FLOOR_Z + POCKET_HALF), (POCKET_HALF, TOP_Z + 2), (-POCKET_HALF, TOP_Z + 2)]
    _face = polygon_face(name='cavity_v_floor', points=_points, origin=(POCKET_X - POCKET_W / 2, 0, 0), x_axis=(0, 1, 0), y_axis=(0, 0, 1))
    _tool = scad.extrude_rsolid(profile=_face, direction=(1, 0, 0), distance=POCKET_W)
    _face = rounded_rectangle(name='cavity_outline', cx=POCKET_X, width=POCKET_W, half_height=POCKET_HALF, radius=ROUND_R, z=FLOOR_Z)
    _envelope = scad.extrude_rsolid(profile=_face, direction=(0, 0, 1), distance=TOP_Z - FLOOR_Z + 2)
    _tool = scad.intersect_rsolid(_tool, _envelope)
    after = scad.cut_rsolid(before, _tool)
    return (after,)
```

Option B:
```python
def step(FLOOR_Z, POCKET_HALF, POCKET_W, POCKET_X, ROUND_R, TOP_Z, before):
    _points = [(-POCKET_HALF, FLOOR_Z + POCKET_HALF), (0, FLOOR_Z), (POCKET_HALF, FLOOR_Z + POCKET_HALF), (POCKET_HALF, TOP_Z + 2), (-POCKET_HALF, TOP_Z + 2)]
    _face = polygon_face(name='cavity_v_floor', points=_points, origin=(POCKET_X - POCKET_W / 2, 0, 0), x_axis=(0, 1, 0), y_axis=(0, 0, 1))
    _tool = scad.extrude_rsolid(profile=_face, direction=(1, 0, 0), distance=POCKET_W)
    _face = rounded_rectangle(name='cavity_outline', cx=POCKET_X, width=POCKET_W, half_height=POCKET_HALF, radius=ROUND_R, z=FLOOR_Z)
    _envelope = scad.extrude_rsolid(profile=_face, direction=(0, 0, 1), distance=TOP_Z - FLOOR_Z + 2)
    _tool = scad.intersect_rsolid(_tool, _envelope)
    after = scad.union_rsolid(before, _tool)
    return (after,)
```

Option C:
```python
def step(FLOOR_Z, POCKET_HALF, POCKET_W, POCKET_X, ROUND_R, SLOT_BOTTOM, TOP_Z, before):
    _points = [(-POCKET_HALF, FLOOR_Z + POCKET_HALF), (0, FLOOR_Z), (POCKET_HALF, FLOOR_Z + POCKET_HALF), (POCKET_HALF, TOP_Z + 2), (-POCKET_HALF, SLOT_BOTTOM + 2)]
    _face = polygon_face(name='cavity_v_floor', points=_points, origin=(POCKET_X - POCKET_W / 2, 0, 0), x_axis=(0, 1, 0), y_axis=(0, 0, 1))
    _tool = scad.extrude_rsolid(profile=_face, direction=(1, 0, 0), distance=POCKET_W)
    _face = rounded_rectangle(name='cavity_outline', cx=POCKET_X, width=POCKET_W, half_height=POCKET_HALF, radius=ROUND_R, z=FLOOR_Z)
    _envelope = scad.extrude_rsolid(profile=_face, direction=(0, 0, 1), distance=TOP_Z - FLOOR_Z + 2)
    _tool = scad.intersect_rsolid(_tool, _envelope)
    after = scad.cut_rsolid(before, _tool)
    return (after,)
```

Option D:
```python
def step(FLOOR_Z, POCKET_HALF, POCKET_W, POCKET_X, ROUND_R, SLOT_BOTTOM, TOP_Z, before):
    _points = [(-POCKET_HALF, FLOOR_Z + POCKET_HALF), (0, FLOOR_Z), (POCKET_HALF, FLOOR_Z + POCKET_HALF), (POCKET_HALF, SLOT_BOTTOM + 2), (-POCKET_HALF, TOP_Z + 2)]
    _face = polygon_face(name='cavity_v_floor', points=_points, origin=(POCKET_X - POCKET_W / 2, 0, 0), x_axis=(0, 1, 0), y_axis=(0, 0, 1))
    _tool = scad.extrude_rsolid(profile=_face, direction=(1, 0, 0), distance=POCKET_W)
    _face = rounded_rectangle(name='cavity_outline', cx=POCKET_X, width=POCKET_W, half_height=POCKET_HALF, radius=ROUND_R, z=FLOOR_Z)
    _envelope = scad.extrude_rsolid(profile=_face, direction=(0, 0, 1), distance=TOP_Z - FLOOR_Z + 2)
    _tool = scad.intersect_rsolid(_tool, _envelope)
    after = scad.cut_rsolid(before, _tool)
    return (after,)
```

## Files

- Image 1: `/workspace/inputs/image1.png`
- Image 2: `/workspace/inputs/image2.png`

## Answer

Write a single letter (A, B, C or D) to `/workspace/answer.txt`.
