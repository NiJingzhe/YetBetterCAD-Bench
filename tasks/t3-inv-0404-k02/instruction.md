# Identify a CAD operation

The code uses the SimpleCADAPI Python SDK (`scad`); `before` is the solid before this operation and the function returns the new solid `after`.

Parameters:
```python
def _():
    # ---- params ----
    CX = scad.var("body_center_x", -11.7632, unit="mm", comment="Skirt symmetry datum")
    CY = scad.var("body_center_y", 0.8708, unit="mm", comment="Skirt symmetry datum")
    BOTTOM = scad.var("bottom_z", -8.3492, unit="mm", comment="Underside datum")
    SHOULDER = scad.var("shoulder_z", -3.8612, unit="mm", comment="Scalloped skirt shoulder")
    FLOOR = scad.var("floor_z", -6.2, unit="mm", comment="Nominal cavity floor; target is slightly warped")
    PAD_TOP = scad.var("pad_top_z", -1.3, unit="mm", comment="Mounting pad and wall ledge datum")
    RIM = scad.var("rim_z", 6.91, unit="mm", comment="Upper shell edge")
    DRAFT = scad.var("skirt_draft", 8.0, unit="deg", comment="Common scallop cone angle")
    SIDE_PITCH = scad.var("side_pitch", 4.1469, unit="mm", comment="Twenty-three long-side scallops")
    END_PITCH = scad.var("end_pitch", 8.0784, unit="mm", comment="Nine short-side scallops")
    SIDE_X = scad.var("side_center_half_span", 40.8732, unit="mm", comment="Long-side scallop axis offset")
    END_Y = scad.var("end_center_half_span", 48.6992, unit="mm", comment="Short-side scallop axis offset")
    SIDE_R = scad.var("side_lobe_radius", 1.7629, unit="mm", comment="Convex radius at shoulder")
    SIDE_GAP_R = scad.var("side_valley_radius", 1.506, unit="mm", comment="Concave radius at shoulder")
    END_R = scad.var("end_lobe_radius", 2.2396, unit="mm", comment="Short-side convex radius")
    END_GAP_R = scad.var("end_valley_radius", 3.1187, unit="mm", comment="Short-side valley radius")
    CORNER_R = scad.var("corner_lobe_radius", 1.8558, unit="mm", comment="Corner lobe radius")
    OUTER_HALF_W = scad.var("outer_rim_half_width", 46.002, unit="mm", comment="Shell outside half width")
    OUTER_HALF_L = scad.var("outer_rim_half_length", 54.5292, unit="mm", comment="Shell outside half length")
    SIDE_SLOPE = scad.var("side_wall_draft", 6.2060, unit="deg", comment="Side wall draft angle")
    END_SLOPE = scad.var("end_wall_draft", 7.4292, unit="deg", comment="End wall draft angle")
    LIP_T = scad.var("lip_height", 0.4488, unit="mm", comment="Upper locating lip height")
    LIP_W = scad.var("lip_inset", 0.8976, unit="mm", comment="Lip inset and outside edge radius")
    LEDGE = scad.var("wall_ledge", 2.1244, unit="mm", comment="Inner shoulder step in X")
    PAD_R = scad.var("pad_radius", 3.9965, unit="mm", comment="Capsule mounting pad radius")
    LEFT_X = scad.var("left_mount_x", -31.15, unit="mm", comment="Left mounting row center")
    RIGHT_X = scad.var("right_mount_x", 26.85, unit="mm", comment="Right rear mounting axis")
    MOUNT_Y = scad.var("mount_y", -1.63, unit="mm", comment="First mounting row")
    ROW_PITCH = scad.var("mount_row_pitch", 23.0, unit="mm", comment="Capsule pad row pitch")
    BACK_ROW = scad.var("rear_mount_offset", 49.0, unit="mm", comment="Rear screw row offset")
    LEFT_SPAN = scad.var("left_slot_axis_span", 8.0, unit="mm", comment="Left pad center spacing")
    RIGHT_INNER_X = scad.var("right_pad_inner_x", 22.5311, unit="mm", comment="Right capsule inner axis")
    RIGHT_SPAN = scad.var("right_pad_axis_span", 4.2716, unit="mm", comment="Right capsule center spacing")
    SLOT_R = scad.var("slot_radius", 1.1508, unit="mm", comment="Standard slot end radius")
    SCREW_R = scad.var("screw_radius", 1.1, unit="mm", comment="Blind screw hole radius")
    LATCH_W = scad.var("latch_width", 22.44, unit="mm", comment="Common latch extrusion width")
    LATCH_PITCH = scad.var("latch_pitch", 37.902, unit="mm", comment="Latch start spacing")
    LATCH_X = scad.var("first_latch_x", -41.9342, unit="mm", comment="First latch start")
    LATCH_R = scad.var("latch_curve_radius", 31.416, unit="mm", comment="Curved latch envelope")
    BACK_Y = scad.var("back_inner_y", 50.87, unit="mm", comment="Back wall inner face")
    BACK_T = scad.var("back_wall_thickness", 1.6223, unit="mm", comment="Back wall thickness")
    BACK_H = scad.var("back_wall_height_above_rim", 3.0, unit="mm", comment="Back lip extension")
    BOTTOM_R = scad.var("bottom_round", 1.0, unit="mm", comment="Scallop underside rounding")
    PORT_R = scad.var("port_round", 1.8, unit="mm", comment="Back port edge radius")
    CORNER_BLEND = scad.var("corner_transition_round", 1.0008, unit="mm", comment="Corner transition radius")
    BACK_CHAMFER = scad.var("back_lip_chamfer", 0.43, unit="mm", comment="Back lip outer top bevel")
    return BACK_CHAMFER, BACK_H, BACK_ROW, BACK_T, BACK_Y, BOTTOM, BOTTOM_R, CORNER_BLEND, CORNER_R, CX, CY, DRAFT, END_GAP_R, END_PITCH, END_R, END_SLOPE, END_Y, FLOOR, LATCH_PITCH, LATCH_R, LATCH_W, LATCH_X, LEDGE, LEFT_SPAN, LEFT_X, LIP_T, LIP_W, MOUNT_Y, OUTER_HALF_L, OUTER_HALF_W, PAD_R, PAD_TOP, PORT_R, RIGHT_INNER_X, RIGHT_SPAN, RIGHT_X, RIM, ROW_PITCH, SCREW_R, SHOULDER, SIDE_GAP_R, SIDE_PITCH, SIDE_R, SIDE_SLOPE, SIDE_X, SLOT_R

def _(rear_lip_bevel):
    model = scad.Part(part_id="model", body=rear_lip_bevel)
    return (model,)

# helper functions
def rectangle_face(name, x0, x1, y0, y1, z):
    _s = scad.make_sketch_rsketch(name=f"{name}_{float(z):.4f}", plane={"origin": (float(x0), float(y0), float(z)), "x_axis": (1, 0, 0), "y_axis": (0, 1, 0)})
    for _i, (_x, _y) in enumerate(((0, 0), (x1-x0, 0), (x1-x0, y1-y0), (0, y1-y0))):
        _s = scad.add_point_rsketch(sketch=_s, point_id=f"p{_i}", x=_x, y=_y)
    for _i in range(4):
        _s = scad.add_line_rsketch(sketch=_s, entity_id=f"e{_i}", start=f"p{_i}", end=f"p{(_i+1)%4}")
    _s = scad.constrain_fix_rsketch(sketch=_s, target="p0")
    for _i in (0, 2):
        _s = scad.constrain_horizontal_rsketch(sketch=_s, line=f"e{_i}")
    for _i in (1, 3):
        _s = scad.constrain_vertical_rsketch(sketch=_s, line=f"e{_i}")
    _s = scad.constrain_distance_x_rsketch(sketch=_s, a="p0", b="p1", value=float(x1-x0))
    _s = scad.constrain_distance_y_rsketch(sketch=_s, a="p1", b="p2", value=float(y1-y0))
    return scad.make_face_from_sketch_rface(sketch=_s, profile="e0")
```

Image 1 shows `before`, image 2 shows `after`. Each image shows the part in four panels: two opposite isometric views (camera at +X,-Y,+Z, then at -X,+Y,-Z; Z up), an X-ray wireframe from the first view's direction (visible edges solid, hidden edges dashed), and a DETAIL panel that zooms on the orange box drawn in one of the views. All images in this question share the same scale, framing and zoom box.

Which operation turns `before` into `after`?

Option A:
```python
def step(CX, CY, END_SLOPE, LIP_T, OUTER_HALF_L, OUTER_HALF_W, RIM, SHOULDER, SIDE_SLOPE, before):
    _top = RIM - LIP_T
    _h = _top - SHOULDER
    _profiles = [rectangle_face(name='outer_shell', x0=CX - OUTER_HALF_W + _d * math.tan(math.radians(SIDE_SLOPE)), x1=CX + OUTER_HALF_W - _d * math.tan(math.radians(SIDE_SLOPE)), y0=CY - OUTER_HALF_L + _d * math.tan(math.radians(END_SLOPE)), y1=CY + OUTER_HALF_L - _d * math.tan(math.radians(END_SLOPE)), z=_z) for _z, _d in ((SHOULDER, _h), (_top, 0))]
    _shell = scad.loft_rsolid(profiles=[ql.wires().exactly(1).resolve(_f)[0] for _f in _profiles], ruled=True)
    after = scad.union_rsolid(before, _shell)
    return (after,)
```

Option B:
```python
def step(CX, CY, END_SLOPE, LATCH_X, LIP_T, OUTER_HALF_L, OUTER_HALF_W, RIM, SHOULDER, SIDE_SLOPE, before):
    _top = RIM - LIP_T
    _h = _top - SHOULDER
    _profiles = [rectangle_face(name='outer_shell', x0=CX - OUTER_HALF_W + _d * math.tan(math.radians(SIDE_SLOPE)), x1=CX + OUTER_HALF_W - _d * math.tan(math.radians(SIDE_SLOPE)), y0=CY - OUTER_HALF_L + _d * math.tan(math.radians(END_SLOPE)), y1=CY + LATCH_X - _d * math.tan(math.radians(END_SLOPE)), z=_z) for _z, _d in ((SHOULDER, _h), (_top, 0))]
    _shell = scad.loft_rsolid(profiles=[ql.wires().exactly(1).resolve(_f)[0] for _f in _profiles], ruled=True)
    after = scad.union_rsolid(before, _shell)
    return (after,)
```

Option C:
```python
def step(CX, CY, END_SLOPE, LATCH_R, LIP_T, OUTER_HALF_L, OUTER_HALF_W, RIM, SHOULDER, SIDE_SLOPE, before):
    _top = RIM - LIP_T
    _h = _top - SHOULDER
    _profiles = [rectangle_face(name='outer_shell', x0=CX - OUTER_HALF_W + _d * math.tan(math.radians(SIDE_SLOPE)), x1=CX + LATCH_R - _d * math.tan(math.radians(SIDE_SLOPE)), y0=CY - OUTER_HALF_L + _d * math.tan(math.radians(END_SLOPE)), y1=CY + OUTER_HALF_L - _d * math.tan(math.radians(END_SLOPE)), z=_z) for _z, _d in ((SHOULDER, _h), (_top, 0))]
    _shell = scad.loft_rsolid(profiles=[ql.wires().exactly(1).resolve(_f)[0] for _f in _profiles], ruled=True)
    after = scad.union_rsolid(before, _shell)
    return (after,)
```

Option D:
```python
def step(CX, CY, END_SLOPE, LIP_T, OUTER_HALF_L, OUTER_HALF_W, RIM, SHOULDER, SIDE_SLOPE, before):
    _top = RIM - LIP_T
    _h = _top - SHOULDER
    _profiles = [rectangle_face(name='outer_shell', x0=CX - OUTER_HALF_W + _d * math.tan(math.radians(SIDE_SLOPE)), x1=CX + OUTER_HALF_W - _d * math.tan(math.radians(SIDE_SLOPE)), y0=CY - OUTER_HALF_L + _d * math.tan(math.radians(END_SLOPE)), y1=CY + OUTER_HALF_L - _d * math.tan(math.radians(END_SLOPE)), z=_z) for _z, _d in ((SHOULDER, _h), (_top, 0))]
    _shell = scad.loft_rsolid(profiles=[ql.wires().exactly(1).resolve(_f)[0] for _f in _profiles], ruled=True)
    after = scad.cut_rsolid(before, _shell)
    return (after,)
```

## Files

- Image 1: `/workspace/inputs/image1.png`
- Image 2: `/workspace/inputs/image2.png`

## Answer

Write a single letter (A, B, C or D) to `/workspace/answer.txt`.
