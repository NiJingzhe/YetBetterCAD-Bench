# Predict the result of 3 CAD operations

The code uses the SimpleCADAPI Python SDK (`scad`); `before` is the solid before the operation(s) and `after` is the resulting solid.

Parameters:
```python
def _():
    # ---- params ----
    FLANGE_SIZE = scad.var(name="flange_size", default=20.0, unit="mm", comment="Square mounting flange")
    FLANGE_T = scad.var(name="flange_t", default=1.0667, unit="mm", comment="Flange thickness")
    FLANGE_Y = scad.var(name="flange_y", default=-0.7272, unit="mm", comment="Rear face datum of flange")
    CASE_W = scad.var(name="case_w", default=18.2666, unit="mm", comment="Housing width")
    CASE_H = scad.var(name="case_h", default=18.3334, unit="mm", comment="Housing height")
    CASE_EXT = scad.var(name="case_extension", default=2.8, unit="mm", comment="Equal housing extension from either flange face")
    REAR_TAPER = scad.var(name="rear_taper_inset", default=0.4667, unit="mm", comment="Rear cap inset")
    REAR_ANGLE = scad.var(name="rear_taper_angle", default=20.0, unit="deg", comment="Rear taper to the axis")
    FRONT_TAPER = scad.var(name="front_taper_inset", default=1.0667, unit="mm", comment="Front cap inset")
    FRONT_ANGLE = scad.var(name="front_taper_angle", default=30.0, unit="deg", comment="Front taper to the axis")
    FLANGE_R = scad.var(name="flange_r", default=2.0, unit="mm", comment="Four flange corners")
    REAR_R = scad.var(name="rear_corner_r", default=1.1, unit="mm", comment="Rear right corner radius")
    R_INCREMENT = scad.var(name="corner_r_increment", default=0.0667, unit="mm", comment="Difference between paired rear corner radii")
    FRONT_R = scad.var(name="front_corner_r", default=1.1333, unit="mm", comment="Front lower corner radius")
    FRONT_R_TOP = scad.var(name="front_upper_corner_r", default=1.2, unit="mm", comment="Front upper corner radius")
    PAD_W = scad.var(name="pad_w", default=16.0, unit="mm", comment="Connector pedestal width")
    PAD_Z = scad.var(name="pad_z", default=0.3707, unit="mm", comment="Pedestal centre height")
    PAD_H = scad.var(name="pad_h", default=8.3333, unit="mm", comment="Pedestal height")
    PAD_T = scad.var(name="pad_t", default=0.6667, unit="mm", comment="Pedestal projection")
    PAD_R = scad.var(name="pad_r", default=0.6667, unit="mm", comment="Pedestal corner radius")
    PAD_INSET = scad.var(name="pad_inset", default=0.5333, unit="mm", comment="Inset at pedestal taper")
    PAD_ANGLE = scad.var(name="pad_taper_angle", default=60.0, unit="deg", comment="Pedestal taper to the axis")
    BLOCK_W = scad.var(name="block_w", default=13.7334, unit="mm", comment="Front block width")
    BLOCK_BOTTOM = scad.var(name="block_bottom", default=-2.6167, unit="mm", comment="Front block bottom")
    BLOCK_TOP = scad.var(name="block_top", default=3.3166, unit="mm", comment="Shoulder height")
    BLOCK_DEPTH = scad.var(name="block_depth", default=4.1867, unit="mm", comment="Projection from front housing cap")
    KEY_W = scad.var(name="key_w", default=4.0, unit="mm", comment="Centred upper key width")
    KEY_TOP = scad.var(name="key_top", default=4.85, unit="mm", comment="Key top")
    ROOT_R = scad.var(name="root_r", default=0.1333, unit="mm", comment="Eight axial corner rounds")
    NOSE_R = scad.var(name="nose_r", default=0.2667, unit="mm", comment="Front perimeter round and socket lead-in")
    NOTCH_X = scad.var(name="notch_x", default=3.3949, unit="mm", comment="Right pedestal clearance boundary")
    NOTCH_ASYM = scad.var(name="notch_asymmetry", default=0.0047, unit="mm", comment="Observed difference between left and right clearances")
    SOCKET_X = scad.var(name="socket_x", default=3.8, unit="mm", comment="Symmetric socket centres")
    SOCKET_W = scad.var(name="socket_w", default=1.6, unit="mm", comment="Socket width")
    SOCKET_H = scad.var(name="socket_h", default=4.0, unit="mm", comment="Socket height")
    SOCKET_Z = scad.var(name="socket_z", default=0.3833, unit="mm", comment="Socket centre height")
    SOCKET_DEPTH = scad.var(name="socket_depth", default=4.0, unit="mm", comment="Blind socket depth")
    PIN_X = scad.var(name="pin_datum_x", default=0.0333, unit="mm", comment="Rear pin and pocket datum")
    PIN_PITCH = scad.var(name="pin_pitch", default=7.12, unit="mm", comment="Spacing of the three rear pins")
    PIN_R = scad.var(name="pin_r", default=1.0267, unit="mm", comment="Outer pin radius")
    CENTRE_PIN_R = scad.var(name="centre_pin_r", default=2.0933, unit="mm", comment="Centre pin radius")
    PIN_LENGTH = scad.var(name="pin_length", default=3.5333, unit="mm", comment="Rear pin projection")
    PIN_TIP = scad.var(name="pin_tip", default=0.8, unit="mm", comment="45 degree pin tip length")
    POCKET_W = scad.var(name="pocket_w", default=6.6667, unit="mm", comment="Rear polarizing pocket width")
    POCKET_H = scad.var(name="pocket_h", default=4.1867, unit="mm", comment="Rear polarizing pocket height")
    POCKET_Z = scad.var(name="pocket_top", default=-4.18, unit="mm", comment="Rear pocket upper wall")
    POCKET_DEPTH = scad.var(name="pocket_depth", default=5.6, unit="mm", comment="Rear pocket depth")
    TAB_LENGTH = scad.var(name="tab_length", default=3.8, unit="mm", comment="Rear tab projection")
    TAB_ANGLE = scad.var(name="tab_side_angle", default=25.0, unit="deg", comment="Tab side taper")
    TAB_W = scad.var(name="top_tab_w", default=1.2, unit="mm", comment="Top tab width")
    TAB_T = scad.var(name="top_tab_t", default=0.2667, unit="mm", comment="Top tab thickness")
    TAB_Z = scad.var(name="top_tab_z", default=7.84, unit="mm", comment="Top tab lower face")
    TAB_SHOULDER = scad.var(name="top_tab_shoulder", default=2.9422, unit="mm", comment="Straight length of top tab")
    TAB_CHAMFER = scad.var(name="top_tab_chamfer", default=0.473, unit="mm", comment="Top tab tip truncation")
    SIDE_TAB_X = scad.var(name="side_tab_x", default=-6.8667, unit="mm", comment="Side tab centre")
    SIDE_TAB_Z = scad.var(name="side_tab_z", default=4.9067, unit="mm", comment="Side tab centre height")
    SIDE_TAB_W = scad.var(name="side_tab_w", default=1.0667, unit="mm", comment="Side tab width")
    SIDE_TAB_T = scad.var(name="side_tab_t", default=0.5333, unit="mm", comment="Side tab thickness")
    SIDE_X_RUN = scad.var(name="side_tab_straight_x", default=3.0851, unit="mm", comment="Side taper shoulder distance")
    SIDE_Z_RUN = scad.var(name="side_tab_straight_z", default=3.2505, unit="mm", comment="Thickness taper shoulder distance")
    SIDE_CHAMFER = scad.var(name="side_tab_chamfer", default=0.195, unit="mm", comment="Side tab tip truncation")
    return BLOCK_BOTTOM, BLOCK_DEPTH, BLOCK_TOP, BLOCK_W, CASE_EXT, CASE_H, CASE_W, CENTRE_PIN_R, FLANGE_R, FLANGE_SIZE, FLANGE_T, FLANGE_Y, FRONT_ANGLE, FRONT_R, FRONT_R_TOP, FRONT_TAPER, KEY_TOP, KEY_W, NOSE_R, NOTCH_ASYM, NOTCH_X, PAD_ANGLE, PAD_H, PAD_INSET, PAD_R, PAD_T, PAD_W, PAD_Z, PIN_LENGTH, PIN_PITCH, PIN_R, PIN_TIP, PIN_X, POCKET_DEPTH, POCKET_H, POCKET_W, POCKET_Z, REAR_ANGLE, REAR_R, REAR_TAPER, ROOT_R, R_INCREMENT, SIDE_CHAMFER, SIDE_TAB_T, SIDE_TAB_W, SIDE_TAB_X, SIDE_TAB_Z, SIDE_X_RUN, SIDE_Z_RUN, SOCKET_DEPTH, SOCKET_H, SOCKET_W, SOCKET_X, SOCKET_Z, TAB_ANGLE, TAB_CHAMFER, TAB_LENGTH, TAB_SHOULDER, TAB_T, TAB_W, TAB_Z

def _(pedestal_taper):
    model = scad.Part(part_id="model", body=pedestal_taper)
    return (model,)

# helper functions
def face_sel(kind, normal=None, center=None, area=None):
    _p = [ql.prop("geom.type", "==", kind)]
    for _c, _v in zip("xyz", normal or ()):
        _p += [ql.prop(f"geom.normal.{_c}", ">", _v - 0.001), ql.prop(f"geom.normal.{_c}", "<", _v + 0.001)]
    for _c, (_lo, _hi) in (center or {}).items():
        _p += [ql.prop(f"geom.center.{_c}", ">", _lo), ql.prop(f"geom.center.{_c}", "<", _hi)]
    if area:
        _p += [ql.prop("geom.area", ">", area[0]), ql.prop("geom.area", "<", area[1])]
    return ql.faces().where(ql.and_(*_p))

def polygon_face(name, points, plane):
    """Close and dimension a polygon, preserving horizontal/vertical relations."""
    _s = scad.make_sketch_rsketch(name=name, plane=plane)
    _count = len(points)
    for _i, (_u, _v) in enumerate(points):
        _s = scad.add_point_rsketch(sketch=_s, point_id=f"p{_i}", x=_u, y=_v)
    for _i in range(_count):
        _s = scad.add_line_rsketch(sketch=_s, entity_id=f"e{_i}", start=f"p{_i}", end=f"p{(_i + 1) % _count}")
    _s = scad.constrain_fix_rsketch(sketch=_s, target="p0")
    for _axis in (0, 1):
        _parent = list(range(_count))
        for _i in range(_count):
            _j = (_i + 1) % _count
            if abs(float(points[_i][_axis] - points[_j][_axis])) < 0.0000001:
                _a, _b = _i, _j
                while _parent[_a] != _a:
                    _a = _parent[_a]
                while _parent[_b] != _b:
                    _b = _parent[_b]
                if _a != _b:
                    if _axis == 0:
                        _s = scad.constrain_vertical_rsketch(sketch=_s, line=f"e{_i}")
                    else:
                        _s = scad.constrain_horizontal_rsketch(sketch=_s, line=f"e{_i}")
                    _parent[_b] = _a
        _roots = []
        for _i in range(_count):
            _root = _i
            while _parent[_root] != _root:
                _root = _parent[_root]
            _roots.append(_root)
        _done = {_roots[0]}
        for _i in range(1, _count):
            if _roots[_i] not in _done:
                if _axis == 0:
                    _s = scad.constrain_distance_x_rsketch(sketch=_s, a="p0", b=f"p{_i}", value=points[_i][0] - points[0][0])
                else:
                    _s = scad.constrain_distance_y_rsketch(sketch=_s, a="p0", b=f"p{_i}", value=points[_i][1] - points[0][1])
                _done.add(_roots[_i])
    return scad.make_face_from_sketch_rface(sketch=_s, profile="e0", require_fully_constrained=True)
```

Operations, applied in order: `step_1` takes `before`, each step takes the previous step's result, and `step_3` returns `after`.
```python
def step_1(CASE_EXT, FLANGE_Y, PIN_X, POCKET_DEPTH, POCKET_H, POCKET_W, POCKET_Z, before):
    _rear = FLANGE_Y - CASE_EXT
    _tool = scad.make_box_rsolid(width=POCKET_W, height=POCKET_DEPTH + 2, depth=POCKET_H, bottom_face_center=(PIN_X, _rear + (POCKET_DEPTH - 2) / 2, POCKET_Z - POCKET_H))
    s1 = scad.cut_rsolid(before, _tool)
    return (s1,)

def step_2(BLOCK_DEPTH, CASE_EXT, FLANGE_T, FLANGE_Y, SOCKET_DEPTH, SOCKET_H, SOCKET_W, SOCKET_X, SOCKET_Z, s1):
    _nose = FLANGE_Y + FLANGE_T + CASE_EXT + BLOCK_DEPTH
    _tools = []
    for _sign in (-1, 1):
        _tools.append(scad.make_box_rsolid(width=SOCKET_W, height=SOCKET_DEPTH + 2, depth=SOCKET_H, bottom_face_center=(_sign * SOCKET_X, _nose - (SOCKET_DEPTH - 2) / 2, SOCKET_Z - SOCKET_H / 2)))
    s2 = scad.cut_rsolid(s1, _tools)
    return (s2,)

def step_3(BLOCK_DEPTH, BLOCK_TOP, CASE_EXT, FLANGE_T, FLANGE_Y, KEY_TOP, KEY_W, NOTCH_ASYM, NOTCH_X, PAD_T, s2):
    _y = FLANGE_Y + FLANGE_T + CASE_EXT
    _end = _y + BLOCK_DEPTH + 2
    _left, _right = (-NOTCH_X - NOTCH_ASYM - PAD_T, NOTCH_X + PAD_T)
    _face = polygon_face(name='clearance_bevel_tool', points=[(_left, _y), (-KEY_W / 2, _y), (-KEY_W / 2, _end - 1), (KEY_W / 2, _end - 1), (KEY_W / 2, _y), (_right, _y), (_right, _end), (_left, _end)], plane={'origin': (0, 0, BLOCK_TOP), 'x_axis': (1, 0, 0), 'y_axis': (0, 1, 0)})
    _tool = scad.extrude_rsolid(profile=_face, direction=(0, 0, 1), distance=KEY_TOP - BLOCK_TOP + 2)
    _cap = face_sel(kind='PLANE', normal=(0, -1, 0), center={'y': (_y - 0.01, _y + 0.01)})
    _edges = []
    for _sign, _x in ((-1, _left), (1, _right)):
        _wall = face_sel(kind='PLANE', normal=(_sign, 0, 0), center={'x': (_x - 0.01, _x + 0.01)})
        _edges.extend(_cap.shared_boundary(_wall, to_kind='edge').exactly(1).resolve(_tool))
    _tool = scad.chamfer_rsolid(solid=_tool, edges=_edges, distance=PAD_T)
    after = scad.cut_rsolid(s2, _tool)
    return (after,)
```

Image 1 shows `before`. Image 2 shows four candidate results A-D. Each image shows the part in panels: two opposite isometric views (camera at +X,-Y,+Z, then at -X,+Y,-Z; Z up), an X-ray wireframe from the first view's direction (visible edges solid, hidden edges dashed) and, when the change is small, a DETAIL panel that zooms on the orange box drawn in one of the views. All images in this question share the same scale, framing and zoom box.
Which candidate is `after`, the result of applying all 3 operations to `before`?

## Files

- Image 1: `/workspace/inputs/image1.png`
- Image 2: `/workspace/inputs/image2.png`

## Answer

Write a single letter (A, B, C or D) to `/workspace/answer.txt`.
