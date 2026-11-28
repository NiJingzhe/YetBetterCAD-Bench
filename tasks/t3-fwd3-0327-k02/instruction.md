# Predict the result of 3 CAD operations

The code uses the SimpleCADAPI Python SDK (`scad`); `before` is the solid before the operation(s) and `after` is the resulting solid.

Parameters:
```python
def _():
    # ---- params ----
    WIDTH = scad.var("width", 32.0, unit="mm", comment="Bracket width about the X midplane")
    FLANGE_T = scad.var("flange_t", 6.0, unit="mm", comment="Flange thickness behind the front datum")
    ELBOW_Z = scad.var("elbow_z", -18.0, unit="mm", comment="Virtual front intersection with the 45 degree web")
    TOP_Z = scad.var("top_z", -21.0, unit="mm", comment="Mounting bracket top datum")
    REAR_SUM = scad.var("rear_sum", -29.3137, unit="mm", comment="Y plus Z on the rear 45 degree web")
    MOUNT_Y = scad.var("mount_y", 17.0, unit="mm", comment="Mounting face offset from flange datum")
    MOUNT_Z = scad.var("mount_z", -27.0, unit="mm", comment="Upper mounting hole row")
    PITCH = scad.var("mount_pitch", 10.0, unit="mm", comment="Mounting hole spacing horizontally and vertically")
    OUTER_R = scad.var("outer_r", 17.9, unit="mm", comment="Tooth tip radius; tooth outline scales with this")
    TOOTH_STEP = scad.var("tooth_step", 24.0, unit="deg", comment="Angular tooth pitch")
    ROOT_JOIN_R = scad.var("root_join_r", 18.3, unit="mm", comment="Left flange to web circular transition")
    RECESS_R = scad.var("recess_r", 11.0, unit="mm", comment="Rear circular flange recess")
    RECESS_DEPTH = scad.var("recess_depth", 2.0, unit="mm", comment="Rear recess and small counterbore depth")
    BOLT_PCD_R = scad.var("bolt_pcd_r", 8.0, unit="mm", comment="Eight holes on a concentric bolt circle")
    SMALL_R = scad.var("small_r", 1.1, unit="mm", comment="Small flange hole radius")
    COUNTER_R = scad.var("counter_r", 2.65, unit="mm", comment="Four front flange counterbore radii and nut half width")
    BORE_R = scad.var("bore_r", 3.65, unit="mm", comment="Central shaft bore radius")
    MOUNT_R = scad.var("mount_r", 1.35, unit="mm", comment="Mounting screw clearance radius")
    ACCESS_R = scad.var("access_r", 3.5, unit="mm", comment="Rear mounting screw access radius")
    NUT_HALF_H = scad.var("nut_half_h", 3.06, unit="mm", comment="Hexagonal nut recess half height")
    SKIN = scad.var("mount_skin", 2.5, unit="mm", comment="Material between nut recess and mounting face")
    NUT_DEPTH = scad.var("nut_depth", 3.0, unit="mm", comment="Nut recess depth")
    WEB_R = scad.var("web_r", 5.0, unit="mm", comment="Web bend radii")
    CORNER_R = scad.var("corner_r", 6.0, unit="mm", comment="Mounting outline corner radii")
    EDGE_C = scad.var("edge_c", 2.0, unit="mm", comment="Rear perimeter chamfer")
    BORE_C = scad.var("bore_c", 0.5, unit="mm", comment="Shaft bore entry chamfers")
    return ACCESS_R, BOLT_PCD_R, BORE_C, BORE_R, CORNER_R, COUNTER_R, EDGE_C, ELBOW_Z, FLANGE_T, MOUNT_R, MOUNT_Y, MOUNT_Z, NUT_DEPTH, NUT_HALF_H, OUTER_R, PITCH, REAR_SUM, RECESS_DEPTH, RECESS_R, ROOT_JOIN_R, SKIN, SMALL_R, TOOTH_STEP, TOP_Z, WEB_R, WIDTH

def _(bore_entry_bevels):
    model = scad.Part(part_id="model", body=bore_entry_bevels)
    return (model,)

# helper functions
def polygon_face(name, plane, points):
    """Dimension a polygon successively from its first datum point."""
    _s = scad.make_sketch_rsketch(name=name, plane=plane)
    for _i, (_x, _y) in enumerate(points):
        _s = scad.add_point_rsketch(sketch=_s, point_id=f"p{_i}", x=_x, y=_y)
    for _i in range(len(points)):
        _s = scad.add_line_rsketch(sketch=_s, entity_id=f"e{_i}", start=f"p{_i}", end=f"p{(_i + 1) % len(points)}")
    _s = scad.constrain_fix_rsketch(sketch=_s, target="p0")
    for _i in range(1, len(points)):
        _dx = points[_i][0] - points[_i - 1][0]
        _dy = points[_i][1] - points[_i - 1][1]
        if abs(float(_dy)) < 0.000001:
            _s = scad.constrain_horizontal_rsketch(sketch=_s, line=f"e{_i-1}")
            _s = scad.constrain_distance_x_rsketch(sketch=_s, a=f"p{_i-1}", b=f"p{_i}", value=_dx)
        elif abs(float(_dx)) < 0.000001:
            _s = scad.constrain_vertical_rsketch(sketch=_s, line=f"e{_i-1}")
            _s = scad.constrain_distance_y_rsketch(sketch=_s, a=f"p{_i-1}", b=f"p{_i}", value=_dy)
        else:
            _s = scad.constrain_distance_x_rsketch(sketch=_s, a=f"p{_i-1}", b=f"p{_i}", value=_dx)
            _s = scad.constrain_distance_y_rsketch(sketch=_s, a=f"p{_i-1}", b=f"p{_i}", value=_dy)
    return scad.make_face_from_sketch_rface(sketch=_s, profile="e0", require_fully_constrained=True)
```

Operations, applied in order: `step_1` takes `before`, each step takes the previous step's result, and `step_3` returns `after`.
```python
def step_1(CORNER_R, FLANGE_T, MOUNT_Y, MOUNT_Z, PITCH, TOP_Z, before):
    _tip_z = MOUNT_Z - PITCH - CORNER_R * math.sqrt(2)
    _half = TOP_Z - _tip_z
    _face = polygon_face(name='symmetric_mounting_outline', plane={'origin': (0.0, -FLANGE_T, 0.0), 'x_axis': (1.0, 0.0, 0.0), 'y_axis': (0.0, 0.0, 1.0)}, points=[(-_half, TOP_Z), (_half, TOP_Z), (0.0, _tip_z)])
    _triangle = scad.extrude_rsolid(profile=_face, direction=(0.0, 1.0, 0.0), distance=MOUNT_Y + FLANGE_T)
    _side = polygon_face(name='lower_web_section', plane={'origin': (-_half, 0.0, 0.0), 'x_axis': (0.0, 1.0, 0.0), 'y_axis': (0.0, 0.0, 1.0)}, points=[(-FLANGE_T, TOP_Z), (MOUNT_Y, TOP_Z), (MOUNT_Y, _tip_z), (-29.3137 - _tip_z, _tip_z), (-FLANGE_T, -29.3137 + FLANGE_T)])
    _wedge = scad.extrude_rsolid(profile=_side, direction=(1.0, 0.0, 0.0), distance=2 * _half)
    _lower = scad.intersect_rsolid(_triangle, _wedge)
    _upper = scad.intersect_rsolid(before, scad.extrude_rsolid(profile=polygon_face(name='outline_envelope', plane={'origin': (0.0, -FLANGE_T - 5.0, 0.0), 'x_axis': (1.0, 0.0, 0.0), 'y_axis': (0.0, 0.0, 1.0)}, points=[(-_half, TOP_Z + 5.0), (_half, TOP_Z + 5.0), (_half, TOP_Z), (0.0, _tip_z), (-_half, TOP_Z)]), direction=(0.0, 1.0, 0.0), distance=MOUNT_Y + FLANGE_T + 10.0))
    s1 = scad.union_rsolid(_upper, _lower)
    return (s1,)

def step_2(ELBOW_Z, FLANGE_T, OUTER_R, ROOT_JOIN_R, TOOTH_STEP, WIDTH, s1):
    _scale = OUTER_R / 17.9
    _segments = [('L', (WIDTH / 2, ELBOW_Z)), ('L', (WIDTH / 2, -math.sqrt(OUTER_R ** 2 - (WIDTH / 2) ** 2))), ('A', (0.0, 0.0), (17.5846 * _scale, -3.3453 * _scale), 1), ('A', (10.7599 * _scale, -9.0855 * _scale), (15.4787 * _scale, -1.5185 * _scale), 1), ('A', (12.8339 * _scale, -5.7465 * _scale), (14.1598 * _scale, -0.9389 * _scale), 1), ('A', (14.2927 * _scale, -0.4569 * _scale), (13.793 * _scale, -0.4409 * _scale), -1)]
    _tooth = [((0.0, 0.0), (13.793, 0.4409), 1), ((14.2927, 0.4569), (14.1598, 0.9389), -1), ((12.8339, 5.7465), (15.4787, 1.5185), 1), ((10.7599, 9.0855), (17.5846, 3.3453), 1), ((0.0, 0.0), (17.425, 4.0962), 1), ((13.5251, -3.9235), (14.7581, 4.9085), 1), ((14.0616, -0.0297), (13.3175, 4.9016), 1), ((13.2429, 5.396), (12.7798, 5.2073), -1)]
    for _j in range(8):
        _a = math.radians(_j * TOOTH_STEP)
        _c, _sine = (math.cos(_a), math.sin(_a))
        for _center, _end, _sign in _tooth[:6 if _j == 7 else 8]:
            _center = (_scale * (_center[0] * _c - _center[1] * _sine), _scale * (_center[0] * _sine + _center[1] * _c))
            _end = (_scale * (_end[0] * _c - _end[1] * _sine), _scale * (_end[0] * _sine + _end[1] * _c))
            _segments.append(('A', _center, _end, _sign))
    _segments += [('A', (-13.7482 * _scale, 2.9526 * _scale), (-14.7468 * _scale, -1.9335 * _scale), 1), ('A', (-14.9471 * _scale, -2.9132 * _scale), (-13.9613 * _scale, -3.0816 * _scale), -1), ('A', (-WIDTH, 0.0), (-WIDTH / 2, -math.sqrt(ROOT_JOIN_R ** 2 - (WIDTH / 2) ** 2)), -1), ('L', (-WIDTH / 2, ELBOW_Z))]
    _vertices = [(-WIDTH / 2, ELBOW_Z)] + [_seg[1] if _seg[0] == 'L' else _seg[2] for _seg in _segments]
    _fixed_centers = set()
    _tip_arcs = set()
    for _i, _seg in enumerate(_segments):
        if _seg[0] == 'A' and abs(float(_seg[1][0])) + abs(float(_seg[1][1])) < 1e-06:
            _fixed_centers.add(_i)
            _r = OUTER_R if math.hypot(*_vertices[_i + 1]) > 15.0 * _scale else 13.8 * _scale
            if float(_r) > 15.0 * _scale:
                _tip_arcs.add(_i)
            for _k in (_i, _i + 1):
                _norm = (_vertices[_k][0] ** 2 + _vertices[_k][1] ** 2) ** 0.5
                _vertices[_k] = (_vertices[_k][0] * _r / _norm, _vertices[_k][1] * _r / _norm)
        elif _seg[0] == 'A' and _i == len(_segments) - 2:
            _fixed_centers.add(_i)
            for _k in (_i, _i + 1):
                _dx, _dy = (_vertices[_k][0] + WIDTH, _vertices[_k][1])
                _norm = (_dx ** 2 + _dy ** 2) ** 0.5
                _vertices[_k] = (-WIDTH + _dx * ROOT_JOIN_R / _norm, _dy * ROOT_JOIN_R / _norm)
    _sk = scad.make_sketch_rsketch(name='repeated_tooth_outline', plane={'origin': (0.0, -FLANGE_T, 0.0), 'x_axis': (1.0, 0.0, 0.0), 'y_axis': (0.0, 0.0, 1.0)})
    _sk = scad.add_point_rsketch(sketch=_sk, point_id='p0', x=-WIDTH / 2, y=ELBOW_Z)
    _sk = scad.constrain_fix_rsketch(sketch=_sk, target='p0')
    for _i, _seg in enumerate(_segments):
        _end = _vertices[_i + 1]
        _next = 'p0' if _i == len(_segments) - 1 else f'p{_i + 1}'
        if _next != 'p0':
            _sk = scad.add_point_rsketch(sketch=_sk, point_id=_next, x=_end[0], y=_end[1])
            _sk = scad.constrain_fix_rsketch(sketch=_sk, target=_next)
        if _seg[0] == 'L':
            _sk = scad.add_line_rsketch(sketch=_sk, entity_id=f'e{_i}', start=f'p{_i}', end=_next)
        else:
            _sk = scad.add_point_rsketch(sketch=_sk, point_id=f'c{_i}', x=_seg[1][0], y=_seg[1][1])
            if _i in _fixed_centers:
                _sk = scad.constrain_fix_rsketch(sketch=_sk, target=f'c{_i}')
            _start, _finish = (f'p{_i}', _next) if _seg[3] == 1 else (_next, f'p{_i}')
            _sk = scad.add_arc_rsketch(sketch=_sk, entity_id=f'e{_i}', start=_start, end=_finish, center=f'c{_i}')
    for _i in range(1, len(_segments)):
        if _segments[_i][0] == 'A' and _segments[_i - 1][0] == 'A' and (_i not in _tip_arcs) and (_i - 1 not in _tip_arcs):
            _sk = scad.constrain_tangent_rsketch(sketch=_sk, a=f'e{_i - 1}', b=f'e{_i}', at_a='end' if _segments[_i - 1][3] == 1 else 'start', at_b='start' if _segments[_i][3] == 1 else 'end')
    _face = scad.make_face_from_sketch_rface(sketch=_sk, profile='e0', require_fully_constrained=True)
    _flange = scad.extrude_rsolid(profile=_face, direction=(0.0, 1.0, 0.0), distance=FLANGE_T)
    s2 = scad.union_rsolid(s1, _flange)
    return (s2,)

def step_3(FLANGE_T, RECESS_DEPTH, RECESS_R, s2):
    _tool = scad.make_cylinder_rsolid(radius=RECESS_R, height=RECESS_DEPTH + 5.0, bottom_face_center=(0.0, -FLANGE_T - 5.0, 0.0), axis=(0.0, 1.0, 0.0))
    after = scad.cut_rsolid(s2, _tool)
    return (after,)
```

Image 1 shows `before`. Image 2 shows four candidate results A-D. Each image shows the part in panels: two opposite isometric views (camera at +X,-Y,+Z, then at -X,+Y,-Z; Z up), an X-ray wireframe from the first view's direction (visible edges solid, hidden edges dashed) and, when the change is small, a DETAIL panel that zooms on the orange box drawn in one of the views. All images in this question share the same scale, framing and zoom box.
Which candidate is `after`, the result of applying all 3 operations to `before`?

## Files

- Image 1: `/workspace/inputs/image1.png`
- Image 2: `/workspace/inputs/image2.png`

## Answer

Write a single letter (A, B, C or D) to `/workspace/answer.txt`.
