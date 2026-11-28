# Predict the result of 3 CAD operations

The code uses the SimpleCADAPI Python SDK (`scad`); `before` is the solid before the operation(s) and `after` is the resulting solid.

Parameters:
```python
def _():
    # ---- params ----
    BODY_W = scad.var("body_w", 27.0, unit="mm", comment="housing width")
    BODY_D = scad.var("body_d", 37.5, unit="mm", comment="housing depth")
    BODY_H = scad.var("body_h", 24.0, unit="mm", comment="housing height to shoulder")
    WAIST_W = scad.var("waist_w", 24.0, unit="mm", comment="central side relief width")
    WAIST_D = scad.var("waist_d", 12.5, unit="mm", comment="central side relief length")
    FLANGE_W = scad.var("flange_w", 40.0, unit="mm", comment="bezel width")
    FLANGE_D = scad.var("flange_d", 45.0, unit="mm", comment="bezel depth")
    FLANGE_T = scad.var("flange_t", 1.8, unit="mm", comment="flat ledge thickness")
    LIP_H = scad.var("lip_h", 3.5, unit="mm", comment="front lip crest")
    RIM_T = scad.var("rim_t", 1.5, unit="mm", comment="underside rim width")
    REBATE_H = scad.var("rebate_h", 1.0, unit="mm", comment="underside rebate height")
    POCKET_W = scad.var("pocket_w", 5.0, unit="mm", comment="latch recess depth")
    POCKET_D = scad.var("pocket_d", 9.0, unit="mm", comment="latch recess width")
    POCKET_H = scad.var("pocket_h", 12.0, unit="mm", comment="latch recess height")
    POCKET_Z = scad.var("pocket_z", -14.0, unit="mm", comment="latch recess lower datum")
    CLIP_Y = scad.var("clip_y", 12.25, unit="mm", comment="paired latch centers")
    CLIP_D = scad.var("clip_d", 7.0, unit="mm", comment="spring latch width")
    CLIP_T = scad.var("clip_t", 2.0, unit="mm", comment="spring web thickness")
    HOOK_T = scad.var("hook_t", 1.9, unit="mm", comment="hook thickness")
    HOOK_X = scad.var("hook_x", 13.4174, unit="mm", comment="hook outer tip datum")
    HOOK_Z = scad.var("hook_z", -2.1564, unit="mm", comment="hook outer tip height")
    HOOK_ANGLE = scad.var("hook_angle", 34.3333, unit="deg", comment="hook return angle")
    SPRING_SLOPE = scad.var("spring_angle", 10.6197, unit="deg", comment="spring angle from vertical")
    NOTCH_D = scad.var("notch_d", 4.4, unit="mm", comment="latch central opening width")
    NOTCH_TOP = scad.var("notch_top", -5.8626, unit="mm", comment="top of central latch opening")
    BUTTON_W = scad.var("button_w", 19.0, unit="mm", comment="square button base")
    BUTTON_R = scad.var("button_r", 3.0, unit="mm", comment="button base corners")
    BUTTON_T = scad.var("button_t", 2.5, unit="mm", comment="button straight skirt height")
    BUTTON_H = scad.var("button_h", 8.0, unit="mm", comment="button tapered crown height")
    CROWN_W = scad.var("crown_w", 6.0, unit="mm", comment="button crown square")
    CROWN_R = scad.var("crown_r", 2.0, unit="mm", comment="crown plan corners")
    STEM_W = scad.var("stem_w", 3.0, unit="mm", comment="square actuator stems")
    STEM_H = scad.var("stem_h", 2.0, unit="mm", comment="clearance below main button")
    TILT = scad.var("tilt", 5.4568, unit="deg", comment="main button inclination")
    COVER_Y = scad.var("cover_y", 8.1375, unit="mm", comment="main cover datum")
    COVER_Z = scad.var("cover_z", 5.6281, unit="mm", comment="cover raised pad center height")
    COVER_EDGE_Z = scad.var("cover_edge_z", 2.5, unit="mm", comment="outer cover loft height")
    COVER_FRONT = scad.var("cover_front", -7.5, unit="mm", comment="front of tapered cover")
    AUX_X = scad.var("aux_x", -3.0, unit="mm", comment="auxiliary actuator offset")
    AUX_Y = scad.var("aux_y", -12.5, unit="mm", comment="auxiliary actuator position")
    AUX_W = scad.var("aux_w", 21.0, unit="mm", comment="auxiliary foot width")
    AUX_D = scad.var("aux_d", 9.5, unit="mm", comment="auxiliary foot depth")
    AUX_Z = scad.var("aux_z", 2.0, unit="mm", comment="auxiliary foot underside")
    AUX_T = scad.var("aux_t", 2.0, unit="mm", comment="auxiliary foot thickness")
    AUX_BUMP_W = scad.var("aux_bump_w", 4.5, unit="mm", comment="auxiliary tapered actuator base width")
    AUX_TOP_W = scad.var("aux_top_w", 1.6, unit="mm", comment="auxiliary tapered actuator top width")
    AUX_TOP_R = scad.var("aux_top_r", 0.8, unit="mm", comment="auxiliary actuator upper edge radius")
    AUX_BUMP_H = scad.var("aux_bump_h", 3.0, unit="mm", comment="auxiliary tapered actuator height")
    CABLE_X = scad.var("cable_x", 7.7, unit="mm", comment="cable and conductor center")
    CABLE_R = scad.var("cable_r", 4.0, unit="mm", comment="cable jacket radius")
    CABLE_Z = scad.var("cable_z", -107.5, unit="mm", comment="cable lower end")
    CABLE_H = scad.var("cable_h", 51.0, unit="mm", comment="jacket length")
    WIRE_R = scad.var("wire_r", 0.75, unit="mm", comment="individual conductor radius")
    WIRE_TOP = scad.var("wire_top", -15.5, unit="mm", comment="conductor entry level")
    WIRE_PITCH = scad.var("wire_pitch", 2.0, unit="mm", comment="linear terminal pitch")
    BOOT_W = scad.var("boot_w", 9.6, unit="mm", comment="terminal extension width")
    BOOT_D = scad.var("boot_d", 31.0, unit="mm", comment="terminal extension length")
    BOOT_X = scad.var("boot_x", 4.9, unit="mm", comment="terminal extension center")
    BOOT_H = scad.var("boot_h", 2.5, unit="mm", comment="terminal extension projection")
    SLOT_W = scad.var("slot_w", 2.0, unit="mm", comment="conductor channel width")
    SLOT_D = scad.var("slot_d", 23.0, unit="mm", comment="conductor channel length")
    KEY_X = scad.var("key_x", 2.8, unit="mm", comment="terminal key slot center")
    KEY_D = scad.var("key_d", 19.8, unit="mm", comment="terminal key slot length")
    KEY_H = scad.var("key_h", 1.7, unit="mm", comment="terminal key slot depth")
    MICRO_R = scad.var("micro_r", 0.1, unit="mm", comment="latch edge radius")
    BODY_R = scad.var("body_r", 0.5, unit="mm", comment="housing edge radius")
    AUX_R = scad.var("aux_r", 2.0, unit="mm", comment="auxiliary foot corner radius")
    REBATE_R = scad.var("rebate_r", 3.5, unit="mm", comment="underside rebate corners")
    FLANGE_R = scad.var("flange_r", 5.0, unit="mm", comment="outer bezel corners")
    return AUX_BUMP_H, AUX_BUMP_W, AUX_D, AUX_R, AUX_T, AUX_TOP_R, AUX_TOP_W, AUX_W, AUX_X, AUX_Y, AUX_Z, BODY_D, BODY_H, BODY_R, BODY_W, BOOT_D, BOOT_H, BOOT_W, BOOT_X, BUTTON_H, BUTTON_R, BUTTON_T, BUTTON_W, CABLE_H, CABLE_R, CABLE_X, CABLE_Z, CLIP_D, CLIP_T, CLIP_Y, COVER_EDGE_Z, COVER_FRONT, COVER_Y, COVER_Z, CROWN_R, CROWN_W, FLANGE_D, FLANGE_R, FLANGE_T, FLANGE_W, HOOK_ANGLE, HOOK_T, HOOK_X, HOOK_Z, KEY_D, KEY_H, KEY_X, LIP_H, MICRO_R, NOTCH_D, NOTCH_TOP, POCKET_D, POCKET_H, POCKET_W, POCKET_Z, REBATE_H, REBATE_R, RIM_T, SLOT_D, SLOT_W, SPRING_SLOPE, STEM_H, STEM_W, TILT, WAIST_D, WAIST_W, WIRE_PITCH, WIRE_R, WIRE_TOP

def _(auxiliary_tip_round):
    model = scad.Part(part_id="model", body=auxiliary_tip_round)
    return (model,)

# helper functions
def face_sel(kind, normal=None, center=None, area=None):
    _p = [ql.prop("geom.type", "==", kind)]
    for _c, _v in zip("xyz", normal or ()):
        _p += [ql.prop(f"geom.normal.{_c}", ">", _v-0.001), ql.prop(f"geom.normal.{_c}", "<", _v+0.001)]
    for _c, (_lo, _hi) in (center or {}).items():
        _p += [ql.prop(f"geom.center.{_c}", ">", _lo), ql.prop(f"geom.center.{_c}", "<", _hi)]
    if area:
        _p += [ql.prop("geom.area", ">", area[0]), ql.prop("geom.area", "<", area[1])]
    return ql.faces().where(ql.and_(*_p))
```

Operations, applied in order: `step_1` takes `before`, each step takes the previous step's result, and `step_3` returns `after`.
```python
def step_1(CABLE_H, CABLE_X, CABLE_Z, WIRE_PITCH, WIRE_R, WIRE_TOP, before):
    _wires = []
    for _index in range(-4, 5):
        _j = abs(_index)
        _sgn = 1 if _index >= 0 else -1
        _y0 = _index * WIRE_PITCH
        if _j == 0:
            _wire = scad.make_cylinder_rsolid(radius=WIRE_R, height=WIRE_TOP - (CABLE_Z + CABLE_H) + 0.15, bottom_face_center=(CABLE_X, 0, CABLE_Z + CABLE_H - 0.1))
        else:
            if _j == 1:
                _sections = ((0, _y0, WIRE_TOP), (-0.542, 1.538, -25.822), (-2.18, -0.378, -42.877), (-1.891, -1.716, CABLE_Z + CABLE_H - 0.1))
            elif _j == 2:
                _sections = ((0, _y0, WIRE_TOP), (-0.8291, 3.518, -29.2615), (-2.2269, 2.1835, -42.9094), (-2.5593, 0.1637, CABLE_Z + CABLE_H - 0.1))
            elif _j == 3:
                _sections = ((0, _y0, WIRE_TOP), (-0.6673, 5.4653, -29.2683), (-1.7423, 4.0268, -42.9267), (-1.8342, 1.9327, CABLE_Z + CABLE_H - 0.1))
            else:
                _sections = ((0, _y0, WIRE_TOP), (0.5026, 6.9524, -29.6139), (0.5026, 5.1191, -43.6139), (0.05, 2.7158, CABLE_Z + CABLE_H - 0.1))
            _profiles = []
            for _k, (_dx, _y, _z) in enumerate(_sections):
                _s = scad.make_sketch_rsketch(name=f'wire_{_index}_{_k}', plane={'origin': (CABLE_X + _sgn * _dx, _sgn * _y if _k else _y0, _z), 'x_axis': (1, 0, 0), 'y_axis': (0, 1, 0)})
                _s = scad.add_point_rsketch(sketch=_s, point_id='center', x=0, y=0)
                _s = scad.add_circle_rsketch(sketch=_s, entity_id='circle', center='center', radius=WIRE_R)
                _s = scad.constrain_fix_rsketch(sketch=_s, target='center')
                _s = scad.constrain_radius_rsketch(sketch=_s, circle='circle', value=WIRE_R)
                _profiles.append(scad.make_face_from_sketch_rface(sketch=_s, profile='circle', require_fully_constrained=True))
            _wire = scad.loft_rsolid(profiles=[_f.get_outer_wire() for _f in _profiles], ruled=False)
        _wires.append(_wire)
    s1 = scad.union_rsolid(before, _wires)
    return (s1,)

def step_2(CABLE_H, CABLE_R, CABLE_X, CABLE_Z, s1):
    _jacket = scad.make_cylinder_rsolid(radius=CABLE_R, height=CABLE_H, bottom_face_center=(CABLE_X, 0, CABLE_Z))
    s2 = scad.union_rsolid(s1, _jacket)
    return (s2,)

def step_3(BODY_W, CLIP_D, CLIP_Y, HOOK_ANGLE, MICRO_R, NOTCH_D, NOTCH_TOP, POCKET_D, POCKET_H, POCKET_Z, SPRING_SLOPE, s2):
    _edges = []
    for _sx in (-1, 1):
        for _sy in (-1, 1):
            _outer = face_sel(kind='PLANE', normal=(_sx, 0, 0), center={'x': (_sx * BODY_W / 2 - 0.01, _sx * BODY_W / 2 + 0.01), 'y': (_sy * CLIP_Y - 5, _sy * CLIP_Y + 5)})
            for _normal, _axis, _value in (((0, 0, -1), 'z', POCKET_Z + POCKET_H), ((0, 0, 1), 'z', POCKET_Z), ((0, _sy, 0), 'y', _sy * (CLIP_Y - POCKET_D / 2)), ((0, -_sy, 0), 'y', _sy * (CLIP_Y + POCKET_D / 2))):
                _wall = face_sel(kind='PLANE', normal=_normal, center={_axis: (_value - 0.01, _value + 0.01)})
                _edges.extend(_outer.shared_boundary(_wall, to_kind='edge').resolve(s2))
            _roof = face_sel(kind='PLANE', normal=(_sx * math.cos(math.radians(HOOK_ANGLE)), 0, math.sin(math.radians(HOOK_ANGLE))), center={'y': (_sy * CLIP_Y - 0.01, _sy * CLIP_Y + 0.01)})
            for _dy in (-CLIP_D / 2, CLIP_D / 2):
                _y = _sy * CLIP_Y + _dy
                _side = face_sel(kind='PLANE', normal=(0, 1 if _dy > 0 else -1, 0), center={'y': (_y - 0.01, _y + 0.01)})
                _edges.extend(_roof.shared_boundary(_side, to_kind='edge').exactly(1).resolve(s2))
            _beam = face_sel(kind='PLANE', normal=(_sx * math.cos(math.radians(SPRING_SLOPE)), 0, -math.sin(math.radians(SPRING_SLOPE))), center={'y': (_sy * CLIP_Y - 0.01, _sy * CLIP_Y + 0.01)})
            _tip = face_sel(kind='PLANE', normal=(-_sx * math.sin(math.radians(HOOK_ANGLE)), 0, math.cos(math.radians(HOOK_ANGLE))), center={'y': (_sy * CLIP_Y - 0.01, _sy * CLIP_Y + 0.01)})
            _ceiling = face_sel(kind='PLANE', normal=(0, 0, -1), center={'z': (NOTCH_TOP - 0.01, NOTCH_TOP + 0.01), 'y': (_sy * CLIP_Y - 0.01, _sy * CLIP_Y + 0.01), 'x': (_sx * (BODY_W / 2 + 1) - 2, _sx * (BODY_W / 2 + 1) + 2)})
            _edges.extend(_outer.shared_boundary(_ceiling, to_kind='edge').exactly(1).resolve(s2))
            for _sign in (-1, 1):
                _y = _sy * CLIP_Y + _sign * NOTCH_D / 2
                _wall = face_sel(kind='PLANE', normal=(0, -_sign, 0), center={'y': (_y - 0.01, _y + 0.01), 'x': (_sx * (BODY_W / 2 + 1) - 2, _sx * (BODY_W / 2 + 1) + 2)})
                _edges.extend(_outer.shared_boundary(_wall, to_kind='edge').exactly(1).resolve(s2))
                _edges.extend(_ceiling.shared_boundary(_wall, to_kind='edge').exactly(1).resolve(s2))
    after = scad.fillet_rsolid(solid=s2, edges=_edges, radius=MICRO_R)
    return (after,)
```

Image 1 shows `before`. Image 2 shows four candidate results A-D. Each image shows the part in panels: two opposite isometric views (camera at +X,-Y,+Z, then at -X,+Y,-Z; Z up), an X-ray wireframe from the first view's direction (visible edges solid, hidden edges dashed) and, when the change is small, a DETAIL panel that zooms on the orange box drawn in one of the views. All images in this question share the same scale, framing and zoom box.
Which candidate is `after`, the result of applying all 3 operations to `before`?

## Files

- Image 1: `/workspace/inputs/image1.png`
- Image 2: `/workspace/inputs/image2.png`

## Answer

Write a single letter (A, B, C or D) to `/workspace/answer.txt`.
