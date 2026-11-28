# Predict the result of 3 CAD operations

The code uses the SimpleCADAPI Python SDK (`scad`); `before` is the solid before the operation(s) and `after` is the resulting solid.

Parameters:
```python
def _():
    # ---- params ----
    BODY_W = scad.var("body_width", 20.36, unit="mm", comment="Housing width before rounding")
    BODY_D = scad.var("body_depth", 21.46, unit="mm", comment="Housing depth before rounding")
    BODY_H = scad.var("body_height", 47.8, unit="mm", comment="Housing height, centered on the datum")
    BODY_R = scad.var("body_round", 5.0, unit="mm", comment="Vertical and bottom housing rounds")
    RIM_W = scad.var("rim_width", 23.6, unit="mm", comment="Front reinforcing rim width")
    RIM_Y = scad.var("rim_front", 12.3725, unit="mm", comment="Front rim projection from the center")
    RIM_H = scad.var("rim_height", 35.5, unit="mm", comment="Centered reinforcing rim height")
    RIM_R = scad.var("rim_round", 6.15, unit="mm", comment="Outer front corner radius")
    LUG_W = scad.var("lug_width", 7.85, unit="mm", comment="Rear mounting lug width")
    LUG_Y = scad.var("lug_axis_y", -15.51, unit="mm", comment="Common mounting bore axis datum")
    LUG_Z = scad.var("lug_first_z", 4.05, unit="mm", comment="First mounting station")
    PITCH = scad.var("station_pitch", 8.065, unit="mm", comment="Shared three-position spacing")
    LUG_R = scad.var("lug_radius", 3.72, unit="mm", comment="Lug end rounds and side relief arc radius")
    WEB_T = scad.var("web_thickness", 1.85, unit="mm", comment="Central membrane of the mounting lug")
    WALL = scad.var("lug_wall", 0.815, unit="mm", comment="End walls and counterbore depth")
    BRIDGE_H = scad.var("bridge_height", 1.58, unit="mm", comment="Flat portion between side relief arcs")
    BRIDGE_R = scad.var("bridge_radius", 0.25, unit="mm", comment="Small side relief corner arcs")
    BORE_R = scad.var("mount_bore_radius", 2.39, unit="mm", comment="Three transverse through bores")
    CBORE_R = scad.var("counterbore_radius", 3.075, unit="mm", comment="Concentric counterbores on both sides")
    POCKET_W = scad.var("top_pocket_width", 12.5, unit="mm", comment="Rectangular top recess width")
    POCKET_D = scad.var("top_pocket_depth", 15.0, unit="mm", comment="Rectangular top recess depth in Y")
    POCKET_Y = scad.var("top_pocket_center_y", -1.35, unit="mm", comment="Recess center offset from housing center")
    POCKET_H = scad.var("top_pocket_height", 12.5, unit="mm", comment="Top recess plunge depth")
    SOCKET_R = scad.var("socket_radius", 5.6, unit="mm", comment="Central bottom socket radius")
    SOCKET_H = scad.var("socket_depth", 10.0, unit="mm", comment="Depth of keyed bottom socket")
    KEY_R = scad.var("key_radius", 1.0, unit="mm", comment="Half-width and end radius of keyways")
    KEY_X = scad.var("key_x_reach", 7.18, unit="mm", comment="X keyway end-center distance")
    KEY_Y = scad.var("key_y_reach", 7.67, unit="mm", comment="Y keyway end-center distance")
    SCALLOP_X = scad.var("scallop_x", 7.85, unit="mm", comment="Symmetric rear scallop axes")
    SCALLOP_R = scad.var("scallop_radius", 2.5, unit="mm", comment="Rear shallow scallop radius")
    SCALLOP_Y = scad.var("scallop_floor_y", -9.84, unit="mm", comment="Rear scallop floor")
    return BODY_D, BODY_H, BODY_R, BODY_W, BORE_R, BRIDGE_H, BRIDGE_R, CBORE_R, KEY_R, KEY_X, KEY_Y, LUG_R, LUG_W, LUG_Y, LUG_Z, PITCH, POCKET_D, POCKET_H, POCKET_W, POCKET_Y, RIM_H, RIM_R, RIM_W, RIM_Y, SCALLOP_R, SCALLOP_X, SCALLOP_Y, SOCKET_H, SOCKET_R, WALL, WEB_T

def _(rear_scallop_pattern):
    model = scad.Part(part_id="model", body=rear_scallop_pattern)
    return (model,)
```

Operations, applied in order: `step_1` takes `before`, each step takes the previous step's result, and `step_3` returns `after`.
```python
def step_1(BORE_R, CBORE_R, LUG_W, LUG_Y, LUG_Z, PITCH, WALL, before):
    _tools = []
    for _i in range(3):
        _z = LUG_Z + _i * PITCH
        _tools.append(scad.make_cylinder_rsolid(radius=BORE_R, height=LUG_W + 4.0, bottom_face_center=(-LUG_W / 2 - 2.0, LUG_Y, _z), axis=(1, 0, 0)))
        for _side in (-1, 1):
            _tools.append(scad.make_cylinder_rsolid(radius=CBORE_R, height=WALL + 2.0, bottom_face_center=(_side * (LUG_W / 2 - WALL), LUG_Y, _z), axis=(_side, 0, 0)))
    s1 = scad.cut_rsolid(before, _tools)
    return (s1,)

def step_2(BODY_H, POCKET_D, POCKET_H, POCKET_W, POCKET_Y, s1):
    _tool = scad.make_box_rsolid(width=POCKET_W, height=POCKET_D, depth=POCKET_H + 2.0, bottom_face_center=(0, POCKET_Y, BODY_H / 2 - POCKET_H))
    s2 = scad.cut_rsolid(s1, _tool)
    return (s2,)

def step_3(BODY_H, KEY_R, KEY_X, KEY_Y, SOCKET_H, SOCKET_R, s2):
    _z = -BODY_H / 2 - 2.0
    _h = SOCKET_H + 2.0
    _tool = scad.make_cylinder_rsolid(radius=SOCKET_R, height=_h, bottom_face_center=(0, 0, _z), axis=(0, 0, 1))
    _tools = [_tool]
    for _side in (-1, 1):
        _tools.append(scad.make_box_rsolid(width=KEY_X, height=2 * KEY_R, depth=_h, bottom_face_center=(_side * KEY_X / 2, 0, _z)))
        _tools.append(scad.make_cylinder_rsolid(radius=KEY_R, height=_h, bottom_face_center=(_side * KEY_X, 0, _z), axis=(0, 0, 1)))
        _tools.append(scad.make_box_rsolid(width=2 * KEY_R, height=KEY_Y, depth=_h, bottom_face_center=(0, _side * KEY_Y / 2, _z)))
        _tools.append(scad.make_cylinder_rsolid(radius=KEY_R, height=_h, bottom_face_center=(0, _side * KEY_Y, _z), axis=(0, 0, 1)))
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
