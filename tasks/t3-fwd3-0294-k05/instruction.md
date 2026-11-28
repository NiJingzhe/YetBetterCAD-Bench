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
def step_1(HUB_CLEAR_R, before):
    _tool = scad.make_cylinder_rsolid(radius=HUB_CLEAR_R, height=7.35, bottom_face_center=(0.0, 0.0, -1.0), axis=(0.0, 0.0, 1.0))
    s1 = scad.cut_rsolid(before, _tool)
    return (s1,)

def step_2(HUB_H, HUB_R, SHAFT_R, WEB_T, s1):
    _s = scad.make_sketch_rsketch(name='hub_skirt', plane={'origin': (0.0, 0.0, WEB_T - 0.05), 'x_axis': (1.0, 0.0, 0.0), 'y_axis': (0.0, 1.0, 0.0)})
    _s = scad.add_point_rsketch(sketch=_s, point_id='center', x=0.0, y=0.0)
    _s = scad.add_circle_rsketch(sketch=_s, entity_id='outer', center='center', radius=HUB_R)
    _s = scad.add_circle_rsketch(sketch=_s, entity_id='bore', center='center', radius=SHAFT_R)
    _s = scad.constrain_fix_rsketch(sketch=_s, target='center')
    _s = scad.constrain_radius_rsketch(sketch=_s, circle='outer', value=HUB_R)
    _s = scad.constrain_radius_rsketch(sketch=_s, circle='bore', value=SHAFT_R)
    _face = scad.make_face_from_sketch_rface(sketch=_s, profile='outer', inner_profiles=['bore'], require_fully_constrained=True)
    s2 = scad.extrude_rsolid(profile=_face, direction=(0.0, 0.0, 1.0), distance=HUB_H + 0.05)
    s2 = scad.union_rsolid(s1, s2)
    return (s2,)

def step_3(HUB_H, SHAFT_H, SHAFT_R, WEB_T, s2):
    _s = scad.make_sketch_rsketch(name='center_shaft', plane={'origin': (0.0, 0.0, WEB_T + HUB_H - 0.1), 'x_axis': (1.0, 0.0, 0.0), 'y_axis': (0.0, 1.0, 0.0)})
    _s = scad.add_point_rsketch(sketch=_s, point_id='center', x=0.0, y=0.0)
    _s = scad.add_circle_rsketch(sketch=_s, entity_id='shaft', center='center', radius=SHAFT_R)
    _s = scad.constrain_fix_rsketch(sketch=_s, target='center')
    _s = scad.constrain_radius_rsketch(sketch=_s, circle='shaft', value=SHAFT_R)
    _face = scad.make_face_from_sketch_rface(sketch=_s, profile='shaft', require_fully_constrained=True)
    after = scad.extrude_rsolid(profile=_face, direction=(0.0, 0.0, 1.0), distance=SHAFT_H + 0.1)
    after = scad.union_rsolid(s2, after)
    return (after,)
```

Image 1 shows `before`. Image 2 shows four candidate results A-D. Each image shows the part in panels: two opposite isometric views (camera at +X,-Y,+Z, then at -X,+Y,-Z; Z up), an X-ray wireframe from the first view's direction (visible edges solid, hidden edges dashed) and, when the change is small, a DETAIL panel that zooms on the orange box drawn in one of the views. All images in this question share the same scale, framing and zoom box.
Which candidate is `after`, the result of applying all 3 operations to `before`?

## Files

- Image 1: `/workspace/inputs/image1.png`
- Image 2: `/workspace/inputs/image2.png`

## Answer

Write a single letter (A, B, C or D) to `/workspace/answer.txt`.
