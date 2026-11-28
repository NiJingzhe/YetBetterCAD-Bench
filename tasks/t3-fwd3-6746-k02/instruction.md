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

# helper functions
def face_sel(kind, normal=None, center=None):
    _p = [ql.prop("geom.type", "==", kind)]
    for _c, _v in zip("xyz", normal or ()):
        _p += [ql.prop(f"geom.normal.{_c}", ">", _v - 0.001), ql.prop(f"geom.normal.{_c}", "<", _v + 0.001)]
    for _c, (_lo, _hi) in (center or {}).items():
        _p += [ql.prop(f"geom.center.{_c}", ">", _lo), ql.prop(f"geom.center.{_c}", "<", _hi)]
    return ql.faces().where(ql.and_(*_p))

def orthogonal_face(name, points, plane):
    """An anchored orthogonal polygon with driving segment lengths."""
    _s = scad.make_sketch_rsketch(name=name, plane=plane)
    for _i, (_u, _v) in enumerate(points):
        _s = scad.add_point_rsketch(sketch=_s, point_id=f"p{_i}", x=_u, y=_v)
    for _i in range(len(points)):
        _j = (_i + 1) % len(points)
        _s = scad.add_line_rsketch(sketch=_s, entity_id=f"e{_i}", start=f"p{_i}", end=f"p{_j}")
        if abs(float(points[_i][1] - points[_j][1])) < 1e-8:
            _s = scad.constrain_horizontal_rsketch(sketch=_s, line=f"e{_i}")
        else:
            _s = scad.constrain_vertical_rsketch(sketch=_s, line=f"e{_i}")
        if _i < len(points) - 2:
            _length = abs(points[_i][0] - points[_j][0]) + abs(points[_i][1] - points[_j][1])
            _s = scad.constrain_length_rsketch(sketch=_s, line=f"e{_i}", value=_length)
    _s = scad.constrain_fix_rsketch(sketch=_s, target="p0")
    return scad.make_face_from_sketch_rface(sketch=_s, profile="e0", require_fully_constrained=True)
```

Operations, applied in order: `step_1` takes `before`, each step takes the previous step's result, and `step_3` returns `after`.
```python
def step_1(BODY_D, BODY_W, RIM_H, RIM_W, RIM_Y, before):
    _pts = [(-RIM_W / 2, 0), (-BODY_W / 2, 0), (-BODY_W / 2, BODY_D / 2), (BODY_W / 2, BODY_D / 2), (BODY_W / 2, 0), (RIM_W / 2, 0), (RIM_W / 2, RIM_Y), (-RIM_W / 2, RIM_Y)]
    _face = orthogonal_face(name='front_rim', points=_pts, plane={'origin': (0, 0, -RIM_H / 2), 'x_axis': (1, 0, 0), 'y_axis': (0, 1, 0)})
    _rim = scad.extrude_rsolid(profile=_face, direction=(0, 0, 1), distance=RIM_H)
    s1 = scad.union_rsolid(before, _rim)
    return (s1,)

def step_2(BODY_D, BODY_H, LUG_R, LUG_W, LUG_Y, LUG_Z, s1):
    _face = orthogonal_face(name='mounting_lug', points=[(-LUG_W / 2, LUG_Y - LUG_R), (LUG_W / 2, LUG_Y - LUG_R), (LUG_W / 2, -BODY_D / 2), (-LUG_W / 2, -BODY_D / 2)], plane={'origin': (0, 0, LUG_Z - LUG_R), 'x_axis': (1, 0, 0), 'y_axis': (0, 1, 0)})
    _lug = scad.extrude_rsolid(profile=_face, direction=(0, 0, 1), distance=BODY_H / 2 - LUG_Z + LUG_R)
    s2 = scad.union_rsolid(s1, _lug)
    return (s2,)

def step_3(BODY_H, LUG_R, LUG_Y, LUG_Z, s2):
    _back = face_sel(kind='PLANE', normal=(0, -1, 0), center={'y': (LUG_Y - LUG_R - 0.01, LUG_Y - LUG_R + 0.01)})
    _bottom = face_sel(kind='PLANE', normal=(0, 0, -1), center={'z': (LUG_Z - LUG_R - 0.01, LUG_Z - LUG_R + 0.01)})
    _top = face_sel(kind='PLANE', normal=(0, 0, 1), center={'z': (BODY_H / 2 - 0.01, BODY_H / 2 + 0.01)})
    _edges = []
    _edges.extend(_back.shared_boundary(_bottom, to_kind='edge').exactly(1).resolve(s2))
    _edges.extend(_back.shared_boundary(_top, to_kind='edge').exactly(1).resolve(s2))
    after = scad.fillet_rsolid(solid=s2, edges=_edges, radius=LUG_R)
    return (after,)
```

Image 1 shows `before`. Image 2 shows four candidate results A-D. Each image shows the part in panels: two opposite isometric views (camera at +X,-Y,+Z, then at -X,+Y,-Z; Z up), an X-ray wireframe from the first view's direction (visible edges solid, hidden edges dashed) and, when the change is small, a DETAIL panel that zooms on the orange box drawn in one of the views. All images in this question share the same scale, framing and zoom box.
Which candidate is `after`, the result of applying all 3 operations to `before`?

## Files

- Image 1: `/workspace/inputs/image1.png`
- Image 2: `/workspace/inputs/image2.png`

## Answer

Write a single letter (A, B, C or D) to `/workspace/answer.txt`.
