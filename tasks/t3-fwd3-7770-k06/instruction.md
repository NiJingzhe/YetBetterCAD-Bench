# Predict the result of 3 CAD operations

The code uses the SimpleCADAPI Python SDK (`scad`); `before` is the solid before the operation(s) and `after` is the resulting solid.

Parameters:
```python
def _():
    # ---- params ----
    BASE_R = scad.var("base_radius", 28.75, unit="mm", comment="outside radius at the bottom of the skirt")
    NECK_R = scad.var("neck_radius", 36.5, unit="mm", comment="outside radius below the mounting flange")
    BODY_H = scad.var("body_height", 64.0, unit="mm", comment="height to the underside of the flange")
    WALL_T = scad.var("wall_thickness", 1.0, unit="mm", comment="normal wall thickness and bottom plate thickness")
    FLOOR_Y = scad.var("floor_height", 1.0, unit="mm", comment="bottom plate underside above the skirt datum")
    FLANGE_R = scad.var("flange_radius", 40.75, unit="mm", comment="mounting rim outside radius")
    SLOT_W = scad.var("slot_width", 3.8, unit="mm", comment="side window width; end radius is half the width")
    SLOT_TOP_Y = scad.var("slot_end_center_height", 53.9, unit="mm", comment="height of semicircular slot end centers")
    SLOT_PHASE = scad.var("slot_phase", 7.5, unit="deg", comment="slot array phase relative to the radial bottom ribs")
    SLOT_SKEW = scad.var("slot_tangential_offset", 0.4136, unit="mm", comment="common tangential offset of the side window datums")
    SLOT_STEP_Y = scad.var("slot_backing_start", 50.4066, unit="mm", comment="start of the closed backing below the rounded slot ends")
    SLOT_BACK_T = scad.var("slot_backing_thickness", 0.7, unit="mm", comment="normal thickness retained behind upper window ends")
    SLOT_BACK_L = scad.var("slot_backing_length", 5.5, unit="mm", comment="backed slot length along the tapered wall")
    RING_Y = scad.var("reinforcing_ring_height", 19.0358, unit="mm", comment="lower ring root height")
    RING_PITCH = scad.var("reinforcing_ring_pitch", 14.9905, unit="mm", comment="axial spacing of the two internal rings")
    RING_W = scad.var("reinforcing_ring_width", 2.5, unit="mm", comment="ring width along the wall")
    RING_T = scad.var("reinforcing_ring_depth", 0.5, unit="mm", comment="ring projection normal to the wall")
    INNER_R0 = scad.var("inner_opening_inner_radius", 3.0, unit="mm", comment="central solid pad radius")
    INNER_R1 = scad.var("inner_opening_outer_radius", 5.75, unit="mm", comment="outside radius of the six central openings")

    MID_R1 = scad.var("middle_opening_outer_radius", 13.5, unit="mm", comment="outside radius of the twelve middle openings")

    OUTER_R1 = scad.var("outer_opening_outer_radius", 25.0, unit="mm", comment="outer opening radius at the bottom plate underside")
    SPOKE_W = scad.var("radial_rib_width", 1.5, unit="mm", comment="shared width of the bottom radial ribs")
    MID_R0 = INNER_R1 + SPOKE_W
    OUTER_R0 = MID_R1 + SPOKE_W
    WIDE_W = scad.var("reinforced_rib_width", 2.6, unit="mm", comment="width of the six reinforced ribs at 30 degrees plus 60 degree steps")
    SPOKE_SKEW = scad.var("secondary_rib_offset", 0.275, unit="mm", comment="tangential offset of alternating outer radial ribs")
    TAB_R = scad.var("tab_end_radius", 0.7851, unit="mm", comment="rounded nose radius of the three interior tabs")
    TAB_RADIAL = scad.var("tab_radial_position", 25.7818, unit="mm", comment="radial location of the tab end centers")
    TAB_H = scad.var("tab_height", 5.0, unit="mm", comment="tab height above the inside floor")
    TAB_SPLAY = scad.var("tab_side_splay", 1.835, unit="deg", comment="small splay of one tab side relative to the radial datum")
    return BASE_R, BODY_H, FLANGE_R, FLOOR_Y, INNER_R0, INNER_R1, MID_R0, MID_R1, NECK_R, OUTER_R0, OUTER_R1, RING_PITCH, RING_T, RING_W, RING_Y, SLOT_BACK_L, SLOT_BACK_T, SLOT_PHASE, SLOT_SKEW, SLOT_STEP_Y, SLOT_TOP_Y, SLOT_W, SPOKE_SKEW, SPOKE_W, TAB_H, TAB_R, TAB_RADIAL, TAB_SPLAY, WALL_T, WIDE_W

def _(side_windows):
    model = scad.Part(part_id="model", body=side_windows)
    return (model,)

# helper functions
def perforation_tools(name, inner_radius, outer_radius, taper, floor_y, plate_t, count, spoke_half, wide_half=None, skew=0.0):
    """Annular openings bounded by a common set of radial rib datums."""
    _low = floor_y - 2 * plate_t
    _high = floor_y + plate_t
    _ring = turned_profile(name=name + "_annulus", points=[(inner_radius, _low), (outer_radius + taper * (_low - floor_y), _low), (outer_radius + taper * (_high - floor_y), _high), (inner_radius, _high)])
    _tools = []
    _step = 2 * math.pi / count
    _reach = outer_radius + 3 * plate_t
    for _i in range(count):
        _a = _i * _step
        _wa = wide_half if wide_half is not None and _i % (count // 6) == count // 12 else spoke_half
        _wb = wide_half if wide_half is not None and (_i + 1) % (count // 6) == count // 12 else spoke_half
        _ca = -skew if _i % 2 else 0.0
        _cb = -skew if (_i + 1) % 2 else 0.0
        _oa = _wa + _ca
        _ob = -_wb + _cb
        _apex_x = (_oa * math.cos(_step) - _ob) / math.sin(_step)
        _points = [(_apex_x, _oa), (_reach, _oa), (_reach * math.cos(_step) - _ob * math.sin(_step), _reach * math.sin(_step) + _ob * math.cos(_step))]
        _plane = {"origin": (0.0, _low, 0.0), "x_axis": (math.cos(_a), 0.0, math.sin(_a)), "y_axis": (-math.sin(_a), 0.0, math.cos(_a))}
        _wedge_face = polygon_face(name=f"{name}_sector_{_i}", points=_points, plane=_plane)
        _wedge = scad.extrude_rsolid(profile=_wedge_face, direction=(0.0, 1.0, 0.0), distance=_high - _low)
        _tools.append(scad.intersect_rsolid(_ring, _wedge))
    return _tools

def turned_profile(name, points):
    _f = polygon_face(name=name, points=points)
    return scad.revolve_rsolid(profile=_f, axis=(0.0, 1.0, 0.0), origin=(0.0, 0.0, 0.0), angle=360.0)
```

Operations, applied in order: `step_1` takes `before`, each step takes the previous step's result, and `step_3` returns `after`.
```python
def step_1(FLOOR_Y, MID_R0, MID_R1, SPOKE_W, WALL_T, WIDE_W, before):
    _tools = perforation_tools(name='middle_openings', inner_radius=MID_R0, outer_radius=MID_R1, taper=0.0, floor_y=FLOOR_Y, plate_t=WALL_T, count=12, spoke_half=SPOKE_W / 2, wide_half=WIDE_W / 2)
    s1 = scad.cut_rsolid(before, _tools)
    return (s1,)

def step_2(BASE_R, BODY_H, FLOOR_Y, NECK_R, OUTER_R0, OUTER_R1, SPOKE_SKEW, SPOKE_W, WALL_T, WIDE_W, s1):
    _tools = perforation_tools(name='outer_openings', inner_radius=OUTER_R0, outer_radius=OUTER_R1, taper=(NECK_R - BASE_R) / BODY_H, floor_y=FLOOR_Y, plate_t=WALL_T, count=24, spoke_half=SPOKE_W / 2, wide_half=WIDE_W / 2, skew=SPOKE_SKEW)
    s2 = scad.cut_rsolid(s1, _tools)
    return (s2,)

def step_3(BASE_R, BODY_H, FLOOR_Y, NECK_R, SLOT_BACK_L, SLOT_BACK_T, SLOT_PHASE, SLOT_SKEW, SLOT_STEP_Y, SLOT_TOP_Y, SLOT_W, WALL_T, s2):
    _slope = (NECK_R - BASE_R) / BODY_H
    _cos = 1 / math.sqrt(1 + _slope * _slope)
    _sin = _slope * _cos
    _inside = BASE_R - WALL_T / _cos
    _low = FLOOR_Y + WALL_T
    _radius = SLOT_W / 2
    _phase = SLOT_PHASE * math.pi / 180
    _d = (math.cos(_phase), 0.0, math.sin(_phase))
    _t = (-math.sin(_phase), 0.0, math.cos(_phase))
    _radial_start = BASE_R - 5 * WALL_T
    _origin = (_d[0] * _radial_start - _t[0] * SLOT_SKEW, 0.0, _d[2] * _radial_start - _t[2] * SLOT_SKEW)
    _s = scad.make_sketch_rsketch(name='side_window', plane={'origin': _origin, 'x_axis': _t, 'y_axis': (0.0, 1.0, 0.0)})
    for _pid, _u, _v in (('p0', -_radius, _low), ('p1', _radius, _low), ('p2', _radius, SLOT_TOP_Y), ('p3', -_radius, SLOT_TOP_Y), ('c', 0.0, SLOT_TOP_Y)):
        _s = scad.add_point_rsketch(sketch=_s, point_id=_pid, x=_u, y=_v)
    _s = scad.add_line_rsketch(sketch=_s, entity_id='bottom', start='p0', end='p1')
    _s = scad.add_line_rsketch(sketch=_s, entity_id='right', start='p1', end='p2')
    _s = scad.add_arc_rsketch(sketch=_s, entity_id='end', start='p2', end='p3', center='c')
    _s = scad.add_line_rsketch(sketch=_s, entity_id='left', start='p3', end='p0')
    _s = scad.constrain_fix_rsketch(sketch=_s, target='p0')
    _s = scad.constrain_horizontal_rsketch(sketch=_s, line='bottom')
    _s = scad.constrain_vertical_rsketch(sketch=_s, line='right')
    _s = scad.constrain_vertical_rsketch(sketch=_s, line='left')
    _s = scad.constrain_tangent_rsketch(sketch=_s, a='end', b='right', at_a='start')
    _s = scad.constrain_tangent_rsketch(sketch=_s, a='end', b='left', at_a='end')
    _s = scad.constrain_radius_rsketch(sketch=_s, circle='end', value=_radius)
    _s = scad.constrain_length_rsketch(sketch=_s, line='right', value=SLOT_TOP_Y - _low)
    _face = scad.make_face_from_sketch_rface(sketch=_s, profile='bottom', require_fully_constrained=True)
    _window = scad.extrude_rsolid(profile=_face, direction=_d, distance=BODY_H / 2)
    _root_r = _inside + _slope * SLOT_STEP_Y
    _floor_r = _root_r + SLOT_BACK_T * _cos
    _floor_y = SLOT_STEP_Y - SLOT_BACK_T * _sin
    _end_r = _floor_r + SLOT_BACK_L * _sin
    _end_y = _floor_y + SLOT_BACK_L * _cos
    _reach = NECK_R + 10 * WALL_T
    _upper = SLOT_TOP_Y + SLOT_W
    _guard = turned_profile(name='window_depth_limit', points=[(_inside + _slope * _low, _low), (_root_r, SLOT_STEP_Y), (_floor_r, _floor_y), (_end_r, _end_y), (_end_r - SLOT_BACK_T * _cos, _end_y + SLOT_BACK_T * _sin), (_inside + _slope * _upper, _upper), (_reach, _upper), (_reach, _low)])
    _tool = scad.intersect_rsolid(_window, _guard)
    _tools = scad.radial_pattern_rsolidlist(shape=_tool, center=(0.0, 0.0, 0.0), axis=(0.0, 1.0, 0.0), count=24, total_rotation_angle=360.0)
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
