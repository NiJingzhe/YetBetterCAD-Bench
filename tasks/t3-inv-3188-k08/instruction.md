# Identify a CAD operation

The code uses the SimpleCADAPI Python SDK (`scad`); `before` is the solid before this operation and the function returns the new solid `after`.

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

Image 1 shows `before`, image 2 shows `after`. Each image shows the part in four panels: two opposite isometric views (camera at +X,-Y,+Z, then at -X,+Y,-Z; Z up), an X-ray wireframe from the first view's direction (visible edges solid, hidden edges dashed), and a DETAIL panel that zooms on the orange box drawn in one of the views. All images in this question share the same scale, framing and zoom box.

Which operation turns `before` into `after`?

Option A:
```python
def step(BAND_W, COLLAR_H, FLANGE_T, HUB_H, before):
    _tool = scad.make_cylinder_rsolid(radius=HUB_H, height=2 * FLANGE_T + BAND_W + 2 * COLLAR_H + HUB_H + 4.0, bottom_face_center=(0.0, 0.0, -COLLAR_H - 2.0), axis=(0.0, 0.0, 1.0))
    after = scad.cut_rsolid(before, _tool)
    return (after,)
```

Option B:
```python
def step(BAND_W, BORE_R, COLLAR_H, FLANGE_T, HUB_H, before):
    _tool = scad.make_cylinder_rsolid(radius=BORE_R, height=2 * FLANGE_T + BAND_W + 2 * COLLAR_H + HUB_H + 4.0, bottom_face_center=(0.0, 0.0, -COLLAR_H - 2.0), axis=(0.0, 0.0, 1.0))
    after = scad.cut_rsolid(before, _tool)
    return (after,)
```

Option C:
```python
def step(BAND_W, BORE_R, COLLAR_H, FLANGE_T, HUB_H, before):
    _tool = scad.make_cylinder_rsolid(radius=BORE_R, height=2 * FLANGE_T + BAND_W + 2 * COLLAR_H + HUB_H + 4.0, bottom_face_center=(0.0, 0.0, -COLLAR_H - 2.0), axis=(0.0, 0.0, -1.0))
    after = scad.cut_rsolid(before, _tool)
    return (after,)
```

Option D:
```python
def step(BAND_W, BORE_R, COLLAR_H, FLANGE_T, HUB_H, before):
    _tool = scad.make_cylinder_rsolid(radius=BORE_R, height=2 * FLANGE_T + BAND_W + 2 * COLLAR_H + HUB_H + 4.0, bottom_face_center=(0.0, 0.0, -COLLAR_H - 2.0), axis=(0.0, 0.0, 1.0))
    after = scad.union_rsolid(before, _tool)
    return (after,)
```

## Files

- Image 1: `/workspace/inputs/image1.png`
- Image 2: `/workspace/inputs/image2.png`

## Answer

Write a single letter (A, B, C or D) to `/workspace/answer.txt`.
