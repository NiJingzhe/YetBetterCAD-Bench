# Predict the result of 3 CAD operations

The code uses the SimpleCADAPI Python SDK (`scad`); `before` is the solid before the operation(s) and `after` is the resulting solid.

Parameters:
```python
def _():
    # ---- params ----
    BOARD_L = scad.var("board_l", 51.5, unit="mm", comment="Board length, centered on X")
    BOARD_W = scad.var("board_w", 28.3, unit="mm", comment="Board width, centered on Z")
    BOARD_T = scad.var("board_t", 2.0, unit="mm", comment="Board thickness along Y")
    CORNER_X = scad.var("corner_x", 1.1438, unit="mm", comment="Board corner setback along X")
    CORNER_Z = scad.var("corner_z", 1.65, unit="mm", comment="Board corner setback along Z")
    NOTCH_R = scad.var("notch_r", 1.5, unit="mm", comment="Connector board relief radius and depth")
    NOTCH_HALF = scad.var("notch_half", 4.0, unit="mm", comment="Half distance between relief centers")
    MOUNT_R = scad.var("mount_r", 1.5875, unit="mm", comment="Four mounting hole radii")
    MOUNT_LEFT = scad.var("mount_left", -23.1625, unit="mm", comment="Left mounting hole column")
    MOUNT_RIGHT = scad.var("mount_right", 22.875, unit="mm", comment="Right mounting hole column")
    MOUNT_Z = scad.var("mount_z", 11.6625, unit="mm", comment="Half mounting row spacing")
    MOUNT_OFFSET = scad.var("mount_offset", 0.1, unit="mm", comment="Mounting row datum shift")
    PITCH = scad.var("pitch", 2.54, unit="mm", comment="Header pin pitch; fifteen positions in each row")
    PIN_FIRST = scad.var("pin_first", -15.5, unit="mm", comment="First header position along X")
    PIN_ROW = scad.var("pin_row", 12.7, unit="mm", comment="Header row offset from board midplane")
    PIN_S = scad.var("pin_s", 0.5, unit="mm", comment="Square pin cross section")
    PIN_DOWN = scad.var("pin_down", 8.0, unit="mm", comment="Pin tail below board underside")
    PIN_UP = scad.var("pin_up", 1.5875, unit="mm", comment="Pin projection above board")
    HOUSING_X = scad.var("housing_x", 2.0, unit="mm", comment="Header cell width")
    HOUSING_Z = scad.var("housing_z", 2.7, unit="mm", comment="Header cell depth")
    HOUSING_H = scad.var("housing_h", 3.0, unit="mm", comment="Header insulator height")
    HOUSING_BEVEL = scad.var("housing_bevel", 0.3, unit="mm", comment="Header corner bevel")
    WEB_Z = scad.var("web_z", 2.0, unit="mm", comment="Width of header interconnecting webs")
    WEB_RECESS = scad.var("web_recess", 0.5, unit="mm", comment="Web underside setback")
    SOLDER_R = scad.var("solder_r", 0.5, unit="mm", comment="Pin to board blend radius")
    SMD_H = scad.var("smd_h", 0.5, unit="mm", comment="Small component height")
    SMD_L = scad.var("smd_l", 2.0, unit="mm", comment="Small component long side")
    SMD_W = scad.var("smd_w", 0.75, unit="mm", comment="Small component short side")
    BANK_X = scad.var("bank_x", -4.75, unit="mm", comment="Passive bank center")
    BANK_END = scad.var("bank_end", 4.8125, unit="mm", comment="Seven component bank half span")
    END_Z = scad.var("end_z", 7.6875, unit="mm", comment="Split passive pair row")
    AUX_X = scad.var("aux_x", -9.0373, unit="mm", comment="Auxiliary component column")
    AUX_TOP = scad.var("aux_top", 8.3125, unit="mm", comment="Upper auxiliary passive center")
    AUX_LOW = scad.var("aux_low", -2.4062, unit="mm", comment="Lower auxiliary passive center")
    AUX_CAP_Z = scad.var("aux_cap_z", -7.1875, unit="mm", comment="Tall auxiliary component center")
    LEFT_X = scad.var("left_x", -18.125, unit="mm", comment="Left passive column center")
    IC_X = scad.var("ic_x", -13.8937, unit="mm", comment="Square IC center")
    IC_Z = scad.var("ic_z", 5.4375, unit="mm", comment="Square IC center along Z")
    IC_SIZE = scad.var("ic_size", 5.0, unit="mm", comment="Square IC side")
    REG_X = scad.var("reg_x", -13.7687, unit="mm", comment="Three lead component center")
    REG_Z = scad.var("reg_z", -4.15, unit="mm", comment="Three lead component center along Z")
    REG_L = scad.var("reg_l", 6.0, unit="mm", comment="Three lead component length")
    REG_W = scad.var("reg_w", 3.0, unit="mm", comment="Three lead component depth")
    MODULE_X = scad.var("module_x", 12.0, unit="mm", comment="Raised module center")
    MODULE_L = scad.var("module_l", 25.5, unit="mm", comment="Raised module substrate length")
    MODULE_W = scad.var("module_w", 18.0, unit="mm", comment="Raised module substrate width")
    MODULE_T = scad.var("module_t", 1.5, unit="mm", comment="Module substrate thickness")
    COVER_L = scad.var("cover_l", 18.0, unit="mm", comment="Module cover length")
    COVER_W = scad.var("cover_w", 16.0, unit="mm", comment="Module cover width")
    COVER_H = scad.var("cover_h", 3.0, unit="mm", comment="Module cover height above substrate")
    TRACE_X = scad.var("trace_x", 24.2544, unit="mm", comment="Antenna outer edge")
    TRACE_INNER = scad.var("trace_inner", 21.2587, unit="mm", comment="Antenna inside return edge")
    TRACE_END = scad.var("trace_end", 18.4797, unit="mm", comment="Antenna free end")
    TRACE_W = scad.var("trace_w", 1.0, unit="mm", comment="Antenna track width")
    TRACE_H = scad.var("trace_h", 0.1, unit="mm", comment="Antenna relief height")
    BUTTON_X = scad.var("button_x", -22.8373, unit="mm", comment="Switch center column")
    BUTTON_Z = scad.var("button_z", 8.15, unit="mm", comment="Mirrored switch centers")
    BUTTON_L = scad.var("button_l", 4.0, unit="mm", comment="Switch base length")
    BUTTON_W = scad.var("button_w", 3.0, unit="mm", comment="Switch base width")
    BUTTON_H = scad.var("button_h", 1.25, unit="mm", comment="Switch base height")
    BUTTON_R = scad.var("button_r", 1.0, unit="mm", comment="Switch actuator radius")
    DIMPLE_R = scad.var("dimple_r", 0.3, unit="mm", comment="Two passive top recess radii")
    USB_L = scad.var("usb_l", 5.5, unit="mm", comment="Connector shell length")
    USB_H = scad.var("usb_h", 3.0, unit="mm", comment="Connector height above board")
    USB_HALF = scad.var("usb_half", 4.25, unit="mm", comment="Connector half width")
    USB_BEVEL = scad.var("usb_bevel", 1.0, unit="mm", comment="Lower connector shoulder bevel")
    SHELL_T = scad.var("shell_t", 0.2, unit="mm", comment="Connector sheet thickness")
    USB_CAVITY = scad.var("usb_cavity", 4.0, unit="mm", comment="Connector front cavity depth")
    USB_REAR = scad.var("usb_rear", 0.25, unit="mm", comment="Connector rear plate thickness")
    USB_INNER_R = scad.var("usb_inner_r", 0.8, unit="mm", comment="Connector inner corner radius")
    USB_OUTER_R = scad.var("usb_outer_r", 1.0, unit="mm", comment="Connector outer corner radius")
    TONGUE_H = scad.var("tongue_h", 0.759, unit="mm", comment="Connector tongue thickness")
    TONGUE_Y = scad.var("tongue_y", 3.4346, unit="mm", comment="Tongue bottom height")
    TONGUE_Z = scad.var("tongue_z", 2.8448, unit="mm", comment="Tongue half width")
    REAR_Y = scad.var("rear_y", 4.6673, unit="mm", comment="Rear latch round slot center height")
    REAR_SLOT = scad.var("rear_slot", 1.4111, unit="mm", comment="Rear upper slot outer edge")
    REAR_FLOOR = scad.var("rear_floor", 2.9943, unit="mm", comment="Rear lower opening ceiling")
    REAR_CHAMFER = scad.var("rear_chamfer", 0.183, unit="mm", comment="Rear opening bevel along Z")
    REAR_LEG = scad.var("rear_leg", 0.244, unit="mm", comment="Rear opening bevel along Y")
    LEAD_T = scad.var("lead_t", 0.05, unit="mm", comment="Thin lead sheet thickness")
    LEAD_R = scad.var("lead_r", 0.3126, unit="mm", comment="Small lead lower bend radius")
    LEAD_CY = scad.var("lead_cy", 2.1289, unit="mm", comment="Lead first bend center height")
    LEAD_CZ = scad.var("lead_cz", -1.2473, unit="mm", comment="Lead first bend center along Z")
    LEAD_DY = scad.var("lead_dy", 0.1025, unit="mm", comment="Distance between bend centers along Y")
    LEAD_DZ = scad.var("lead_dz", -0.8486, unit="mm", comment="Distance between bend centers along Z")
    TAB_CY = scad.var("tab_cy", 1.8778, unit="mm", comment="Broad tab bend center height")
    TAB_CZ = scad.var("tab_cz", -7.1537, unit="mm", comment="Broad tab bend center along Z")
    TAB_R = scad.var("tab_r", 0.7871, unit="mm", comment="Broad tab inner bend radius")
    return AUX_CAP_Z, AUX_LOW, AUX_TOP, AUX_X, BANK_END, BANK_X, BOARD_L, BOARD_T, BOARD_W, BUTTON_H, BUTTON_L, BUTTON_R, BUTTON_W, BUTTON_X, BUTTON_Z, CORNER_X, CORNER_Z, COVER_H, COVER_L, COVER_W, DIMPLE_R, END_Z, HOUSING_BEVEL, HOUSING_H, HOUSING_X, HOUSING_Z, IC_SIZE, IC_X, IC_Z, LEAD_CY, LEAD_CZ, LEAD_DY, LEAD_DZ, LEAD_R, LEAD_T, LEFT_X, MODULE_L, MODULE_T, MODULE_W, MODULE_X, MOUNT_LEFT, MOUNT_OFFSET, MOUNT_R, MOUNT_RIGHT, MOUNT_Z, NOTCH_HALF, NOTCH_R, PIN_DOWN, PIN_FIRST, PIN_ROW, PIN_S, PIN_UP, PITCH, REAR_CHAMFER, REAR_FLOOR, REAR_LEG, REAR_SLOT, REAR_Y, REG_L, REG_W, REG_X, REG_Z, SHELL_T, SMD_H, SMD_L, SMD_W, SOLDER_R, TAB_CY, TAB_CZ, TAB_R, TONGUE_H, TONGUE_Y, TONGUE_Z, TRACE_END, TRACE_H, TRACE_INNER, TRACE_W, TRACE_X, USB_BEVEL, USB_CAVITY, USB_H, USB_HALF, USB_INNER_R, USB_L, USB_OUTER_R, USB_REAR, WEB_RECESS, WEB_Z

def _(connector_outer_fillets):
    model = scad.Part(part_id="model", body=connector_outer_fillets)
    return (model,)

# helper functions
def block(x0, x1, y0, y1, z0, z1):
    return scad.make_box_rsolid(width=x1-x0, height=y1-y0, depth=z1-z0, bottom_face_center=((x0+x1)/2, (y0+y1)/2, z0))

def polygon_face(name, points, origin, x_axis, y_axis):
    """Dimension a closed profile by coordinate groups and axis relations."""
    _s = scad.make_sketch_rsketch(name=name, plane={"origin": origin, "x_axis": x_axis, "y_axis": y_axis})
    _n = len(points)
    _groups = [list(range(_n)), list(range(_n))]
    for _i, (_u, _v) in enumerate(points):
        _s = scad.add_point_rsketch(sketch=_s, point_id=f"p{_i}", x=_u, y=_v)
    for _i in range(_n):
        _j = (_i + 1) % _n
        _s = scad.add_line_rsketch(sketch=_s, entity_id=f"e{_i}", start=f"p{_i}", end=f"p{_j}")
        _axis = None
        if abs(float(points[_i][0] - points[_j][0])) < 1e-8:
            _s = scad.constrain_vertical_rsketch(sketch=_s, line=f"e{_i}")
            _axis = 0
        elif abs(float(points[_i][1] - points[_j][1])) < 1e-8:
            _s = scad.constrain_horizontal_rsketch(sketch=_s, line=f"e{_i}")
            _axis = 1
        if _axis is not None:
            _a, _b = _groups[_axis][_i], _groups[_axis][_j]
            _groups[_axis] = [_a if _g == _b else _g for _g in _groups[_axis]]
    _s = scad.constrain_fix_rsketch(sketch=_s, target="p0")
    for _axis in range(2):
        _seen = {_groups[_axis][0]}
        for _i in range(1, _n):
            _g = _groups[_axis][_i]
            if _g not in _seen:
                _value = points[_i][_axis] - points[0][_axis]
                if _axis == 0:
                    _s = scad.constrain_distance_x_rsketch(sketch=_s, a="p0", b=f"p{_i}", value=_value)
                else:
                    _s = scad.constrain_distance_y_rsketch(sketch=_s, a="p0", b=f"p{_i}", value=_value)
                _seen.add(_g)
    return scad.make_face_from_sketch_rface(sketch=_s, profile="e0", require_fully_constrained=True)
```

Operations, applied in order: `step_1` takes `before`, each step takes the previous step's result, and `step_3` returns `after`.
```python
def step_1(BOARD_L, BOARD_T, SHELL_T, USB_BEVEL, USB_CAVITY, USB_H, USB_HALF, before):
    _b = USB_HALF - USB_BEVEL - SHELL_T * (math.sqrt(2) - 1)
    _y = BOARD_T + USB_BEVEL + SHELL_T * (math.sqrt(2) - 1)
    _p = [(BOARD_T + SHELL_T, -_b), (_y, -USB_HALF + SHELL_T), (BOARD_T + USB_H - SHELL_T, -USB_HALF + SHELL_T), (BOARD_T + USB_H - SHELL_T, USB_HALF - SHELL_T), (_y, USB_HALF - SHELL_T), (BOARD_T + SHELL_T, _b)]
    _f = polygon_face(name='connector_cavity', points=_p, origin=(-BOARD_L / 2 - 1, 0, 0), x_axis=(0, 1, 0), y_axis=(0, 0, 1))
    _tool = scad.extrude_rsolid(profile=_f, direction=(1, 0, 0), distance=USB_CAVITY + 1)
    s1 = scad.cut_rsolid(before, _tool)
    return (s1,)

def step_2(BOARD_L, TONGUE_H, TONGUE_Y, TONGUE_Z, USB_CAVITY, s1):
    _tool = block(x0=-BOARD_L / 2 + 0.75, x1=-BOARD_L / 2 + USB_CAVITY, y0=TONGUE_Y, y1=TONGUE_Y + TONGUE_H, z0=-TONGUE_Z, z1=TONGUE_Z)
    s2 = scad.union_rsolid(s1, _tool)
    return (s2,)

def step_3(BOARD_L, BOARD_T, REAR_FLOOR, REAR_SLOT, REAR_Y, SHELL_T, USB_BEVEL, USB_H, USB_HALF, USB_L, USB_REAR, s2):
    _rear = -BOARD_L / 2 + USB_L - USB_REAR
    _b = USB_HALF - USB_BEVEL - SHELL_T * (math.sqrt(2) - 1)
    _y = BOARD_T + USB_BEVEL + SHELL_T * (math.sqrt(2) - 1)
    _tools = []
    for _sign in (-1, 1):
        _p = [(BOARD_T, USB_HALF - 2), (BOARD_T + 1, USB_HALF - 2), (REAR_Y, 1), (BOARD_T + USB_H - USB_REAR, 1), (BOARD_T + USB_H - USB_REAR, REAR_SLOT), (BOARD_T + USB_H - SHELL_T, REAR_SLOT), (BOARD_T + USB_H - SHELL_T, USB_HALF - SHELL_T), (_y, USB_HALF - SHELL_T), (BOARD_T + SHELL_T, _b), (BOARD_T, _b)]
        _p = [(_u, _sign * _v) for _u, _v in _p]
        _f = polygon_face(name=f'rear_window_{_sign}', points=_p, origin=(_rear, 0, 0), x_axis=(0, 1, 0), y_axis=(0, 0, 1))
        _tools.append(scad.extrude_rsolid(profile=_f, direction=(1, 0, 0), distance=USB_REAR + 1))
        _tools.append(block(x0=_rear - 0.75, x1=_rear + USB_REAR + 1, y0=BOARD_T + USB_H - USB_REAR, y1=BOARD_T + USB_H + 1, z0=min(_sign * 1, _sign * REAR_SLOT), z1=max(_sign * 1, _sign * REAR_SLOT)))
    _tools.append(block(x0=_rear, x1=_rear + USB_REAR + 1, y0=BOARD_T, y1=REAR_FLOOR, z0=-1.5, z1=1.5))
    _tools.append(block(x0=_rear, x1=_rear + USB_REAR + 1, y0=REAR_Y, y1=BOARD_T + USB_H + 1, z0=-0.5, z1=0.5))
    _tools.append(scad.make_cylinder_rsolid(radius=0.5, height=USB_REAR + 1, bottom_face_center=(_rear, REAR_Y, 0), axis=(1, 0, 0)))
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
