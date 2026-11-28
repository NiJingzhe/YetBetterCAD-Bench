# Identify a CAD operation

The code uses the SimpleCADAPI Python SDK (`scad`); `before` is the solid before this operation and the function returns the new solid `after`.

Parameters:
```python
def _():
    # ---- params ----
    WIDTH = scad.var("width", 32.0, unit="mm", comment="Body width about the X datum")
    DEPTH = scad.var("depth", 22.0, unit="mm", comment="Body depth about the Y datum")
    HEIGHT = scad.var("height", 44.5, unit="mm", comment="Distance between end plates")
    END_T = scad.var("end_t", 6.0, unit="mm", comment="Nominal end plate thickness")
    NOTCH_W = scad.var("notch_w", 7.2, unit="mm", comment="Rear channel and connecting-slot width")
    REAR_Y = scad.var("rear_y", 8.5, unit="mm", comment="Rear channel floor")
    WINDOW_REAR = scad.var("window_rear", 8.0, unit="mm", comment="Back wall of the three windows")
    WINDOW_HALF = scad.var("window_half", 4.35, unit="mm", comment="Window half-width and relief-slot centre offset")
    WINDOW_H = scad.var("window_h", 6.5, unit="mm", comment="Repeated window height")
    PITCH = scad.var("pitch", 13.0, unit="mm", comment="Three-window vertical pitch")
    SLOT_Y = scad.var("slot_y", 1.9, unit="mm", comment="Connecting-slot semicircle centre")
    CORNER_X = scad.var("corner_x", 8.0, unit="mm", comment="Inside X wall of corner relief")
    CORNER_Y = scad.var("corner_y", 2.5, unit="mm", comment="Inside Y wall of corner relief")
    HOLE_X = scad.var("hole_x", 12.0, unit="mm", comment="End fastener X offset")
    HOLE_Y = scad.var("hole_y", 6.0, unit="mm", comment="End fastener Y offset")
    HOLE_R = scad.var("hole_r", 1.35, unit="mm", comment="Common axial fastener bore radius")
    NUT_X = scad.var("nut_x", 2.65, unit="mm", comment="Nut pocket half-width across flats")
    NUT_Y = scad.var("nut_y", 3.06, unit="mm", comment="Nut pocket half-height across vertices")
    NUT_FLOOR = scad.var("nut_floor", 4.0, unit="mm", comment="End nut-pocket floor distance")
    BOSS_R = scad.var("boss_r", 3.85, unit="mm", comment="Concentric end locating boss radius")
    BOSS_H = scad.var("boss_h", 1.5, unit="mm", comment="Projection of end locating bosses")
    CROSS_X = scad.var("cross_x", 8.0, unit="mm", comment="Transverse mounting-hole X offset")
    CROSS_Z = scad.var("cross_z", 3.5, unit="mm", comment="Transverse mounting-hole end offset")
    CROSS_R = scad.var("cross_r", 0.85, unit="mm", comment="Transverse mounting-hole radius")
    CHAMFER = scad.var("chamfer", 2.0, unit="mm", comment="Outer vertical corner bevel")
    EDGE_R = scad.var("edge_r", 0.75, unit="mm", comment="Small edge rounds and relief-slot radius")
    FLOOR_R = scad.var("floor_r", 2.0, unit="mm", comment="Corner-relief floor and roof rounds")
    POCKET_R = scad.var("pocket_r", 4.0, unit="mm", comment="Corner-relief vertical inside rounds")
    return WIDTH, DEPTH, HEIGHT, END_T, NOTCH_W, REAR_Y, WINDOW_REAR, WINDOW_HALF, WINDOW_H, PITCH, SLOT_Y, CORNER_X, CORNER_Y, HOLE_X, HOLE_Y, HOLE_R, NUT_X, NUT_Y, NUT_FLOOR, BOSS_R, BOSS_H, CROSS_X, CROSS_Z, CROSS_R, CHAMFER, EDGE_R, FLOOR_R, POCKET_R

def _(exposed_edge_rounds):
    model = scad.Part(part_id="model", body=exposed_edge_rounds)
    return (model,)

# helper functions
def orthogonal_face(name, plane, points):
    _s = scad.make_sketch_rsketch(name=name, plane=plane)
    for _i, (_u, _v) in enumerate(points):
        _s = scad.add_point_rsketch(sketch=_s, point_id=f"p{_i}", x=_u, y=_v)
    for _i in range(len(points)):
        _s = scad.add_line_rsketch(sketch=_s, entity_id=f"e{_i}", start=f"p{_i}", end=f"p{(_i + 1) % len(points)}")
        _a, _b = points[_i], points[(_i + 1) % len(points)]
        if abs(float(_a[1] - _b[1])) < 0.0001:
            _s = scad.constrain_horizontal_rsketch(sketch=_s, line=f"e{_i}")
        else:
            _s = scad.constrain_vertical_rsketch(sketch=_s, line=f"e{_i}")
        if _i < len(points) - 2:
            _s = scad.constrain_length_rsketch(sketch=_s, line=f"e{_i}", value=abs(_a[0] - _b[0]) + abs(_a[1] - _b[1]))
    _s = scad.constrain_fix_rsketch(sketch=_s, target="p0")
    return scad.make_face_from_sketch_rface(sketch=_s, profile="e0", require_fully_constrained=True)
```

Image 1 shows `before`, image 2 shows `after`. Each image shows the part in four panels: two opposite isometric views (camera at +X,-Y,+Z, then at -X,+Y,-Z; Z up), an X-ray wireframe from the first view's direction (visible edges solid, hidden edges dashed), and a DETAIL panel that zooms on the orange box drawn in one of the views. All images in this question share the same scale, framing and zoom box.

Which operation turns `before` into `after`?

Option A:
```python
def step(CORNER_X, CORNER_Y, DEPTH, END_T, HEIGHT, WIDTH, before):
    _tools = []
    for _sx in (-1, 1):
        for _sy in (-1, 1):
            _xa, _xb = sorted((_sx * CORNER_X, _sx * (WIDTH / 2 + 3)))
            _ya, _yb = sorted((_sy * CORNER_Y, _sy * (DEPTH / 2 + 3)))
            _face = orthogonal_face(name=f'corner_{_sx}_{_sy}', plane={'origin': (0, 0, END_T), 'x_axis': (1, 0, 0), 'y_axis': (0, 1, 0)}, points=[(_xa, _ya), (_xb, _ya), (_xb, _yb), (_xa, _yb)])
            _tools.append(scad.extrude_rsolid(profile=_face, direction=(0, 0, 1), distance=HEIGHT - 2 * END_T))
    after = scad.cut_rsolid(before, _tools)
    return (after,)
```

Option B:
```python
def step(CORNER_X, CORNER_Y, DEPTH, END_T, HEIGHT, WIDTH, before):
    _tools = []
    for _sx in (-1, 1):
        for _sy in (-1, 1):
            _xa, _xb = sorted((_sx * CORNER_X, _sx * (WIDTH / 2 + 3)))
            _ya, _yb = sorted((_sy * CORNER_Y, _sy * (DEPTH / 2 + 3)))
            _face = orthogonal_face(name=f'corner_{_sx}_{_sy}', plane={'origin': (0, 0, END_T), 'x_axis': (1, 0, 0), 'y_axis': (0, 1, 0)}, points=[(_xa, _ya), (_xb, _ya), (_xb, _yb), (_xa, _yb)])
            _tools.append(scad.extrude_rsolid(profile=_face, direction=(0, 0, 1), distance=HEIGHT - 2 * END_T))
    after = scad.union_rsolid(before, _tools)
    return (after,)
```

Option C:
```python
def step(CORNER_X, CORNER_Y, DEPTH, END_T, HEIGHT, WIDTH, before):
    _tools = []
    for _sx in (-1, 1):
        for _sy in (-1, 1):
            _xa, _xb = sorted((_sx * CORNER_X, _sx * (WIDTH / 2 + 3)))
            _ya, _yb = sorted((_sy * CORNER_Y, _sy * (DEPTH / 2 + 3)))
            _face = orthogonal_face(name=f'corner_{_sx}_{_sy}', plane={'origin': (0, 0, END_T), 'x_axis': (1, 0, 0), 'y_axis': (0, 1, 0)}, points=[(_xa, _ya), (_xb, _ya), (_xb, _yb), (_xa, _yb)])
            _tools.append(scad.extrude_rsolid(profile=_face, direction=(0, 0, -1), distance=HEIGHT - 2 * END_T))
    after = scad.cut_rsolid(before, _tools)
    return (after,)
```

Option D:
```python
def step(CORNER_X, CORNER_Y, DEPTH, END_T, WIDTH, before):
    _tools = []
    for _sx in (-1, 1):
        for _sy in (-1, 1):
            _xa, _xb = sorted((_sx * CORNER_X, _sx * (WIDTH / 2 + 3)))
            _ya, _yb = sorted((_sy * CORNER_Y, _sy * (DEPTH / 2 + 3)))
            _face = orthogonal_face(name=f'corner_{_sx}_{_sy}', plane={'origin': (0, 0, END_T), 'x_axis': (1, 0, 0), 'y_axis': (0, 1, 0)}, points=[(_xa, _ya), (_xb, _ya), (_xb, _yb), (_xa, _yb)])
            _tools.append(scad.extrude_rsolid(profile=_face, direction=(0, 0, 1), distance=WIDTH - 2 * END_T))
    after = scad.cut_rsolid(before, _tools)
    return (after,)
```

## Files

- Image 1: `/workspace/inputs/image1.png`
- Image 2: `/workspace/inputs/image2.png`

## Answer

Write a single letter (A, B, C or D) to `/workspace/answer.txt`.
