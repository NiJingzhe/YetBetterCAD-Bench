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
```

Image 1 shows `before`, image 2 shows `after`. Each image shows the part in four panels: two opposite isometric views (camera at +X,-Y,+Z, then at -X,+Y,-Z; Z up), an X-ray wireframe from the first view's direction (visible edges solid, hidden edges dashed), and a DETAIL panel that zooms on the orange box drawn in one of the views. All images in this question share the same scale, framing and zoom box.

Which operation turns `before` into `after`?

Option A:
```python
def step(BODY_HALF, WING_DIAG, WING_FRONT, WING_HALF, WING_HEIGHT, WING_START, before):
    _body = before
    for _side in (-1, 1):
        _points = [(WING_DIAG + BODY_HALF, _side * BODY_HALF), (WING_FRONT, _side * BODY_HALF), (WING_FRONT, _side * WING_HALF), (WING_DIAG + WING_HALF, _side * WING_HALF)]
        _face = polygon_face(name=f'wing_{_side}', points=_points, origin=(0, 0, WING_START), x_axis=(1, 0, 0), y_axis=(0, 1, 0))
        _wing = scad.extrude_rsolid(profile=_face, direction=(0, 0, 1), distance=WING_HEIGHT)
        _body = scad.cut_rsolid(_body, _wing)
    after = _body
    return (after,)
```

Option B:
```python
def step(BODY_HALF, BORE_STOP, WING_DIAG, WING_FRONT, WING_HALF, WING_HEIGHT, WING_START, before):
    _body = before
    for _side in (-1, 1):
        _points = [(WING_DIAG + BORE_STOP, _side * BODY_HALF), (WING_FRONT, _side * BODY_HALF), (WING_FRONT, _side * WING_HALF), (WING_DIAG + WING_HALF, _side * WING_HALF)]
        _face = polygon_face(name=f'wing_{_side}', points=_points, origin=(0, 0, WING_START), x_axis=(1, 0, 0), y_axis=(0, 1, 0))
        _wing = scad.extrude_rsolid(profile=_face, direction=(0, 0, 1), distance=WING_HEIGHT)
        _body = scad.union_rsolid(_body, _wing)
    after = _body
    return (after,)
```

Option C:
```python
def step(BODY_HALF, WING_DIAG, WING_FRONT, WING_HALF, WING_HEIGHT, WING_START, before):
    _body = before
    for _side in (-1, 1):
        _points = [(WING_DIAG + BODY_HALF, _side * BODY_HALF), (WING_FRONT, _side * BODY_HALF), (WING_FRONT, _side * WING_HALF), (WING_DIAG + WING_HALF, _side * WING_HALF)]
        _face = polygon_face(name=f'wing_{_side}', points=_points, origin=(0, 0, WING_START), x_axis=(1, 0, 0), y_axis=(0, 1, 0))
        _wing = scad.extrude_rsolid(profile=_face, direction=(0, 0, -1), distance=WING_HEIGHT)
        _body = scad.union_rsolid(_body, _wing)
    after = _body
    return (after,)
```

Option D:
```python
def step(BODY_HALF, WING_DIAG, WING_FRONT, WING_HALF, WING_HEIGHT, WING_START, before):
    _body = before
    for _side in (-1, 1):
        _points = [(WING_DIAG + BODY_HALF, _side * BODY_HALF), (WING_FRONT, _side * BODY_HALF), (WING_FRONT, _side * WING_HALF), (WING_DIAG + WING_HALF, _side * WING_HALF)]
        _face = polygon_face(name=f'wing_{_side}', points=_points, origin=(0, 0, WING_START), x_axis=(1, 0, 0), y_axis=(0, 1, 0))
        _wing = scad.extrude_rsolid(profile=_face, direction=(0, 0, 1), distance=WING_HEIGHT)
        _body = scad.union_rsolid(_body, _wing)
    after = _body
    return (after,)
```

## Files

- Image 1: `/workspace/inputs/image1.png`
- Image 2: `/workspace/inputs/image2.png`

## Answer

Write a single letter (A, B, C or D) to `/workspace/answer.txt`.
