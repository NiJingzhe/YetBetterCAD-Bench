# Predict the result of 2 CAD operations

The code uses the SimpleCADAPI Python SDK (`scad`); `before` is the solid before the operation(s) and `after` is the resulting solid.

Parameters:
```python
def _():
    # ---- params ----
    PITCH = scad.var("pitch", 3.81, unit="mm", comment="contact pitch")
    COUNT = scad.var("positions", 14.0, comment="contact count")
    FIRST = scad.var("first_middle_axis", 3.75, unit="mm", comment="datum axis of first full station")
    SEAM = scad.var("half_module_overlap", 0.0023, unit="mm", comment="measured overlap of mirrored source half modules")
    X0 = scad.var("body_start", -2.375, unit="mm", comment="left body datum")
    LENGTH = scad.var("body_length", 54.13, unit="mm", comment="main extrusion length")
    EAR = scad.var("ear_extension", 4.8, unit="mm", comment="extension of each mounting ear")
    Z0 = scad.var("base_z", 140.22, unit="mm", comment="bottom datum")
    HEIGHT = scad.var("height", 17.4, unit="mm", comment="overall height")
    YBACK = scad.var("back_y", -26.401, unit="mm", comment="lower back plane")
    YFRONT = scad.var("front_y", -15.225, unit="mm", comment="front lip plane")
    LEDGE = scad.var("ledge_depth", 1.524, unit="mm", comment="front lip depth")
    RAIL_FRONT = scad.var("rail_front", -16.075, unit="mm", comment="front of tall contact rail")
    EAR_FRONT = scad.var("ear_front", -17.525, unit="mm", comment="mounting rail front")
    EAR_BACK = scad.var("ear_back", -22.975, unit="mm", comment="mounting rail back")
    EAR_Z = scad.var("ear_height", 10.0, unit="mm", comment="mounting rail lower level")
    SHOULDER_Z = scad.var("shoulder_height", 8.4, unit="mm", comment="main body shoulder")
    LIP_Z = scad.var("lip_height", 7.366, unit="mm", comment="front lip end height")
    RAMP_Y = scad.var("ramp_start_y", -19.289, unit="mm", comment="lower external ramp rear edge")
    RAMP_FRONT = scad.var("ramp_front_y", -15.733, unit="mm", comment="lower external ramp front edge")
    BEVEL = scad.var("entry_bevel", 0.508, unit="mm", comment="lower entry side and rear chamfer")
    RAMP_RISE = scad.var("external_ramp_rise", 1.27, unit="mm", comment="external lower ramp rise")
    POCKET_W = scad.var("upper_pocket_width", 3.248, unit="mm", comment="unoverlapped upper cavity width")
    POCKET_FRONT = scad.var("upper_pocket_front", -17.999, unit="mm", comment="front wall of rectangular cavity")
    POCKET_BACK = scad.var("upper_pocket_back", -22.263, unit="mm", comment="back wall of rectangular cavity")
    POCKET_Z = scad.var("upper_pocket_floor", 11.0, unit="mm", comment="floor above the bottom datum")
    KEY_STEP_Z = scad.var("key_floor_step", 0.381, unit="mm", comment="key floor above the rectangular floor")
    KEY_NECK = scad.var("key_neck_width", 1.262, unit="mm", comment="key neck width")
    KEY_LEDGE = scad.var("key_step_width", 0.393, unit="mm", comment="key lateral ledge")
    KEY_BEVEL = scad.var("key_bevel", 0.25, unit="mm", comment="normal keyed corner diagonal")
    KEY_Y1 = scad.var("key_first_step_y", -17.599, unit="mm", comment="neck shoulder")
    KEY_Y2 = scad.var("key_second_step_y", -17.349, unit="mm", comment="second shoulder")
    KEY_FRONT = scad.var("key_front_y", -16.575, unit="mm", comment="front wall of keyed pocket")
    LEFT_CLIP = scad.var("left_mouth_clip", 0.119, unit="mm", comment="left end mouth restriction")
    RIGHT_CLIP = scad.var("right_mouth_clip", 0.1444, unit="mm", comment="right end mouth restriction")
    END_DIAG = scad.var("end_diagonal_x_leg", 0.2465, unit="mm", comment="end half-module right diagonal")
    LOWER_W = scad.var("lower_socket_width", 2.032, unit="mm", comment="lower socket inner width")
    LOWER_FRONT = scad.var("lower_socket_front", -22.591, unit="mm", comment="lower socket front wall")
    LOWER_BACK = scad.var("lower_socket_back", -25.131, unit="mm", comment="lower socket back wall")
    LOWER_H = scad.var("lower_socket_depth", 2.032, unit="mm", comment="lower blind pocket depth")
    ENTRY_RUN = scad.var("lower_front_entry_run", 1.778, unit="mm", comment="front lead-in horizontal run")
    LOBE_R = scad.var("front_lobe_radius", 2.54, unit="mm", comment="front lip dome radius")
    LOBE_Z = scad.var("front_lobe_axis_height", 4.2287, unit="mm", comment="dome axis height")
    VALLEY_Z = scad.var("front_valley_height", 6.35, unit="mm", comment="level between domes")
    SOCKET_R = scad.var("front_socket_radius", 1.016, unit="mm", comment="front circular recess radius")
    CORE_R = scad.var("front_core_radius", 0.9398, unit="mm", comment="slotted core radius")
    SOCKET_Z = scad.var("front_socket_axis_height", 5.08, unit="mm", comment="front socket axis level")
    CORE_H = scad.var("front_core_length", 1.016, unit="mm", comment="core projection")
    SLOT_W = scad.var("lower_slot_width", 1.778, unit="mm", comment="small rectangular port width")
    SLOT_H = scad.var("lower_slot_height", 0.635, unit="mm", comment="small port height")
    SLOT_Z = scad.var("lower_slot_level", 2.667, unit="mm", comment="small port bottom level")
    MOUNT_X = scad.var("left_mount_axis", -4.4623, unit="mm", comment="left mounting bore axis")
    MOUNT_ASYM = scad.var("mount_axis_asymmetry", 0.0254, unit="mm", comment="measured asymmetry of mounting axes")
    MOUNT_Y = scad.var("mount_axis_y", -20.25, unit="mm", comment="mounting bore centre line")
    MOUNT_R = scad.var("mount_bore_radius", 0.95, unit="mm", comment="mounting bore radius")
    MOUNT_TOP_R = scad.var("mount_top_groove_radius", 1.7, unit="mm", comment="inner radius of annular top relief")
    MOUNT_STEP = scad.var("mount_shoulder_level", 13.4, unit="mm", comment="internal annular relief level")
    MOUNT_BEVEL = scad.var("mount_relief_bevel", 0.1, unit="mm", comment="annular relief bevel size")
    return BEVEL, CORE_H, CORE_R, COUNT, EAR, EAR_BACK, EAR_FRONT, EAR_Z, END_DIAG, ENTRY_RUN, FIRST, HEIGHT, KEY_BEVEL, KEY_FRONT, KEY_LEDGE, KEY_NECK, KEY_STEP_Z, KEY_Y1, KEY_Y2, LEDGE, LEFT_CLIP, LENGTH, LIP_Z, LOBE_R, LOBE_Z, LOWER_BACK, LOWER_FRONT, LOWER_H, LOWER_W, MOUNT_ASYM, MOUNT_BEVEL, MOUNT_R, MOUNT_STEP, MOUNT_TOP_R, MOUNT_X, MOUNT_Y, PITCH, POCKET_BACK, POCKET_FRONT, POCKET_W, POCKET_Z, RAIL_FRONT, RAMP_FRONT, RAMP_RISE, RAMP_Y, RIGHT_CLIP, SEAM, SHOULDER_Z, SLOT_H, SLOT_W, SLOT_Z, SOCKET_R, SOCKET_Z, VALLEY_Z, X0, YBACK, YFRONT, Z0

def _(mounting_annular_bevels):
    model = scad.Part(part_id="model", body=mounting_annular_bevels)
    return (model,)

# helper functions
def polygon_face(name, points, origin, x_axis, y_axis):
    """A datum-anchored polygon with driving dimensions and line directions."""
    _s = scad.make_sketch_rsketch(name=name, plane={"origin": origin, "x_axis": x_axis, "y_axis": y_axis})
    for _i, (_u, _v) in enumerate(points):
        _s = scad.add_point_rsketch(sketch=_s, point_id=f"p{_i}", x=_u, y=_v)
    for _i in range(len(points)):
        _s = scad.add_line_rsketch(sketch=_s, entity_id=f"e{_i}", start=f"p{_i}", end=f"p{(_i + 1) % len(points)}")
    _s = scad.constrain_fix_rsketch(sketch=_s, target="p0")
    for _i in range(1, len(points)):
        _a, _b = points[_i - 1], points[_i]
        if abs(float(_b[0] - _a[0])) < 0.000001:
            _s = scad.constrain_vertical_rsketch(sketch=_s, line=f"e{_i - 1}")
            _s = scad.constrain_distance_y_rsketch(sketch=_s, a=f"p{_i - 1}", b=f"p{_i}", value=_b[1] - _a[1])
        elif abs(float(_b[1] - _a[1])) < 0.000001:
            _s = scad.constrain_horizontal_rsketch(sketch=_s, line=f"e{_i - 1}")
            _s = scad.constrain_distance_x_rsketch(sketch=_s, a=f"p{_i - 1}", b=f"p{_i}", value=_b[0] - _a[0])
        else:
            _s = scad.constrain_distance_x_rsketch(sketch=_s, a=f"p{_i - 1}", b=f"p{_i}", value=_b[0] - _a[0])
            _s = scad.constrain_distance_y_rsketch(sketch=_s, a=f"p{_i - 1}", b=f"p{_i}", value=_b[1] - _a[1])
    return scad.make_face_from_sketch_rface(sketch=_s, profile="e0", require_fully_constrained=True)

def station(index, pitch, first, seam, count):
    """Middle stations comprise overlapping mirrored half modules."""
    _c = first + (index - 1) * pitch
    if index == 0:
        return (_c - seam, (_c - seam,), 0.0)
    if index == count - 1:
        return (_c - seam, (_c - seam,), 0.0)
    return (_c, (_c - seam, _c + seam), seam)
```

Operations, applied in order: `step_1` takes `before`, each step takes the previous step's result, and `step_2` returns `after`.
```python
def step_1(COUNT, FIRST, HEIGHT, PITCH, POCKET_BACK, POCKET_FRONT, POCKET_W, POCKET_Z, SEAM, Z0, before):
    _tools = []
    for _i in range(int(COUNT)):
        _c, _axes, _s = station(index=_i, pitch=PITCH, first=FIRST, seam=SEAM, count=int(COUNT))
        _tools.append(scad.make_box_rsolid(width=POCKET_W + 2 * _s, height=POCKET_FRONT - POCKET_BACK, depth=HEIGHT - POCKET_Z + 2.0, bottom_face_center=(_c, (POCKET_FRONT + POCKET_BACK) / 2, Z0 + POCKET_Z)))
    s1 = scad.cut_rsolid(before, _tools)
    return (s1,)

def step_2(COUNT, END_DIAG, FIRST, HEIGHT, KEY_BEVEL, KEY_FRONT, KEY_LEDGE, KEY_NECK, KEY_STEP_Z, KEY_Y1, KEY_Y2, LEFT_CLIP, PITCH, POCKET_FRONT, POCKET_Z, RIGHT_CLIP, SEAM, Z0, s1):
    _tools = []
    for _i in range(int(COUNT)):
        _c, _axes, _s = station(index=_i, pitch=PITCH, first=FIRST, seam=SEAM, count=int(COUNT))
        _neck = KEY_NECK / 2 + _s
        _step = _neck + KEY_LEDGE
        _diag = _step + KEY_BEVEL
        _outer = _diag + KEY_BEVEL
        _l = -_outer + (LEFT_CLIP if _i == 0 else 0.0)
        _r = _outer - (RIGHT_CLIP if _i == int(COUNT) - 1 else 0.0)
        _ld, _rd = (-_diag, _diag)
        if _i in (0, int(COUNT) - 1):
            _rd = _step + END_DIAG
        _ly, _ry = (KEY_Y2 + KEY_BEVEL, KEY_Y2 + KEY_BEVEL)
        if _i == 0:
            _ld, _ly = (_l, KEY_Y2)
        if _i == int(COUNT) - 1:
            _rd, _ry = (_r, KEY_Y2)
        _points = [(-_neck, POCKET_FRONT), (_neck, POCKET_FRONT), (_neck, KEY_Y1), (_step, KEY_Y1), (_step, KEY_Y2), (_rd, KEY_Y2), (_r, _ry), (_r, KEY_FRONT), (_l, KEY_FRONT), (_l, _ly), (_ld, KEY_Y2), (-_step, KEY_Y2), (-_step, KEY_Y1), (-_neck, KEY_Y1)]
        _points = [_p for _j, _p in enumerate(_points) if _j == 0 or _p != _points[_j - 1]]
        _f = polygon_face(name=f'key_{_i}', points=_points, origin=(_c, 0.0, Z0 + POCKET_Z + KEY_STEP_Z), x_axis=(1.0, 0.0, 0.0), y_axis=(0.0, 1.0, 0.0))
        _tools.append(scad.extrude_rsolid(profile=_f, direction=(0.0, 0.0, 1.0), distance=HEIGHT - POCKET_Z - KEY_STEP_Z + 2.0))
    after = scad.cut_rsolid(s1, _tools)
    return (after,)
```

Image 1 shows `before`. Image 2 shows four candidate results A-D. Each image shows the part in panels: two opposite isometric views (camera at +X,-Y,+Z, then at -X,+Y,-Z; Z up), an X-ray wireframe from the first view's direction (visible edges solid, hidden edges dashed) and, when the change is small, a DETAIL panel that zooms on the orange box drawn in one of the views. All images in this question share the same scale, framing and zoom box.
Which candidate is `after`, the result of applying all 2 operations to `before`?

## Files

- Image 1: `/workspace/inputs/image1.png`
- Image 2: `/workspace/inputs/image2.png`

## Answer

Write a single letter (A, B, C or D) to `/workspace/answer.txt`.
