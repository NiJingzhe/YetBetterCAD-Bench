# Identify a CAD operation

The code uses the SimpleCADAPI Python SDK (`scad`); `before` is the solid before this operation and the function returns the new solid `after`.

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

Image 1 shows `before`, image 2 shows `after`. Each image shows the part in four panels: two opposite isometric views (camera at +X,-Y,+Z, then at -X,+Y,-Z; Z up), an X-ray wireframe from the first view's direction (visible edges solid, hidden edges dashed), and a DETAIL panel that zooms on the orange box drawn in one of the views. All images in this question share the same scale, framing and zoom box.

Which operation turns `before` into `after`?

Option A:
```python
def step(BODY_H, POCKET_D, POCKET_H, POCKET_W, POCKET_Y, before):
    _tool = scad.make_box_rsolid(width=POCKET_W, height=POCKET_D, depth=POCKET_H + 2.0, bottom_face_center=(0, POCKET_Y, BODY_H / 2 - POCKET_H))
    after = scad.cut_rsolid(before, _tool)
    return (after,)
```

Option B:
```python
def step(BODY_H, POCKET_D, POCKET_H, POCKET_W, POCKET_Y, before):
    _tool = scad.make_box_rsolid(width=POCKET_W, height=POCKET_D, depth=POCKET_H + 2.0, bottom_face_center=(0, POCKET_Y, BODY_H / 2 - POCKET_H))
    after = scad.union_rsolid(before, _tool)
    return (after,)
```

Option C:
```python
def step(BODY_H, BODY_W, POCKET_H, POCKET_W, POCKET_Y, before):
    _tool = scad.make_box_rsolid(width=POCKET_W, height=BODY_W, depth=POCKET_H + 2.0, bottom_face_center=(0, POCKET_Y, BODY_H / 2 - POCKET_H))
    after = scad.cut_rsolid(before, _tool)
    return (after,)
```

Option D:
```python
def step(POCKET_D, POCKET_H, POCKET_W, POCKET_Y, RIM_H, before):
    _tool = scad.make_box_rsolid(width=POCKET_W, height=POCKET_D, depth=POCKET_H + 2.0, bottom_face_center=(0, POCKET_Y, RIM_H / 2 - POCKET_H))
    after = scad.cut_rsolid(before, _tool)
    return (after,)
```

## Files

- Image 1: `/workspace/inputs/image1.png`
- Image 2: `/workspace/inputs/image2.png`

## Answer

Write a single letter (A, B, C or D) to `/workspace/answer.txt`.
