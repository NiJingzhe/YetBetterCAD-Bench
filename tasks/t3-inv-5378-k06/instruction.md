# Identify a CAD operation

The code uses the SimpleCADAPI Python SDK (`scad`); `before` is the solid before this operation and the function returns the new solid `after`.

Parameters:
```python
def _():
    # ---- params ----
    ROOT_R = scad.var("root_radius", 57.65, unit="mm", comment="Common tooth-root circle")
    TIP_R = scad.var("tip_radius", 62.0, unit="mm", comment="Common tooth-tip circle")
    FLANK_R = scad.var("flank_radius", 11.48, unit="mm", comment="Circular tooth-flank radius")
    FLANK_CENTER_R = scad.var("flank_center_radius", 56.4, unit="mm", comment="Pitch circle of the flank centers")
    FLANK_PHASE = scad.var("flank_phase", 12.3452, unit="deg", comment="Flank-center phase relative to a root valley")
    PILOT_LAND = scad.var("pilot_land", 3.0, unit="mm", comment="Mounting-hole pilot length, centered on the Y datum")
    COUNTERBORE_DEPTH = scad.var("counterbore_depth", 2.0, unit="mm", comment="Counterbore depth above the pilot land")
    BORE_R = scad.var("bore_radius", 11.0, unit="mm", comment="Central through-bore radius")
    PITCH_R = scad.var("mounting_pitch_radius", 36.57, unit="mm", comment="Ten mounting holes concentric with the window notches")
    PILOT_R = scad.var("pilot_radius", 1.25, unit="mm", comment="Mounting-hole pilot radius")
    COUNTERBORE_R = scad.var("counterbore_radius", 3.15, unit="mm", comment="Mounting-hole counterbore radius")
    HUB_R = scad.var("window_inner_radius", 14.0, unit="mm", comment="Concentric inner boundary of the spoke windows")
    HUB_HALF_ANGLE = scad.var("window_inner_half_angle", 10.0, unit="deg", comment="Half the window arc at the hub")
    HUB_CORNER_R = scad.var("window_inner_corner", 0.09, unit="mm", comment="Tangent transition from the hub arc to each window side")
    WINDOW_SIDE_ANGLE = scad.var("window_side_angle", 14.7100, unit="deg", comment="Window-side inclination from the radial centerline")
    NOTCH_SIDE_ANGLE = scad.var("notch_side_angle", 56.2467, unit="deg", comment="Notch-side inclination from the tangential direction")
    WINDOW_CORNER_R = scad.var("window_outer_corner", 0.4, unit="mm", comment="Outer window corner fillets")
    NOTCH_R = scad.var("window_notch_radius", 5.0, unit="mm", comment="Notch fillets concentric with the mounting holes")
    SLOT_R = scad.var("slot_arc_radius", 40.0, unit="mm", comment="Equal radii of both curved-slot boundaries")
    SLOT_CENTER = scad.var("slot_center_offset", 7.65, unit="mm", comment="Radial position of the inner slot-arc center")
    SLOT_CHORD = scad.var("slot_inner_chord", 45.75, unit="mm", comment="Radial position of the inner slot chord")
    SLOT_WIDTH = scad.var("slot_radial_width", 5.0, unit="mm", comment="Translation between the equal slot arcs")
    TOOTH_COUNT = 60
    SPOKE_COUNT = 10
    return (BORE_R, COUNTERBORE_DEPTH, COUNTERBORE_R, FLANK_CENTER_R, FLANK_PHASE, FLANK_R, HUB_CORNER_R, HUB_HALF_ANGLE, HUB_R, NOTCH_R, NOTCH_SIDE_ANGLE, PILOT_LAND, PILOT_R, PITCH_R, ROOT_R, SLOT_CENTER, SLOT_CHORD, SLOT_R, SLOT_WIDTH, SPOKE_COUNT, TIP_R, TOOTH_COUNT, WINDOW_CORNER_R, WINDOW_SIDE_ANGLE)

def _(window_notch_rounds):
    model = scad.Part(part_id="model", body=window_notch_rounds)
    return (model,)
```

Image 1 shows `before`, image 2 shows `after`. Each image shows the part in three panels: two opposite isometric views (left: camera at +X,-Y,+Z; middle: camera at -X,+Y,-Z; Z up) and an X-ray wireframe from the left view's direction (visible edges solid, hidden edges dashed). All images in this question share the same scale and framing.

Which operation turns `before` into `after`?

Option A:
```python
def step(COUNTERBORE_DEPTH, PILOT_LAND, PILOT_R, PITCH_R, SPOKE_COUNT, before):
    _tool = scad.make_cylinder_rsolid(radius=PILOT_R, height=PILOT_LAND + COUNTERBORE_DEPTH + 4.0, bottom_face_center=(0.0, -PILOT_LAND / 2 - 2.0, PITCH_R), axis=(0.0, 1.0, 0.0))
    _tools = scad.radial_pattern_rsolidlist(shape=_tool, center=(0.0, 0.0, 0.0), axis=(0.0, 1.0, 0.0), count=SPOKE_COUNT, total_rotation_angle=360.0)
    after = scad.union_rsolid(before, _tools)
    return (after,)
```

Option B:
```python
def step(COUNTERBORE_DEPTH, PILOT_LAND, PILOT_R, SLOT_CHORD, SPOKE_COUNT, before):
    _tool = scad.make_cylinder_rsolid(radius=PILOT_R, height=PILOT_LAND + COUNTERBORE_DEPTH + 4.0, bottom_face_center=(0.0, -PILOT_LAND / 2 - 2.0, SLOT_CHORD), axis=(0.0, 1.0, 0.0))
    _tools = scad.radial_pattern_rsolidlist(shape=_tool, center=(0.0, 0.0, 0.0), axis=(0.0, 1.0, 0.0), count=SPOKE_COUNT, total_rotation_angle=360.0)
    after = scad.cut_rsolid(before, _tools)
    return (after,)
```

Option C:
```python
def step(COUNTERBORE_DEPTH, PILOT_LAND, PILOT_R, PITCH_R, SPOKE_COUNT, before):
    _tool = scad.make_cylinder_rsolid(radius=PILOT_R, height=PILOT_LAND + COUNTERBORE_DEPTH + 4.0, bottom_face_center=(0.0, -PILOT_LAND / 2 - 2.0, PITCH_R), axis=(0.0, 1.0, 0.0))
    _tools = scad.radial_pattern_rsolidlist(shape=_tool, center=(0.0, 0.0, 0.0), axis=(0.0, 1.0, 0.0), count=SPOKE_COUNT, total_rotation_angle=612.0)
    after = scad.cut_rsolid(before, _tools)
    return (after,)
```

Option D:
```python
def step(COUNTERBORE_DEPTH, PILOT_LAND, PILOT_R, PITCH_R, SPOKE_COUNT, before):
    _tool = scad.make_cylinder_rsolid(radius=PILOT_R, height=PILOT_LAND + COUNTERBORE_DEPTH + 4.0, bottom_face_center=(0.0, -PILOT_LAND / 2 - 2.0, PITCH_R), axis=(0.0, 1.0, 0.0))
    _tools = scad.radial_pattern_rsolidlist(shape=_tool, center=(0.0, 0.0, 0.0), axis=(0.0, 1.0, 0.0), count=SPOKE_COUNT, total_rotation_angle=360.0)
    after = scad.cut_rsolid(before, _tools)
    return (after,)
```

## Files

- Image 1: `/workspace/inputs/image1.png`
- Image 2: `/workspace/inputs/image2.png`

## Answer

Write a single letter (A, B, C or D) to `/workspace/answer.txt`.
