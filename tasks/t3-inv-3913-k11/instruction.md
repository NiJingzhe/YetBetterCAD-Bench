# Identify a CAD operation

The code uses the SimpleCADAPI Python SDK (`scad`); `before` is the solid before this operation and the function returns the new solid `after`.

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
```

Image 1 shows `before`, image 2 shows `after`. Each image shows the part in three panels: two opposite isometric views (left: camera at +X,-Y,+Z; middle: camera at -X,+Y,-Z; Z up) and an X-ray wireframe from the left view's direction (visible edges solid, hidden edges dashed). All images in this question share the same scale and framing.

Which operation turns `before` into `after`?

Option A:
```python
def step(BLOCK_DEPTH, CASE_EXT, FLANGE_T, FLANGE_Y, SOCKET_DEPTH, SOCKET_H, SOCKET_W, SOCKET_X, SOCKET_Z, before):
    _nose = FLANGE_Y + FLANGE_T + CASE_EXT + BLOCK_DEPTH
    _tools = []
    for _sign in (-1, 1):
        _tools.append(scad.make_box_rsolid(width=SOCKET_W, height=SOCKET_DEPTH + 2, depth=SOCKET_H, bottom_face_center=(_sign * SOCKET_X, _nose - (SOCKET_DEPTH - 2) / 2, SOCKET_Z - SOCKET_H / 2)))
    after = scad.cut_rsolid(before, _tools)
    return (after,)
```

Option B:
```python
def step(BLOCK_DEPTH, CASE_EXT, FLANGE_T, FLANGE_Y, SIDE_X_RUN, SOCKET_DEPTH, SOCKET_H, SOCKET_W, SOCKET_X, SOCKET_Z, before):
    _nose = FLANGE_Y + FLANGE_T + CASE_EXT + BLOCK_DEPTH
    _tools = []
    for _sign in (-1, 1):
        _tools.append(scad.make_box_rsolid(width=SOCKET_W, height=SOCKET_DEPTH + 2, depth=SOCKET_H, bottom_face_center=(_sign * SOCKET_X, _nose - (SOCKET_DEPTH - 2) / 2, SOCKET_Z - SIDE_X_RUN / 2)))
    after = scad.cut_rsolid(before, _tools)
    return (after,)
```

Option C:
```python
def step(BLOCK_DEPTH, CASE_EXT, FLANGE_R, FLANGE_T, FLANGE_Y, SOCKET_DEPTH, SOCKET_H, SOCKET_X, SOCKET_Z, before):
    _nose = FLANGE_Y + FLANGE_T + CASE_EXT + BLOCK_DEPTH
    _tools = []
    for _sign in (-1, 1):
        _tools.append(scad.make_box_rsolid(width=FLANGE_R, height=SOCKET_DEPTH + 2, depth=SOCKET_H, bottom_face_center=(_sign * SOCKET_X, _nose - (SOCKET_DEPTH - 2) / 2, SOCKET_Z - SOCKET_H / 2)))
    after = scad.cut_rsolid(before, _tools)
    return (after,)
```

Option D:
```python
def step(BLOCK_DEPTH, CASE_EXT, FLANGE_T, FLANGE_Y, SOCKET_DEPTH, SOCKET_H, SOCKET_W, SOCKET_X, SOCKET_Z, before):
    _nose = FLANGE_Y + FLANGE_T + CASE_EXT + BLOCK_DEPTH
    _tools = []
    for _sign in (-1, 1):
        _tools.append(scad.make_box_rsolid(width=SOCKET_W, height=SOCKET_DEPTH + 2, depth=SOCKET_H, bottom_face_center=(_sign * SOCKET_X, _nose - (SOCKET_DEPTH - 2) / 2, SOCKET_Z - SOCKET_H / 2)))
    after = scad.union_rsolid(before, _tools)
    return (after,)
```

## Files

- Image 1: `/workspace/inputs/image1.png`
- Image 2: `/workspace/inputs/image2.png`

## Answer

Write a single letter (A, B, C or D) to `/workspace/answer.txt`.
