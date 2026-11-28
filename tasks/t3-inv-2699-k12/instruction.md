# Identify a CAD operation

The code uses the SimpleCADAPI Python SDK (`scad`); `before` is the solid before this operation and the function returns the new solid `after`.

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

Image 1 shows `before`, image 2 shows `after`. Each image shows the part in three panels: two opposite isometric views (left: camera at +X,-Y,+Z; middle: camera at -X,+Y,-Z; Z up) and an X-ray wireframe from the left view's direction (visible edges solid, hidden edges dashed). All images in this question share the same scale and framing.

Which operation turns `before` into `after`?

Option A:
```python
def step(BOSS_FIRST_X, BOSS_PITCH, BOSS_R, DEPTH, DRAFT_ANGLE, LENGTH, RIB_WIDTH, TOP_R, WALL, WIDTH, before):
    _tools = []
    for _sx, _sz, _boss_x in ((-1.0, -1.0, BOSS_FIRST_X), (1.0, -1.0, BOSS_FIRST_X + BOSS_PITCH), (1.0, 1.0, BOSS_FIRST_X + BOSS_PITCH)):
        _tools.append(upper_pocket(name='remaining_rib_draft', sx=_sx, sz=_sz, length=LENGTH, width=WIDTH, depth=DEPTH, wall=WALL, top_r=TOP_R, rib_width=RIB_WIDTH, draft_angle=DRAFT_ANGLE, boss_x=_boss_x, boss_r=BOSS_R, drafted_x=True))
    after = scad.union_rsolid(before, _tools)
    return (after,)
```

Option B:
```python
def step(BORE_R, BOSS_FIRST_X, BOSS_PITCH, BOSS_R, DEPTH, DRAFT_ANGLE, LENGTH, TOP_R, WALL, WIDTH, before):
    _tools = []
    for _sx, _sz, _boss_x in ((-1.0, -1.0, BOSS_FIRST_X), (1.0, -1.0, BOSS_FIRST_X + BOSS_PITCH), (1.0, 1.0, BOSS_FIRST_X + BOSS_PITCH)):
        _tools.append(upper_pocket(name='remaining_rib_draft', sx=_sx, sz=_sz, length=LENGTH, width=WIDTH, depth=DEPTH, wall=WALL, top_r=TOP_R, rib_width=BORE_R, draft_angle=DRAFT_ANGLE, boss_x=_boss_x, boss_r=BOSS_R, drafted_x=True))
    after = scad.cut_rsolid(before, _tools)
    return (after,)
```

Option C:
```python
def step(BOSS_FIRST_X, BOSS_PITCH, BOSS_R, DEPTH, EAR_Y, LENGTH, RIB_WIDTH, TOP_R, WALL, WIDTH, before):
    _tools = []
    for _sx, _sz, _boss_x in ((-1.0, -1.0, BOSS_FIRST_X), (1.0, -1.0, BOSS_FIRST_X + BOSS_PITCH), (1.0, 1.0, BOSS_FIRST_X + BOSS_PITCH)):
        _tools.append(upper_pocket(name='remaining_rib_draft', sx=_sx, sz=_sz, length=LENGTH, width=WIDTH, depth=DEPTH, wall=WALL, top_r=TOP_R, rib_width=RIB_WIDTH, draft_angle=EAR_Y, boss_x=_boss_x, boss_r=BOSS_R, drafted_x=True))
    after = scad.cut_rsolid(before, _tools)
    return (after,)
```

Option D:
```python
def step(BOSS_FIRST_X, BOSS_PITCH, BOSS_R, DEPTH, DRAFT_ANGLE, LENGTH, RIB_WIDTH, TOP_R, WALL, WIDTH, before):
    _tools = []
    for _sx, _sz, _boss_x in ((-1.0, -1.0, BOSS_FIRST_X), (1.0, -1.0, BOSS_FIRST_X + BOSS_PITCH), (1.0, 1.0, BOSS_FIRST_X + BOSS_PITCH)):
        _tools.append(upper_pocket(name='remaining_rib_draft', sx=_sx, sz=_sz, length=LENGTH, width=WIDTH, depth=DEPTH, wall=WALL, top_r=TOP_R, rib_width=RIB_WIDTH, draft_angle=DRAFT_ANGLE, boss_x=_boss_x, boss_r=BOSS_R, drafted_x=True))
    after = scad.cut_rsolid(before, _tools)
    return (after,)
```

## Files

- Image 1: `/workspace/inputs/image1.png`
- Image 2: `/workspace/inputs/image2.png`

## Answer

Write a single letter (A, B, C or D) to `/workspace/answer.txt`.
