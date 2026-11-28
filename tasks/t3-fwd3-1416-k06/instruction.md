# Predict the result of 3 CAD operations

The code uses the SimpleCADAPI Python SDK (`scad`); `before` is the solid before the operation(s) and `after` is the resulting solid.

Parameters:
```python
def _():
    # ---- params ----
    FRAME_W = scad.var("frame_w", 75.0000, unit="mm", comment="Square end-block width, centered on the common X axis")
    REAR_L = scad.var("rear_l", 34.0000, unit="mm", comment="Rear block extends back from the X=0 datum")
    BARREL_L = scad.var("barrel_l", 43.0000, unit="mm", comment="Separation between end blocks")
    FRONT_L = scad.var("front_l", 33.0000, unit="mm", comment="Front block axial length")
    BARREL_R = scad.var("barrel_r", 32.5000, unit="mm", comment="Central actuator barrel radius")
    TIE_OFFSET = scad.var("tie_offset", 28.0000, unit="mm", comment="Symmetric Y and Z offsets of the four tie rods")
    TIE_R = scad.var("tie_r", 5.0000, unit="mm", comment="Tie rod radius")
    CROSS_HALF = scad.var("cross_half", 15.0000, unit="mm", comment="Half-width of the front cross-shaped webs")
    CORNER_R = scad.var("corner_r", 13.0000, unit="mm", comment="Front corner relief radius and axial relief length")
    MOUNT_R = scad.var("mount_r", 4.1900, unit="mm", comment="Rear blind mounting-hole radius")
    MOUNT_DEPTH = scad.var("mount_depth", 13.0000, unit="mm", comment="Rear mounting-hole depth")
    CAP_R = scad.var("cap_r", 8.0000, unit="mm", comment="Front tie-bolt cap radius")
    CAP_L = scad.var("cap_l", 10.0000, unit="mm", comment="Front tie-bolt cap length")
    CAP_AF = scad.var("cap_af", 8.0000, unit="mm", comment="Tie-bolt hex socket across flats")
    CAP_SOCKET_DEPTH = scad.var("cap_socket_depth", 5.0000, unit="mm", comment="Tie-bolt hex socket depth")
    REAR_BOSS_R = scad.var("rear_boss_r", 28.0000, unit="mm", comment="Rear circular boss radius")
    REAR_BOSS_L = scad.var("rear_boss_l", 28.0000, unit="mm", comment="Rear circular boss length")
    REAR_STEP_R = scad.var("rear_step_r", 14.0000, unit="mm", comment="Rear shaft root radius")
    REAR_STEP_L = scad.var("rear_step_l", 4.0000, unit="mm", comment="Rear shaft root length")
    KNOB_R = scad.var("knob_r", 12.5000, unit="mm", comment="Wrench collar turning radius")
    KNOB_L = scad.var("knob_l", 8.0000, unit="mm", comment="Wrench collar length")
    KNOB_FLAT = scad.var("knob_flat", 11.0000, unit="mm", comment="Distance from rear axis to each diagonal wrench flat")
    NECK_R = scad.var("neck_r", 7.0000, unit="mm", comment="Rear neck radius")
    NECK_L = scad.var("neck_l", 10.0000, unit="mm", comment="Rear neck length including its fillets")
    END_CAP_R = scad.var("end_cap_r", 11.2000, unit="mm", comment="Rear end-cap radius before bevels")
    END_CAP_L = scad.var("end_cap_l", 10.0000, unit="mm", comment="Rear end-cap length")
    PILOT_R = scad.var("pilot_r", 21.0000, unit="mm", comment="Concentric front pilot radius")
    PILOT_L = scad.var("pilot_l", 12.0000, unit="mm", comment="Concentric front pilot length")
    ROD_R = scad.var("rod_r", 6.0000, unit="mm", comment="Output rod radius")
    ROD_L = scad.var("rod_l", 39.0000, unit="mm", comment="Output rod length to the wrench section")
    ROD_FLAT_R = scad.var("rod_flat_r", 5.7500, unit="mm", comment="Output wrench-section turning radius")
    ROD_FLAT_L = scad.var("rod_flat_l", 6.0000, unit="mm", comment="Output wrench-section length")
    ROD_FLAT_HALF = scad.var("rod_flat_half", 5.0000, unit="mm", comment="Half of the output wrench across-flats size")
    TIP_NECK_R = scad.var("tip_neck_r", 3.8500, unit="mm", comment="Output tip neck and chamfered end radius")
    TIP_NECK_L = scad.var("tip_neck_l", 2.6000, unit="mm", comment="Output tip neck length")
    TIP_R = scad.var("tip_r", 5.0000, unit="mm", comment="Output tip major radius")
    TIP_L = scad.var("tip_l", 9.4000, unit="mm", comment="Output tip length")
    PORT_INSET = scad.var("port_inset", 21.0000, unit="mm", comment="Radial blind-port floor from the common axis")
    PORT_R = scad.var("port_r", 5.7500, unit="mm", comment="Radial port bore radius")
    PORT_RECESS_R = scad.var("port_recess_r", 12.5000, unit="mm", comment="Radial spotface radius")
    PORT_RECESS_D = scad.var("port_recess_d", 0.5000, unit="mm", comment="Radial spotface depth")
    FRONT_PORT_OFFSET = scad.var("front_port_offset", 18.0000, unit="mm", comment="Front port axis offset from the inner front-block face")
    PLUG_R = scad.var("plug_r", 9.0000, unit="mm", comment="Radial plug radius")
    PLUG_L = scad.var("plug_l", 3.0000, unit="mm", comment="Radial plug height above its spotface")
    PLUG_AF = scad.var("plug_af", 6.0000, unit="mm", comment="Radial plug hex socket across flats")
    PLUG_SOCKET_D = scad.var("plug_socket_d", 2.7000, unit="mm", comment="Radial plug hex socket depth")
    PILOT_BOLT_OFFSET = scad.var("pilot_bolt_offset", 16.0000, unit="mm", comment="Cardinal pilot fastener offsets")
    PILOT_BORE_R = scad.var("pilot_bore_r", 2.4600, unit="mm", comment="Pilot blind-hole radius")
    PILOT_HEAD_R = scad.var("pilot_head_r", 4.2500, unit="mm", comment="Recessed pilot screw-head radius")
    PILOT_RECESS_R = scad.var("pilot_recess_r", 4.5000, unit="mm", comment="Pilot screw counterbore radius")
    PILOT_RECESS_D = scad.var("pilot_recess_d", 6.0000, unit="mm", comment="Pilot screw counterbore depth")
    PILOT_HEAD_L = scad.var("pilot_head_l", 5.0000, unit="mm", comment="Pilot screw-head height")
    PILOT_SOCKET_AF = scad.var("pilot_socket_af", 4.0000, unit="mm", comment="Pilot screw hex socket across flats")
    PILOT_SOCKET_D = scad.var("pilot_socket_d", 2.5000, unit="mm", comment="Pilot screw socket depth")
    PILOT_CHAMFER = scad.var("pilot_chamfer", 0.5400, unit="mm", comment="Pilot blind-hole mouth bevel")
    TIP_END_CHAMFER = scad.var("tip_end_chamfer", 1.1500, unit="mm", comment="Output tip end bevel")
    TIP_ROOT_CHAMFER = scad.var("tip_root_chamfer", 0.9200, unit="mm", comment="Output tip root bevel")
    ROD_CHAMFER = scad.var("rod_chamfer", 0.2500, unit="mm", comment="Output wrench end bevel and shoulder radial bevel")
    PORT_CHAMFER = scad.var("port_chamfer", 1.0500, unit="mm", comment="Open radial-port mouth bevel")
    KNOB_END_CHAMFER = scad.var("knob_end_chamfer", 1.7500, unit="mm", comment="Rear wrench collar end radial bevel")
    CAP_CHAMFER = scad.var("cap_chamfer", 0.2000, unit="mm", comment="Rear end-cap edge bevel")
    REAR_ROOT_CHAMFER = scad.var("rear_root_chamfer", 1.5000, unit="mm", comment="Rear shaft root radial bevel")
    NECK_FILLET = scad.var("neck_fillet", 0.5000, unit="mm", comment="Rear neck shoulder fillets")
    SHOULDER_ANGLE = scad.var("shoulder_angle", 60.0000, unit="deg", comment="30-degree turned bevel measured from the radial face")
    ROOT_ANGLE = scad.var("root_angle", 65.0000, unit="deg", comment="25-degree rear root bevel measured from the radial face")
    return BARREL_L, BARREL_R, CAP_AF, CAP_CHAMFER, CAP_L, CAP_R, CAP_SOCKET_DEPTH, CORNER_R, CROSS_HALF, END_CAP_L, END_CAP_R, FRAME_W, FRONT_L, FRONT_PORT_OFFSET, KNOB_END_CHAMFER, KNOB_FLAT, KNOB_L, KNOB_R, MOUNT_DEPTH, MOUNT_R, NECK_FILLET, NECK_L, NECK_R, PILOT_BOLT_OFFSET, PILOT_BORE_R, PILOT_CHAMFER, PILOT_HEAD_L, PILOT_HEAD_R, PILOT_L, PILOT_R, PILOT_RECESS_D, PILOT_RECESS_R, PILOT_SOCKET_AF, PILOT_SOCKET_D, PLUG_AF, PLUG_L, PLUG_R, PLUG_SOCKET_D, PORT_CHAMFER, PORT_INSET, PORT_R, PORT_RECESS_D, PORT_RECESS_R, REAR_BOSS_L, REAR_BOSS_R, REAR_L, REAR_ROOT_CHAMFER, REAR_STEP_L, REAR_STEP_R, ROD_CHAMFER, ROD_FLAT_HALF, ROD_FLAT_L, ROD_FLAT_R, ROD_L, ROD_R, ROOT_ANGLE, SHOULDER_ANGLE, TIE_OFFSET, TIE_R, TIP_END_CHAMFER, TIP_L, TIP_NECK_L, TIP_NECK_R, TIP_R, TIP_ROOT_CHAMFER

def _(rear_neck_fillets):
    model = scad.Part(part_id="model", body=rear_neck_fillets)
    return (model,)

# helper functions
def orthogonal_face(name, plane, points):
    """Dimension an orthogonal profile; its two closure lengths are dependent."""
    _s = scad.make_sketch_rsketch(name=name, plane=plane)
    _count = len(points)
    for _i, (_u, _v) in enumerate(points):
        _s = scad.add_point_rsketch(sketch=_s, point_id=f"p{_i}", x=_u, y=_v)
    _horizontal = []
    _vertical = []
    for _i in range(_count):
        _j = (_i + 1) % _count
        _s = scad.add_line_rsketch(sketch=_s, entity_id=f"e{_i}", start=f"p{_i}", end=f"p{_j}")
        if abs(points[_j][1] - points[_i][1]) < 0.000001:
            _horizontal.append(_i)
            _s = scad.constrain_horizontal_rsketch(sketch=_s, line=f"e{_i}")
        else:
            _vertical.append(_i)
            _s = scad.constrain_vertical_rsketch(sketch=_s, line=f"e{_i}")
    _s = scad.constrain_fix_rsketch(sketch=_s, target="p0")
    for _i in _horizontal[:-1] + _vertical[:-1]:
        _j = (_i + 1) % _count
        _length = abs(points[_j][0] - points[_i][0]) + abs(points[_j][1] - points[_i][1])
        _s = scad.constrain_length_rsketch(sketch=_s, line=f"e{_i}", value=_length)
    return scad.make_face_from_sketch_rface(sketch=_s, profile="e0", require_fully_constrained=True)
```

Operations, applied in order: `step_1` takes `before`, each step takes the previous step's result, and `step_3` returns `after`.
```python
def step_1(END_CAP_L, END_CAP_R, KNOB_L, KNOB_R, NECK_L, NECK_R, REAR_BOSS_L, REAR_BOSS_R, REAR_L, REAR_STEP_L, REAR_STEP_R, before):
    _boss = -REAR_L - REAR_BOSS_L
    _root = _boss - REAR_STEP_L
    _collar = _root - KNOB_L
    _neck = _collar - NECK_L
    _end = _neck - END_CAP_L
    _points = ((0.0, _end), (END_CAP_R, _end), (END_CAP_R, _neck), (NECK_R, _neck), (NECK_R, _collar), (KNOB_R, _collar), (KNOB_R, _root), (REAR_STEP_R, _root), (REAR_STEP_R, _boss), (REAR_BOSS_R, _boss), (REAR_BOSS_R, -REAR_L), (0.0, -REAR_L))
    _f = orthogonal_face(name='rear_control_meridian', plane={'origin': (0.0, 0.0, 0.0), 'x_axis': (0.0, 1 / math.sqrt(2), 1 / math.sqrt(2)), 'y_axis': (1.0, 0.0, 0.0)}, points=_points)
    _c = scad.revolve_rsolid(profile=_f, axis=(1.0, 0.0, 0.0), origin=(0.0, 0.0, 0.0), angle=360.0)
    s1 = scad.union_rsolid(before, _c)
    return (s1,)

def step_2(BARREL_L, FRONT_L, PILOT_L, PILOT_R, s1):
    _c = scad.make_cylinder_rsolid(radius=PILOT_R, height=PILOT_L, bottom_face_center=(BARREL_L + FRONT_L, 0.0, 0.0), axis=(1.0, 0.0, 0.0))
    s2 = scad.union_rsolid(s1, _c)
    return (s2,)

def step_3(BARREL_L, FRONT_L, PILOT_L, ROD_FLAT_L, ROD_FLAT_R, ROD_L, ROD_R, TIP_L, TIP_NECK_L, TIP_NECK_R, TIP_R, s2):
    _base = BARREL_L + FRONT_L + PILOT_L
    _flat = _base + ROD_L
    _neck = _flat + ROD_FLAT_L
    _tip = _neck + TIP_NECK_L
    _end = _tip + TIP_L
    _points = ((0.0, _base), (ROD_R, _base), (ROD_R, _flat), (ROD_FLAT_R, _flat), (ROD_FLAT_R, _neck), (TIP_NECK_R, _neck), (TIP_NECK_R, _tip), (TIP_R, _tip), (TIP_R, _end), (0.0, _end))
    _f = orthogonal_face(name='output_rod_meridian', plane={'origin': (0.0, 0.0, 0.0), 'x_axis': (0.0, 0.0, 1.0), 'y_axis': (1.0, 0.0, 0.0)}, points=_points)
    _c = scad.revolve_rsolid(profile=_f, axis=(1.0, 0.0, 0.0), origin=(0.0, 0.0, 0.0), angle=360.0)
    after = scad.union_rsolid(s2, _c)
    return (after,)
```

Image 1 shows `before`. Image 2 shows four candidate results A-D. Each image shows the part in panels: two opposite isometric views (camera at +X,-Y,+Z, then at -X,+Y,-Z; Z up), an X-ray wireframe from the first view's direction (visible edges solid, hidden edges dashed) and, when the change is small, a DETAIL panel that zooms on the orange box drawn in one of the views. All images in this question share the same scale, framing and zoom box.
Which candidate is `after`, the result of applying all 3 operations to `before`?

## Files

- Image 1: `/workspace/inputs/image1.png`
- Image 2: `/workspace/inputs/image2.png`

## Answer

Write a single letter (A, B, C or D) to `/workspace/answer.txt`.
