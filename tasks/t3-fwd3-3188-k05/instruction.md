# Predict the result of 3 CAD operations

The code uses the SimpleCADAPI Python SDK (`scad`); `before` is the solid before the operation(s) and `after` is the resulting solid.

Parameters:
```python
def _():
    # ---- params ----
    TOOTH_COUNT = scad.var(name="tooth_count", default=25, comment="equally spaced timing teeth")
    ROOT_R = scad.var(name="root_r", default=19.5, unit="mm", comment="tooth root circle radius")
    TIP_R = scad.var(name="tip_r", default=20.0, unit="mm", comment="tooth crest circle radius")
    TOOTH_ROUND_R = scad.var(name="tooth_round_r", default=0.16, unit="mm", comment="tangent root and crest transition radius")
    ROOT_HALF_CHORD = scad.var(name="root_half_chord", default=1.9171, unit="mm", comment="half chord to the root transition of one tooth")
    TIP_HALF_CHORD = scad.var(name="tip_half_chord", default=1.5396, unit="mm", comment="half chord of the circular tooth crest")
    BAND_W = scad.var(name="band_w", default=10.8, unit="mm", comment="axial width between flanges")
    FLANGE_R = scad.var(name="flange_r", default=22.0, unit="mm", comment="common flange radius")
    FLANGE_T = scad.var(name="flange_t", default=1.1, unit="mm", comment="equal flange thickness")
    COLLAR_R = scad.var(name="collar_r", default=16.5, unit="mm", comment="common upper and lower collar radius")
    COLLAR_H = scad.var(name="collar_h", default=1.3, unit="mm", comment="equal collar projection beyond each flange")
    HUB_R = scad.var(name="hub_r", default=14.9, unit="mm", comment="upper shaft hub radius")
    HUB_H = scad.var(name="hub_h", default=7.5, unit="mm", comment="hub height above the upper collar")
    BORE_R = scad.var(name="bore_r", default=4.0, unit="mm", comment="concentric through bore radius")
    return BAND_W, BORE_R, COLLAR_H, COLLAR_R, FLANGE_R, FLANGE_T, HUB_H, HUB_R, ROOT_HALF_CHORD, ROOT_R, TIP_HALF_CHORD, TIP_R, TOOTH_COUNT, TOOTH_ROUND_R

def _(shaft_bore):
    model = scad.Part(part_id="model", body=shaft_bore)
    return (model,)
```

Operations, applied in order: `step_1` takes `before`, each step takes the previous step's result, and `step_3` returns `after`.
```python
def step_1(COLLAR_H, COLLAR_R, before):
    _collar = scad.make_cylinder_rsolid(radius=COLLAR_R, height=COLLAR_H, bottom_face_center=(0.0, 0.0, -COLLAR_H), axis=(0.0, 0.0, 1.0))
    s1 = scad.union_rsolid(before, _collar)
    return (s1,)

def step_2(BAND_W, COLLAR_H, COLLAR_R, FLANGE_T, s1):
    _collar = scad.make_cylinder_rsolid(radius=COLLAR_R, height=COLLAR_H, bottom_face_center=(0.0, 0.0, 2 * FLANGE_T + BAND_W), axis=(0.0, 0.0, 1.0))
    s2 = scad.union_rsolid(s1, _collar)
    return (s2,)

def step_3(BAND_W, COLLAR_H, FLANGE_T, HUB_H, HUB_R, s2):
    _hub = scad.make_cylinder_rsolid(radius=HUB_R, height=HUB_H, bottom_face_center=(0.0, 0.0, 2 * FLANGE_T + BAND_W + COLLAR_H), axis=(0.0, 0.0, 1.0))
    after = scad.union_rsolid(s2, _hub)
    return (after,)
```

Image 1 shows `before`. Image 2 shows four candidate results A-D. Each image shows the part in panels: two opposite isometric views (camera at +X,-Y,+Z, then at -X,+Y,-Z; Z up), an X-ray wireframe from the first view's direction (visible edges solid, hidden edges dashed) and, when the change is small, a DETAIL panel that zooms on the orange box drawn in one of the views. All images in this question share the same scale, framing and zoom box.
Which candidate is `after`, the result of applying all 3 operations to `before`?

## Files

- Image 1: `/workspace/inputs/image1.png`
- Image 2: `/workspace/inputs/image2.png`

## Answer

Write a single letter (A, B, C or D) to `/workspace/answer.txt`.
