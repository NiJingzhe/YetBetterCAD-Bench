# Identify a CAD operation

The code uses the SimpleCADAPI Python SDK (`scad`); `before` is the solid before this operation and the function returns the new solid `after`.

Parameters:
```python
def _():
    # ---- params ----
    BODY_R = scad.var("body_r", 76.0, unit="mm", comment="Shared actuator and valve casting radius")
    ACTUATOR_L = scad.var("actuator_l", 278.0, unit="mm", comment="Actuator length from its front datum")
    CASE_X = scad.var("case_x", 154.0, unit="mm", comment="Cross-shaft center along actuator")
    CASE_L = scad.var("case_l", 100.0, unit="mm", comment="Central housing length")
    CASE_W = scad.var("case_w", 216.0, unit="mm", comment="Housing width at central ridge")
    CASE_H = scad.var("case_h", 140.0, unit="mm", comment="Housing height between planar decks")
    DRAFT_A = scad.var("draft_a", 2.0, unit="deg", comment="Symmetric taper of housing side walls")
    CAP_H = scad.var("cap_h", 25.5, unit="mm", comment="45 degree conical shaft pedestals")
    PAD_R = scad.var("pad_r", 45.0, unit="mm", comment="Shaft pedestal cap radius")
    PAD_T = scad.var("pad_t", 2.0, unit="mm", comment="Pedestal cap thickness")
    SHAFT_R = scad.var("shaft_r", 31.5, unit="mm", comment="Output shaft radius and valve bore radius")
    SHAFT_L = scad.var("shaft_l", 50.0, unit="mm", comment="Shaft projection from cap")
    ROOT_R = scad.var("root_r", 3.0, unit="mm", comment="Output shaft root rounds")
    BOLT_PITCH = scad.var("bolt_pitch", 60.0, unit="mm", comment="Fastener spacing along housing")
    BOLT_Y = scad.var("bolt_y", 90.0, unit="mm", comment="Fastener row from center plane")
    SEAT_R = scad.var("seat_r", 16.5, unit="mm", comment="Recess around socket heads")
    SEAT_D = scad.var("seat_d", 0.5, unit="mm", comment="Fastener seating recess")
    BOLT_R = scad.var("bolt_r", 15.0, unit="mm", comment="Socket head radius")
    BOLT_H = scad.var("bolt_h", 20.0, unit="mm", comment="Socket head height from seat")
    SOCKET_AF = scad.var("socket_af", 17.0, unit="mm", comment="Hex socket across flats")
    SOCKET_D = scad.var("socket_d", 10.0, unit="mm", comment="Hex socket depth")
    FLANGE_T = scad.var("flange_t", 9.0, unit="mm", comment="Front flange thickness")
    FLANGE_R = scad.var("flange_r", 75.0, unit="mm", comment="Front flange radius")
    FLANGE_FLATS = scad.var("flange_flats", 135.0, unit="mm", comment="Front flange separation of flats")
    STEM_X = scad.var("stem_x", -52.0, unit="mm", comment="Stem start at valve junction")
    STEM_STEP_X = scad.var("stem_step_x", -29.0, unit="mm", comment="Stem relief shoulder")
    STEM_TAPER_X = scad.var("stem_taper_x", -15.0, unit="mm", comment="Start of stem taper")
    STEM_R = scad.var("stem_r", 35.0, unit="mm", comment="Main stem radius")
    STEM_RELIEF_R = scad.var("stem_relief_r", 34.0, unit="mm", comment="Relieved stem radius")
    STEM_TAPER_A = scad.var("stem_taper_a", 15.0, unit="deg", comment="Stem transition half angle")
    VALVE_X = scad.var("valve_x", -115.0, unit="mm", comment="Valve bore and spherical casting center")
    VALVE_T = scad.var("valve_t", 38.0, unit="mm", comment="Valve casting deck separation")
    UPPER_BEND_A = scad.var("upper_bend_a", 30.0, unit="deg", comment="First casting side angle")
    NECK_A = scad.var("neck_a", 40.0, unit="deg", comment="Valve neck side angle")
    UPPER_AXIS_SHIFT = scad.var("upper_axis_shift", 5.0, unit="mm", comment="Upper side carrier offset")
    NECK_AXIS_SHIFT = scad.var("neck_axis_shift", 5.1182, unit="mm", comment="Oblique neck carrier offset")
    COLLAR_R = scad.var("collar_r", 55.0, unit="mm", comment="Valve seating flange radius")
    COLLAR_H = scad.var("collar_h", 2.0, unit="mm", comment="Valve seating flange projection")
    POCKET_R = scad.var("pocket_r", 47.5, unit="mm", comment="Annular seating pocket radius")
    POCKET_Z = scad.var("pocket_z", 18.0, unit="mm", comment="Pocket floor from valve midplane")
    BALL_R = scad.var("ball_r", 41.5, unit="mm", comment="Spherical valve bore collar")
    BORE_COLLAR_R = scad.var("bore_collar_r", 35.75, unit="mm", comment="Outer radius of bore sleeve")
    BORE_CB_R = scad.var("bore_cb_r", 32.1, unit="mm", comment="Bore end counterbore")
    BORE_CB_D = scad.var("bore_cb_d", 6.3, unit="mm", comment="Depth of both bore counterbores")
    PORT_R = scad.var("port_r", 13.2205, unit="mm", comment="Shared blind port radius")
    PORT_D = scad.var("port_d", 16.0, unit="mm", comment="Shared blind port depth")
    PORT_X = scad.var("port_x", 70.0, unit="mm", comment="Front port position")
    PORT_Y = scad.var("port_y", 95.0, unit="mm", comment="Front port face position")
    PORT_BOSS_R = scad.var("port_boss_r", 19.0, unit="mm", comment="Front port boss radius")
    PORT_BLEND_R = scad.var("port_blend_r", 2.9944, unit="mm", comment="Port boss intersection fillet")
    REAR_PORT_X = scad.var("rear_port_x", 253.0, unit="mm", comment="Rear recessed port position")
    REAR_PORT_Y = scad.var("rear_port_y", 72.0, unit="mm", comment="Rear counterbore floor")
    REAR_PORT_R = scad.var("rear_port_r", 21.5, unit="mm", comment="Rear counterbore radius")
    NIPPLE_AF = scad.var("nipple_af", 7.0, unit="mm", comment="Grease fitting hexagon across flats")
    NIPPLE_SEAT_R = scad.var("nipple_seat_r", 5.5, unit="mm", comment="Grease fitting seating counterbore")
    NIPPLE_SEAT_D = scad.var("nipple_seat_d", 1.0, unit="mm", comment="Grease fitting seating depth")
    NIPPLE_HEX_H = scad.var("nipple_hex_h", 3.0, unit="mm", comment="Grease fitting hexagon height")
    NIPPLE_H = scad.var("nipple_h", 10.0, unit="mm", comment="Grease fitting total projection")
    NIPPLE_BALL_R = scad.var("nipple_ball_r", 3.25, unit="mm", comment="Grease fitting rounded head radius")
    NIPPLE_NECK_R = scad.var("nipple_neck_r", 6.0, unit="mm", comment="Grease fitting concave neck radius")
    LABEL_L = scad.var("label_l", 11.5, unit="mm", comment="Length of curved label carrier ending at housing")
    LABEL_T = scad.var("label_t", 0.2, unit="mm", comment="Label carrier projection above barrel")
    LABEL_A = scad.var("label_a", 26.0, unit="deg", comment="Label carrier half angle about positive Y")
    LABEL_R = scad.var("label_r", 2.0, unit="mm", comment="Front corners of label carrier")
    return ACTUATOR_L, BALL_R, BODY_R, BOLT_H, BOLT_PITCH, BOLT_R, BOLT_Y, BORE_CB_D, BORE_CB_R, BORE_COLLAR_R, CAP_H, CASE_H, CASE_L, CASE_W, CASE_X, COLLAR_H, COLLAR_R, DRAFT_A, FLANGE_FLATS, FLANGE_R, FLANGE_T, LABEL_A, LABEL_L, LABEL_R, LABEL_T, NECK_A, NECK_AXIS_SHIFT, NIPPLE_AF, NIPPLE_BALL_R, NIPPLE_H, NIPPLE_HEX_H, NIPPLE_NECK_R, NIPPLE_SEAT_D, NIPPLE_SEAT_R, PAD_R, PAD_T, POCKET_R, POCKET_Z, PORT_BLEND_R, PORT_BOSS_R, PORT_D, PORT_R, PORT_X, PORT_Y, REAR_PORT_R, REAR_PORT_X, REAR_PORT_Y, ROOT_R, SEAT_D, SEAT_R, SHAFT_L, SHAFT_R, SOCKET_AF, SOCKET_D, STEM_R, STEM_RELIEF_R, STEM_STEP_X, STEM_TAPER_A, STEM_TAPER_X, STEM_X, UPPER_AXIS_SHIFT, UPPER_BEND_A, VALVE_T, VALVE_X

def _(front_port_root_round):
    model = scad.Part(part_id="model", body=front_port_root_round)
    return (model,)

# helper functions
def polygon_face(name, points, plane):
    """Dimension a closed outline from its anchored first vertex."""
    _s = scad.make_sketch_rsketch(name=name, plane=plane)
    for _i, (_u, _v) in enumerate(points):
        _s = scad.add_point_rsketch(sketch=_s, point_id=f"p{_i}", x=_u, y=_v)
    for _i in range(len(points)):
        _s = scad.add_line_rsketch(sketch=_s, entity_id=f"e{_i}", start=f"p{_i}", end=f"p{(_i + 1) % len(points)}")
    _s = scad.constrain_fix_rsketch(sketch=_s, target="p0")
    for _i in range(1, len(points)):
        _s = scad.constrain_distance_x_rsketch(sketch=_s, a="p0", b=f"p{_i}", value=points[_i][0] - points[0][0])
        _s = scad.constrain_distance_y_rsketch(sketch=_s, a="p0", b=f"p{_i}", value=points[_i][1] - points[0][1])
    for _i in range(len(points)):
        _a, _b = points[_i], points[(_i + 1) % len(points)]
        if abs(float(_a[1] - _b[1])) < 1e-8:
            _s = scad.constrain_horizontal_rsketch(sketch=_s, line=f"e{_i}")
        if abs(float(_a[0] - _b[0])) < 1e-8:
            _s = scad.constrain_vertical_rsketch(sketch=_s, line=f"e{_i}")
    return scad.make_face_from_sketch_rface(sketch=_s, profile="e0", require_fully_constrained=True)
```

Image 1 shows `before`, image 2 shows `after`. Each image shows the part in four panels: two opposite isometric views (camera at +X,-Y,+Z, then at -X,+Y,-Z; Z up), an X-ray wireframe from the first view's direction (visible edges solid, hidden edges dashed), and a DETAIL panel that zooms on the orange box drawn in one of the views. All images in this question share the same scale, framing and zoom box.

Which operation turns `before` into `after`?

Option A:
```python
def step(CASE_H, CASE_L, CASE_W, CASE_X, DRAFT_A, VALVE_X, before):
    _x0, _x1 = (CASE_X - CASE_L / 2, VALVE_X + CASE_L / 2)
    _y = CASE_W / 2
    _end_y = _y - CASE_L / 2 * math.tan(math.radians(DRAFT_A))
    _face = polygon_face('housing_outline', [(_x0, -_end_y), (CASE_X, -_y), (_x1, -_end_y), (_x1, _end_y), (CASE_X, _y), (_x0, _end_y)], {'origin': (0.0, 0.0, -CASE_H / 2), 'x_axis': (1.0, 0.0, 0.0), 'y_axis': (0.0, 1.0, 0.0)})
    _housing = scad.extrude_rsolid(profile=_face, direction=(0.0, 0.0, 1.0), distance=CASE_H)
    after = scad.union_rsolid(before, _housing)
    return (after,)
```

Option B:
```python
def step(CASE_H, CASE_L, CASE_W, CASE_X, DRAFT_A, before):
    _x0, _x1 = (CASE_X - CASE_L / 2, CASE_X + CASE_L / 2)
    _y = CASE_W / 2
    _end_y = _y - CASE_L / 2 * math.tan(math.radians(DRAFT_A))
    _face = polygon_face('housing_outline', [(_x0, -_end_y), (CASE_X, -_y), (_x1, -_end_y), (_x1, _end_y), (CASE_X, _y), (_x0, _end_y)], {'origin': (0.0, 0.0, -CASE_H / 2), 'x_axis': (1.0, 0.0, 0.0), 'y_axis': (0.0, 1.0, 0.0)})
    _housing = scad.extrude_rsolid(profile=_face, direction=(0.0, 0.0, -1.0), distance=CASE_H)
    after = scad.union_rsolid(before, _housing)
    return (after,)
```

Option C:
```python
def step(CASE_H, CASE_L, CASE_W, CASE_X, DRAFT_A, before):
    _x0, _x1 = (CASE_X - CASE_L / 2, CASE_X + CASE_L / 2)
    _y = CASE_W / 2
    _end_y = _y - CASE_L / 2 * math.tan(math.radians(DRAFT_A))
    _face = polygon_face('housing_outline', [(_x0, -_end_y), (CASE_X, -_y), (_x1, -_end_y), (_x1, _end_y), (CASE_X, _y), (_x0, _end_y)], {'origin': (0.0, 0.0, -CASE_H / 2), 'x_axis': (1.0, 0.0, 0.0), 'y_axis': (0.0, 1.0, 0.0)})
    _housing = scad.extrude_rsolid(profile=_face, direction=(0.0, 0.0, 1.0), distance=CASE_H)
    after = scad.union_rsolid(before, _housing)
    return (after,)
```

Option D:
```python
def step(CASE_H, CASE_L, CASE_W, CASE_X, DRAFT_A, before):
    _x0, _x1 = (CASE_X - CASE_L / 2, CASE_X + CASE_L / 2)
    _y = CASE_W / 2
    _end_y = _y - CASE_L / 2 * math.tan(math.radians(DRAFT_A))
    _face = polygon_face('housing_outline', [(_x0, -_end_y), (CASE_X, -_y), (_x1, -_end_y), (_x1, _end_y), (CASE_X, _y), (_x0, _end_y)], {'origin': (0.0, 0.0, -CASE_H / 2), 'x_axis': (1.0, 0.0, 0.0), 'y_axis': (0.0, 1.0, 0.0)})
    _housing = scad.extrude_rsolid(profile=_face, direction=(0.0, 0.0, 1.0), distance=CASE_H)
    after = scad.cut_rsolid(before, _housing)
    return (after,)
```

## Files

- Image 1: `/workspace/inputs/image1.png`
- Image 2: `/workspace/inputs/image2.png`

## Answer

Write a single letter (A, B, C or D) to `/workspace/answer.txt`.
