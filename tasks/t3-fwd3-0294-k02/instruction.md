# Predict the result of 3 CAD operations

The code uses the SimpleCADAPI Python SDK (`scad`); `before` is the solid before the operation(s) and `after` is the resulting solid.

Parameters:
```python
def _():
    # ---- params ----
    OUTER_R = scad.var("outer_r", 114.25, unit="mm", comment="rotor outer radius")
    WEB_R = scad.var("web_r", 101.55, unit="mm", comment="main web radius")
    WEB_T = scad.var("web_t", 16.35, unit="mm", comment="main web thickness")
    RIM_T = scad.var("rim_t", 8.175, unit="mm", comment="outer rim thickness")
    MOUNT_R = scad.var("mount_r", 105.5, unit="mm", comment="mount-hole pitch radius")
    MOUNT_D = scad.var("mount_d", 7.0, unit="mm", comment="mount-hole diameter")
    HUB_R = scad.var("hub_r", 16.88, unit="mm", comment="raised hub skirt radius")
    SHAFT_R = scad.var("shaft_r", 10.0, unit="mm", comment="central shaft radius")
    HUB_H = scad.var("hub_h", 9.0, unit="mm", comment="hub skirt height")
    SHAFT_H = scad.var("shaft_h", 10.0, unit="mm", comment="central shaft extension")
    VANE_T = scad.var("vane_t", 3.0, unit="mm", comment="tangential vane thickness")
    VANE_FILLET_R = scad.var("vane_fillet_r", 6.35, unit="mm", comment="vane-root blend radius")
    HUB_CLEAR_R = scad.var("hub_clear_r", 20.05, unit="mm", comment="lower hub clearance radius")
    return HUB_CLEAR_R, HUB_H, HUB_R, MOUNT_D, MOUNT_R, OUTER_R, RIM_T, SHAFT_H, SHAFT_R, VANE_FILLET_R, VANE_T, WEB_R, WEB_T

def _(center_shaft):
    model = scad.Part(part_id="model", body=center_shaft)
    return (model,)
```

Operations, applied in order: `step_1` takes `before`, each step takes the previous step's result, and `step_3` returns `after`.
```python
def step_1(OUTER_R, RIM_T, WEB_R, WEB_T, before):
    _s = scad.make_sketch_rsketch(name='outer_rim', plane={'origin': (0.0, 0.0, WEB_T - RIM_T), 'x_axis': (1.0, 0.0, 0.0), 'y_axis': (0.0, 1.0, 0.0)})
    _s = scad.add_point_rsketch(sketch=_s, point_id='center', x=0.0, y=0.0)
    _s = scad.add_circle_rsketch(sketch=_s, entity_id='outer', center='center', radius=OUTER_R)
    _s = scad.add_circle_rsketch(sketch=_s, entity_id='inner', center='center', radius=WEB_R)
    _s = scad.constrain_fix_rsketch(sketch=_s, target='center')
    _s = scad.constrain_radius_rsketch(sketch=_s, circle='outer', value=OUTER_R)
    _s = scad.constrain_radius_rsketch(sketch=_s, circle='inner', value=WEB_R)
    _face = scad.make_face_from_sketch_rface(sketch=_s, profile='outer', inner_profiles=['inner'], require_fully_constrained=True)
    _rim = scad.extrude_rsolid(profile=_face, direction=(0.0, 0.0, 1.0), distance=RIM_T)
    s1 = scad.union_rsolid(before, _rim)
    return (s1,)

def step_2(MOUNT_D, MOUNT_R, WEB_T, s1):
    _tool = scad.make_cylinder_rsolid(radius=MOUNT_D / 2, height=WEB_T + 4.0, bottom_face_center=(MOUNT_R, 0.0, -2.0), axis=(0.0, 0.0, 1.0))
    _tools = scad.radial_pattern_rsolidlist(shape=_tool, center=(0.0, 0.0, 0.0), axis=(0.0, 0.0, 1.0), count=8, total_rotation_angle=315.0)
    s2 = scad.cut_rsolid(s1, _tools)
    return (s2,)

def step_3(VANE_T, s2):
    _s = scad.make_sketch_rsketch(name='vane_section', plane={'origin': (-VANE_T / 2, 0.0, 0.0), 'x_axis': (0.0, -1.0, 0.0), 'y_axis': (0.0, 0.0, 1.0)})
    _points = (('p0', -44.35, 35.35), ('p1', -93.8571, 24.4013), ('c1', -91.6978, 14.6372), ('p2', -101.55, 16.3), ('p3', -44.3246, 16.3), ('c2', -44.3225, 22.7026), ('p4', -37.9704, 22.7), ('p5', -37.9704, 29.0), ('c3', -31.6182, 28.997), ('p6', -31.65, 35.3499), ('p7', -31.65, 35.35))
    for _pid, _u, _v in _points:
        _s = scad.add_point_rsketch(sketch=_s, point_id=_pid, x=_u, y=_v)
    _s = scad.add_line_rsketch(sketch=_s, entity_id='e0', start='p0', end='p1')
    _s = scad.add_arc_rsketch(sketch=_s, entity_id='e1', start='p1', end='p2', center='c1')
    _s = scad.add_line_rsketch(sketch=_s, entity_id='e2', start='p2', end='p3')
    _s = scad.add_arc_rsketch(sketch=_s, entity_id='e3', start='p3', end='p4', center='c2')
    _s = scad.add_line_rsketch(sketch=_s, entity_id='e4', start='p4', end='p5')
    _s = scad.add_arc_rsketch(sketch=_s, entity_id='e5', start='p6', end='p5', center='c3')
    _s = scad.add_line_rsketch(sketch=_s, entity_id='e6', start='p6', end='p7')
    _s = scad.add_line_rsketch(sketch=_s, entity_id='e7', start='p7', end='p0')
    _s = scad.constrain_fix_rsketch(sketch=_s, target='p0')
    _face = scad.make_face_from_sketch_rface(sketch=_s, profile='e0')
    _vane = scad.extrude_rsolid(profile=_face, direction=(1.0, 0.0, 0.0), distance=VANE_T)
    _vanes = scad.radial_pattern_rsolidlist(shape=_vane, center=(0.0, 0.0, 0.0), axis=(0.0, 0.0, 1.0), count=24, total_rotation_angle=345.0)
    _body = s2
    for _vane in _vanes:
        _body = scad.union_rsolid(_body, _vane)
    after = _body
    return (after,)
```

Image 1 shows `before`. Image 2 shows four candidate results A-D. Each image shows the part in panels: two opposite isometric views (camera at +X,-Y,+Z, then at -X,+Y,-Z; Z up), an X-ray wireframe from the first view's direction (visible edges solid, hidden edges dashed) and, when the change is small, a DETAIL panel that zooms on the orange box drawn in one of the views. All images in this question share the same scale, framing and zoom box.
Which candidate is `after`, the result of applying all 3 operations to `before`?

## Files

- Image 1: `/workspace/inputs/image1.png`
- Image 2: `/workspace/inputs/image2.png`

## Answer

Write a single letter (A, B, C or D) to `/workspace/answer.txt`.
