# Identify a CAD operation

The code uses the SimpleCADAPI Python SDK (`scad`); `before` is the solid before this operation and the function returns the new solid `after`.

Parameters:
```python
def _():
    # ---- params ----
    LENGTH = scad.var("length", 19.5, unit="mm", comment="housing length, symmetric about X=0")
    END = scad.var("end", 0.5, unit="mm", comment="end step and central body inset")
    PITCH = scad.var("pitch", 1.25, unit="mm", comment="thirteen contact positions")
    CONTACT = scad.var("contact", 0.2, unit="mm", comment="contact and hold-down sheet width")
    RIB = scad.var("rib", 0.5, unit="mm", comment="housing rib width")
    FRONT = scad.var("front", -2.47, unit="mm", comment="mating face datum")
    BACK = scad.var("back", 1.58, unit="mm", comment="rear housing face")
    BOTTOM = scad.var("bottom", -0.005, unit="mm", comment="housing underside datum")
    HEIGHT = scad.var("height", 4.25, unit="mm", comment="overall housing height")
    Y_FOOT = scad.var("y_foot", -0.22, unit="mm", comment="end foot front")
    Y_STEP = scad.var("y_step", -1.82, unit="mm", comment="end front shoulder")
    Y_TOP = scad.var("y_top", -0.32, unit="mm", comment="upper end shoulder")
    Y_END = scad.var("y_end", 0.98, unit="mm", comment="upper end rear")
    Y_HEEL = scad.var("y_heel", 0.93, unit="mm", comment="bottom rear step")
    Y_REAR = scad.var("y_rear", 1.08, unit="mm", comment="lower rear shoulder")
    Z_HEEL = scad.var("z_heel", 0.195, unit="mm", comment="heel height")
    FLOOR = scad.var("floor", 0.595, unit="mm", comment="mating cavity floor")
    Z_REAR = scad.var("z_rear", 0.945, unit="mm", comment="rear shoulder and tail attachment")
    Z_END = scad.var("z_end", 1.995, unit="mm", comment="upper rear end step")
    Z_TOP = scad.var("z_top", 3.595, unit="mm", comment="upper end ledge")
    WALL = scad.var("wall", 0.13, unit="mm", comment="back plane of mating cavity")
    ROOF = scad.var("roof", 2.145, unit="mm", comment="central cavity ceiling")
    CAVITY_HALF = scad.var("cavity_half", 8.75, unit="mm", comment="half cavity opening width")
    ROOF_HALF = scad.var("roof_half", 8.25, unit="mm", comment="half central roof width")
    PIN_GAP = scad.var("pin_gap", 0.0746, unit="mm", comment="lower contact clearance above cavity floor")
    PIN_HEIGHT = scad.var("pin_height", 0.33, unit="mm", comment="contact beam section height")
    PIN_SEPARATION = scad.var("pin_separation", 1.07, unit="mm", comment="vertical separation of contact undersides")
    LOWER_TIP = scad.var("lower_tip", -2.0946, unit="mm", comment="lower contact nose")
    TIP_RUN = scad.var("tip_run", 0.4, unit="mm", comment="contact lead-in run")
    TIP_RISE = scad.var("tip_rise", 0.16, unit="mm", comment="lower lead-in rise")
    UPPER_TIP = scad.var("upper_tip", -1.8446, unit="mm", comment="upper contact toe")
    TOE = scad.var("toe", 0.07, unit="mm", comment="upper contact toe depth")
    TAIL_END = scad.var("tail_end", 2.4754, unit="mm", comment="solder tail end")
    TAIL_RUN = scad.var("tail_run", 0.7, unit="mm", comment="flat solder tail length")
    TAIL_BEND = scad.var("tail_bend", 0.67, unit="mm", comment="raised tail run")
    TAIL_LOW = scad.var("tail_low", 0.3, unit="mm", comment="tail pad height")
    TAIL_HIGH = scad.var("tail_high", 0.65, unit="mm", comment="tail shoulder height")
    TAIL_DROP = scad.var("tail_drop", 0.0003, unit="mm", comment="small planar underside slope in supplied part")
    CLIP_FRONT = scad.var("clip_front", 0.005, unit="mm", comment="hold-down protrusion past mating face")
    CLIP_HEEL = scad.var("clip_heel", -0.255, unit="mm", comment="hold-down lower rear edge")
    CLIP_STEP = scad.var("clip_step", 0.37, unit="mm", comment="hold-down lower step height")
    CLIP_LOW = scad.var("clip_low", 0.8, unit="mm", comment="hold-down lower notch")
    CLIP_HIGH = scad.var("clip_high", 1.51, unit="mm", comment="hold-down upper notch")
    CLIP_TOP = scad.var("clip_top", 2.05, unit="mm", comment="hold-down top")
    LATCH_HALF = scad.var("latch_half", 4.3, unit="mm", comment="centred latch window half width")
    LATCH_FLOOR = scad.var("latch_floor", 2.44, unit="mm", comment="latch window floor")
    LATCH_HEIGHT = scad.var("latch_height", 1.4, unit="mm", comment="latch window height")
    WEDGE_HALF = scad.var("wedge_half", 3.05, unit="mm", comment="centred latch ramp half width")
    WEDGE_REAR = scad.var("wedge_rear", -0.67, unit="mm", comment="latch ramp rear datum")
    WEDGE_RUN = scad.var("wedge_run", 1.0, unit="mm", comment="latch ramp run and blind-window depth")
    WEDGE_RISE = scad.var("wedge_rise", 0.4, unit="mm", comment="latch ramp rise")
    WINDOW_W = scad.var("window_w", 1.1, unit="mm", comment="four front retention window widths")
    WINDOW_H = scad.var("window_h", 0.6, unit="mm", comment="front retention window heights")
    WINDOW_Z = scad.var("window_z", 3.295, unit="mm", comment="front retention window lower level")
    WINDOW_INNER = scad.var("window_inner", 7.4, unit="mm", comment="inner retention window centre")
    WINDOW_PITCH = scad.var("window_pitch", 1.45, unit="mm", comment="spacing of each pair of retention windows")
    return BACK, BOTTOM, CAVITY_HALF, CLIP_FRONT, CLIP_HEEL, CLIP_HIGH, CLIP_LOW, CLIP_STEP, CLIP_TOP, CONTACT, END, FLOOR, FRONT, HEIGHT, LATCH_FLOOR, LATCH_HALF, LATCH_HEIGHT, LENGTH, LOWER_TIP, PIN_GAP, PIN_HEIGHT, PIN_SEPARATION, PITCH, RIB, ROOF, ROOF_HALF, TAIL_BEND, TAIL_DROP, TAIL_END, TAIL_HIGH, TAIL_LOW, TAIL_RUN, TIP_RISE, TIP_RUN, TOE, UPPER_TIP, WALL, WEDGE_HALF, WEDGE_REAR, WEDGE_RISE, WEDGE_RUN, WINDOW_H, WINDOW_INNER, WINDOW_PITCH, WINDOW_W, WINDOW_Z, Y_END, Y_FOOT, Y_HEEL, Y_REAR, Y_STEP, Y_TOP, Z_END, Z_HEEL, Z_REAR, Z_TOP

def _(solder_tails):
    model = scad.Part(part_id="model", body=solder_tails)
    return (model,)

# helper functions
def section(points, origin, x_axis, y_axis, direction, distance, name):
    """Dimensioned polygon with shared vertices and orthogonal edge constraints."""
    _s = scad.make_sketch_rsketch(name=name, plane={"origin": origin, "x_axis": x_axis, "y_axis": y_axis})
    _n = len(points)
    _parents = [list(range(_n)), list(range(_n))]
    for _i, (_u, _v) in enumerate(points):
        _s = scad.add_point_rsketch(sketch=_s, point_id=f"p{_i}", x=_u, y=_v)
    for _i in range(_n):
        _j = (_i + 1) % _n
        _s = scad.add_line_rsketch(sketch=_s, entity_id=f"e{_i}", start=f"p{_i}", end=f"p{_j}")
        for _axis in (0, 1):
            if abs(float(points[_i][_axis] - points[_j][_axis])) < 1e-8:
                if _axis == 0:
                    _s = scad.constrain_vertical_rsketch(sketch=_s, line=f"e{_i}")
                else:
                    _s = scad.constrain_horizontal_rsketch(sketch=_s, line=f"e{_i}")
                _a, _b = _parents[_axis][_i], _parents[_axis][_j]
                _parents[_axis] = [_a if _v == _b else _v for _v in _parents[_axis]]
    _s = scad.constrain_fix_rsketch(sketch=_s, target="p0")
    for _axis in (0, 1):
        _seen = {_parents[_axis][0]}
        for _i in range(1, _n):
            if _parents[_axis][_i] not in _seen:
                _value = points[_i][_axis] - points[0][_axis]
                if _axis == 0:
                    _s = scad.constrain_distance_x_rsketch(sketch=_s, a="p0", b=f"p{_i}", value=_value)
                else:
                    _s = scad.constrain_distance_y_rsketch(sketch=_s, a="p0", b=f"p{_i}", value=_value)
                _seen.add(_parents[_axis][_i])
    _face = scad.make_face_from_sketch_rface(sketch=_s, profile="e0", require_fully_constrained=True)
    return scad.extrude_rsolid(profile=_face, direction=direction, distance=distance)
```

Image 1 shows `before`, image 2 shows `after`. Each image shows the part in three panels: two opposite isometric views (left: camera at +X,-Y,+Z; middle: camera at -X,+Y,-Z; Z up) and an X-ray wireframe from the left view's direction (visible edges solid, hidden edges dashed). All images in this question share the same scale and framing.

Which operation turns `before` into `after`?

Option A:
```python
def step(END, FRONT, WEDGE_RUN, WINDOW_H, WINDOW_INNER, WINDOW_PITCH, WINDOW_W, WINDOW_Z, before):
    _tools = []
    for _side in (-1, 1):
        for _offset in (0, 1):
            _x = _side * (WINDOW_INNER + _offset * WINDOW_PITCH)
            _p = [(_x - WINDOW_W / 2, WINDOW_Z), (_x + WINDOW_W / 2, WINDOW_Z), (_x + WINDOW_W / 2, WINDOW_Z + WINDOW_H), (_x - WINDOW_W / 2, WINDOW_Z + WINDOW_H)]
            _tools.append(section(points=_p, origin=(0, FRONT - END, 0), x_axis=(1, 0, 0), y_axis=(0, 0, 1), direction=(0, 1, 0), distance=WEDGE_RUN + END, name=f'retention_{_side}_{_offset}'))
    after = scad.union_rsolid(before, _tools)
    return (after,)
```

Option B:
```python
def step(END, FRONT, LATCH_HALF, WEDGE_RUN, WINDOW_H, WINDOW_PITCH, WINDOW_W, WINDOW_Z, before):
    _tools = []
    for _side in (-1, 1):
        for _offset in (0, 1):
            _x = _side * (LATCH_HALF + _offset * WINDOW_PITCH)
            _p = [(_x - WINDOW_W / 2, WINDOW_Z), (_x + WINDOW_W / 2, WINDOW_Z), (_x + WINDOW_W / 2, WINDOW_Z + WINDOW_H), (_x - WINDOW_W / 2, WINDOW_Z + WINDOW_H)]
            _tools.append(section(points=_p, origin=(0, FRONT - END, 0), x_axis=(1, 0, 0), y_axis=(0, 0, 1), direction=(0, 1, 0), distance=WEDGE_RUN + END, name=f'retention_{_side}_{_offset}'))
    after = scad.cut_rsolid(before, _tools)
    return (after,)
```

Option C:
```python
def step(END, FRONT, WEDGE_RUN, WINDOW_H, WINDOW_INNER, WINDOW_PITCH, WINDOW_W, WINDOW_Z, before):
    _tools = []
    for _side in (-1, 1):
        for _offset in (0, 1):
            _x = _side * (WINDOW_INNER + _offset * WINDOW_PITCH)
            _p = [(_x - WINDOW_W / 2, WINDOW_Z), (_x + WINDOW_W / 2, WINDOW_Z), (_x + WINDOW_W / 2, WINDOW_Z + WINDOW_H), (_x - WINDOW_W / 2, WINDOW_Z + WINDOW_H)]
            _tools.append(section(points=_p, origin=(0, FRONT - END, 0), x_axis=(1, 0, 0), y_axis=(0, 0, -1), direction=(0, 1, 0), distance=WEDGE_RUN + END, name=f'retention_{_side}_{_offset}'))
    after = scad.cut_rsolid(before, _tools)
    return (after,)
```

Option D:
```python
def step(END, FRONT, WEDGE_RUN, WINDOW_H, WINDOW_INNER, WINDOW_PITCH, WINDOW_W, WINDOW_Z, before):
    _tools = []
    for _side in (-1, 1):
        for _offset in (0, 1):
            _x = _side * (WINDOW_INNER + _offset * WINDOW_PITCH)
            _p = [(_x - WINDOW_W / 2, WINDOW_Z), (_x + WINDOW_W / 2, WINDOW_Z), (_x + WINDOW_W / 2, WINDOW_Z + WINDOW_H), (_x - WINDOW_W / 2, WINDOW_Z + WINDOW_H)]
            _tools.append(section(points=_p, origin=(0, FRONT - END, 0), x_axis=(1, 0, 0), y_axis=(0, 0, 1), direction=(0, 1, 0), distance=WEDGE_RUN + END, name=f'retention_{_side}_{_offset}'))
    after = scad.cut_rsolid(before, _tools)
    return (after,)
```

## Files

- Image 1: `/workspace/inputs/image1.png`
- Image 2: `/workspace/inputs/image2.png`

## Answer

Write a single letter (A, B, C or D) to `/workspace/answer.txt`.
