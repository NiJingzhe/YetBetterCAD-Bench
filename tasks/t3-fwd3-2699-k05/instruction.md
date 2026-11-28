# Predict the result of 3 CAD operations

The code uses the SimpleCADAPI Python SDK (`scad`); `before` is the solid before the operation(s) and `after` is the resulting solid.

Parameters:
```python
def _():
    # ---- params ----
    LENGTH = scad.var("length", 150.0, unit="mm", comment="Frame length along X")
    WIDTH = scad.var("width", 100.0, unit="mm", comment="Frame width along Z, excluding ears")
    DEPTH = scad.var("depth", 35.0, unit="mm", comment="Main frame depth along Y")
    WALL = scad.var("wall", 2.0, unit="mm", comment="Lower shell, intermediate deck and upper rim thickness")
    CORNER_R = scad.var("corner_r", 12.0, unit="mm", comment="External outline corner radius")
    TOP_R = scad.var("top_r", 5.0, unit="mm", comment="Top perimeter and upper cavity corner radius")
    RECESS_R = scad.var("recess_r", 3.0, unit="mm", comment="Lower channel and ear clearance corner radius")
    RECESS_DEPTH = scad.var("recess_depth", 11.67, unit="mm", comment="Depth of the two lower ear clearance recesses")
    RIB_WIDTH = scad.var("rib_width", 5.0, unit="mm", comment="Cross rib width at the top datum")
    DRAFT_ANGLE = scad.var("draft_angle", 30.0, unit="deg", comment="Cross rib flank angle from the depth direction")
    BOSS_FIRST_X = scad.var("boss_first_x", -25.0, unit="mm", comment="First screw boss column")
    BOSS_PITCH = scad.var("boss_pitch", 75.0, unit="mm", comment="Screw boss column pitch")
    BOSS_R = scad.var("boss_r", 9.0, unit="mm", comment="Screw boss outside radius")
    BOSS_BELOW = scad.var("boss_below", 3.0, unit="mm", comment="Boss projection below the lower datum")
    BOSS_ABOVE = scad.var("boss_above", 5.0, unit="mm", comment="Boss projection above the frame")
    BORE_R = scad.var("bore_r", 4.0, unit="mm", comment="Screw through bore radius")
    COUNTERSINK = scad.var("countersink", 3.0, unit="mm", comment="45 degree screw countersink depth")
    EAR_X = scad.var("ear_x", 12.5, unit="mm", comment="Common centre of both mounting ears")
    EAR_R = scad.var("ear_r", 17.5, unit="mm", comment="Semicircular mounting ear radius")
    EAR_STEM = scad.var("ear_stem", 9.5, unit="mm", comment="Ear straight length outside the frame")
    EAR_THICKNESS = scad.var("ear_thickness", 5.0, unit="mm", comment="Mounting ear thickness along Y")
    EAR_Y = scad.var("ear_y", 19.0, unit="mm", comment="Front mounting ear plane")
    EAR_EDGE_R = scad.var("ear_edge_r", 1.0, unit="mm", comment="Ear perimeter edge radius")
    EAR_BORE_R = scad.var("ear_bore_r", 6.0, unit="mm", comment="Mounting ear hole radius before chamfer")
    EAR_CHAMFER = scad.var("ear_chamfer", 1.0, unit="mm", comment="Both ear bore mouth chamfers")
    CROSS_FIRST_X = scad.var("cross_first_x", -52.0, unit="mm", comment="First small cross drilling")
    CROSS_PITCH = scad.var("cross_pitch", 10.0, unit="mm", comment="Cross drilling pitch")
    CROSS_Y = scad.var("cross_y", 5.0, unit="mm", comment="Cross drilling height above the lower datum")
    CROSS_R = scad.var("cross_r", 2.5, unit="mm", comment="Cross drilling radius")
    return (LENGTH, WIDTH, DEPTH, WALL, CORNER_R, TOP_R, RECESS_R, RECESS_DEPTH, RIB_WIDTH, DRAFT_ANGLE, BOSS_FIRST_X, BOSS_PITCH, BOSS_R, BOSS_BELOW, BOSS_ABOVE, BORE_R, COUNTERSINK, EAR_X, EAR_R, EAR_STEM, EAR_THICKNESS, EAR_Y, EAR_EDGE_R, EAR_BORE_R, EAR_CHAMFER, CROSS_FIRST_X, CROSS_PITCH, CROSS_Y, CROSS_R)

def _(ear_bore_chamfers):
    model = scad.Part(part_id="model", body=ear_bore_chamfers)
    return (model,)

# helper functions
def rectangle_face(name, origin, x_axis, y_axis, width, height):
    """A datum anchored rectangle with driving width and height."""
    _s = scad.make_sketch_rsketch(name=name, plane={"origin": origin, "x_axis": x_axis, "y_axis": y_axis})
    for _pid, _u, _v in (("p0", 0.0, 0.0), ("p1", width, 0.0), ("p2", width, height), ("p3", 0.0, height)):
        _s = scad.add_point_rsketch(sketch=_s, point_id=_pid, x=_u, y=_v)
    for _eid, _a, _b in (("e0", "p0", "p1"), ("e1", "p1", "p2"), ("e2", "p2", "p3"), ("e3", "p3", "p0")):
        _s = scad.add_line_rsketch(sketch=_s, entity_id=_eid, start=_a, end=_b)
    _s = scad.constrain_fix_rsketch(sketch=_s, target="p0")
    for _eid in ("e0", "e2"):
        _s = scad.constrain_horizontal_rsketch(sketch=_s, line=_eid)
    for _eid in ("e1", "e3"):
        _s = scad.constrain_vertical_rsketch(sketch=_s, line=_eid)
    _s = scad.constrain_length_rsketch(sketch=_s, line="e0", value=width)
    _s = scad.constrain_length_rsketch(sketch=_s, line="e1", value=height)
    return scad.make_face_from_sketch_rface(sketch=_s, profile="e0", require_fully_constrained=True)

def upper_pocket(name, sx, sz, length, width, depth, wall, top_r, rib_width, draft_angle, boss_x, boss_r, drafted_x):
    """Intersect analytic drafted prisms, retaining a concentric boss land."""
    _floor = depth / 2 + wall
    _top_inner = rib_width / 2
    _bottom_inner = _top_inner + (depth - _floor) * math.tan(draft_angle * math.pi / 180.0)
    _outer_x = length / 2 - wall - top_r
    _outer_z = width / 2 - wall - top_r
    _x_inner = _top_inner if drafted_x else _bottom_inner
    _z_profile = drafted_face(name=name + "_z_draft", origin=(sx * _x_inner, _floor, sz * _bottom_inner), x_axis=(0.0, 0.0, sz), y_axis=(0.0, 1.0, 0.0), bottom_width=_outer_z - _bottom_inner, height=depth - _floor, top_offset=_top_inner - _bottom_inner)
    _tool = scad.extrude_rsolid(profile=_z_profile, direction=(sx, 0.0, 0.0), distance=_outer_x - _x_inner)
    if drafted_x:
        _x_profile = drafted_face(name=name + "_x_draft", origin=(sx * _bottom_inner, _floor, sz * _top_inner), x_axis=(sx, 0.0, 0.0), y_axis=(0.0, 1.0, 0.0), bottom_width=_outer_x - _bottom_inner, height=depth - _floor, top_offset=_top_inner - _bottom_inner)
        _cross_tool = scad.extrude_rsolid(profile=_x_profile, direction=(0.0, 0.0, sz), distance=_outer_z - _top_inner)
        _tool = scad.intersect_rsolid(_tool, _cross_tool)
    _land = scad.make_cylinder_rsolid(radius=boss_r + wall, height=depth + 2 * wall, bottom_face_center=(boss_x, -wall, sz * width / 2), axis=(0.0, 1.0, 0.0))
    return scad.cut_rsolid(_tool, _land)
```

Operations, applied in order: `step_1` takes `before`, each step takes the previous step's result, and `step_3` returns `after`.
```python
def step_1(EAR_EDGE_R, EAR_R, EAR_X, RECESS_DEPTH, WALL, WIDTH, before):
    _face = rectangle_face(name='ear_clearance', origin=(EAR_X - EAR_R + EAR_EDGE_R, -WALL, WIDTH / 4), x_axis=(1.0, 0.0, 0.0), y_axis=(0.0, 0.0, 1.0), width=2 * (EAR_R - EAR_EDGE_R), height=WIDTH / 4 + WALL)
    _tool = scad.extrude_rsolid(profile=_face, direction=(0.0, 1.0, 0.0), distance=RECESS_DEPTH + WALL)
    _mirror = scad.mirror_shape(shape=_tool, plane_origin=(0.0, 0.0, 0.0), plane_normal=(0.0, 0.0, 1.0))
    s1 = scad.cut_rsolid(before, [_tool, _mirror])
    return (s1,)

def step_2(BOSS_FIRST_X, BOSS_PITCH, BOSS_R, DEPTH, EAR_EDGE_R, EAR_R, EAR_X, LENGTH, WALL, WIDTH, s1):
    _tools = []
    _notch_left = EAR_X - EAR_R + EAR_EDGE_R
    _notch_right = EAR_X + EAR_R - EAR_EDGE_R
    for _side, _x0, _x1, _boss_x in (('left', -LENGTH / 2 + WALL, _notch_left - WALL, BOSS_FIRST_X), ('right', _notch_right + WALL, LENGTH / 2 - WALL, BOSS_FIRST_X + BOSS_PITCH)):
        _face = rectangle_face(name='lower_pocket_' + _side, origin=(_x0, -WALL, WIDTH / 4 + WALL), x_axis=(1.0, 0.0, 0.0), y_axis=(0.0, 0.0, 1.0), width=_x1 - _x0, height=WIDTH / 4 - 2 * WALL)
        _tool = scad.extrude_rsolid(profile=_face, direction=(0.0, 1.0, 0.0), distance=DEPTH / 2 + WALL)
        _land = scad.make_cylinder_rsolid(radius=BOSS_R + WALL, height=DEPTH + 2 * WALL, bottom_face_center=(_boss_x, -WALL, WIDTH / 2), axis=(0.0, 1.0, 0.0))
        _tool = scad.cut_rsolid(_tool, _land)
        _tools.append(_tool)
        _tools.append(scad.mirror_shape(shape=_tool, plane_origin=(0.0, 0.0, 0.0), plane_normal=(0.0, 0.0, 1.0)))
    s2 = scad.cut_rsolid(s1, _tools)
    return (s2,)

def step_3(BOSS_FIRST_X, BOSS_PITCH, BOSS_R, DEPTH, DRAFT_ANGLE, LENGTH, RIB_WIDTH, TOP_R, WALL, WIDTH, s2):
    _tools = []
    for _sx, _boss_x in ((-1.0, BOSS_FIRST_X), (1.0, BOSS_FIRST_X + BOSS_PITCH)):
        for _sz in (-1.0, 1.0):
            _tools.append(upper_pocket(name='upper_pocket', sx=_sx, sz=_sz, length=LENGTH, width=WIDTH, depth=DEPTH, wall=WALL, top_r=TOP_R, rib_width=RIB_WIDTH, draft_angle=DRAFT_ANGLE, boss_x=_boss_x, boss_r=BOSS_R, drafted_x=False))
    after = scad.cut_rsolid(s2, _tools)
    return (after,)
```

Image 1 shows `before`. Image 2 shows four candidate results A-D. Each image shows the part in panels: two opposite isometric views (camera at +X,-Y,+Z, then at -X,+Y,-Z; Z up), an X-ray wireframe from the first view's direction (visible edges solid, hidden edges dashed) and, when the change is small, a DETAIL panel that zooms on the orange box drawn in one of the views. All images in this question share the same scale, framing and zoom box.
Which candidate is `after`, the result of applying all 3 operations to `before`?

## Files

- Image 1: `/workspace/inputs/image1.png`
- Image 2: `/workspace/inputs/image2.png`

## Answer

Write a single letter (A, B, C or D) to `/workspace/answer.txt`.
