# Identify a CAD operation

The code uses the SimpleCADAPI Python SDK (`scad`); `before` is the solid before this operation and the function returns the new solid `after`.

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
def face_sel(kind, normal=None, center=None, area=None):
    _p = [ql.prop("geom.type", "==", kind)]
    for _c, _v in zip("xyz", normal or ()):
        _p += [ql.prop(f"geom.normal.{_c}", ">", _v - 0.001), ql.prop(f"geom.normal.{_c}", "<", _v + 0.001)]
    for _c, (_lo, _hi) in (center or {}).items():
        _p += [ql.prop(f"geom.center.{_c}", ">", _lo), ql.prop(f"geom.center.{_c}", "<", _hi)]
    if area:
        _p += [ql.prop("geom.area", ">", area[0]), ql.prop("geom.area", "<", area[1])]
    return ql.faces().where(ql.and_(*_p))
```

Image 1 shows `before`, image 2 shows `after`. Each image shows the part in three panels: two opposite isometric views (left: camera at +X,-Y,+Z; middle: camera at -X,+Y,-Z; Z up) and an X-ray wireframe from the left view's direction (visible edges solid, hidden edges dashed). All images in this question share the same scale and framing.

Which operation turns `before` into `after`?

Option A:
```python
def step(BOARD_L, BOARD_W, CORNER_X, before):
    _edges = []
    for _sx in (-1, 1):
        for _sz in (-1, 1):
            _window = {'x': (_sx * BOARD_L / 2 - 0.01, _sx * BOARD_L / 2 + 0.01)}
            if _sx < 0:
                _window['z'] = (_sz * BOARD_W / 4 - 4, _sz * BOARD_W / 4 + 4)
            _a = face_sel(kind='PLANE', normal=(_sx, 0, 0), center=_window)
            _b = face_sel(kind='PLANE', normal=(0, 0, _sz), center={'z': (_sz * BOARD_W / 2 - 0.01, _sz * BOARD_W / 2 + 0.01)})
            _edges.extend(_a.shared_boundary(_b, to_kind='edge').exactly(1).resolve(before))
    after = scad.fillet_rsolid(solid=before, edges=_edges, radius=CORNER_X)
    return (after,)
```

Option B:
```python
def step(BOARD_L, BOARD_W, CORNER_X, CORNER_Z, before):
    _edges = []
    for _sx in (-1, 1):
        for _sz in (-1, 1):
            _window = {'x': (_sx * BOARD_L / 2 - 0.01, _sx * BOARD_L / 2 + 0.01)}
            if _sx < 0:
                _window['z'] = (_sz * BOARD_W / 4 - 4, _sz * BOARD_W / 4 + 4)
            _a = face_sel(kind='PLANE', normal=(_sx, 0, 0), center=_window)
            _b = face_sel(kind='PLANE', normal=(0, 0, _sz), center={'z': (_sz * BOARD_W / 2 - 0.01, _sz * BOARD_W / 2 + 0.01)})
            _edges.extend(_a.shared_boundary(_b, to_kind='edge').exactly(1).resolve(before))
    after = scad.chamfer_rsolid(solid=before, edges=_edges, distance=CORNER_X, angle=math.degrees(math.atan(CORNER_Z / CORNER_X)), reference_direction=(0, 0, 1))
    return (after,)
```

Option C:
```python
def step(BOARD_L, BOARD_W, CORNER_X, CORNER_Z, MODULE_T, before):
    _edges = []
    for _sx in (-1, 1):
        for _sz in (-1, 1):
            _window = {'x': (_sx * BOARD_L / 2 - 0.01, _sx * BOARD_L / 2 + 0.01)}
            if _sx < 0:
                _window['z'] = (_sz * BOARD_W / 4 - 4, _sz * BOARD_W / 4 + 4)
            _a = face_sel(kind='PLANE', normal=(_sx, 0, 0), center=_window)
            _b = face_sel(kind='PLANE', normal=(0, 0, _sz), center={'z': (_sz * BOARD_W / 2 - 0.01, _sz * BOARD_W / 2 + 0.01)})
            _edges.extend(_a.shared_boundary(_b, to_kind='edge').exactly(1).resolve(before))
    after = scad.chamfer_rsolid(solid=before, edges=_edges, distance=MODULE_T, angle=math.degrees(math.atan(CORNER_Z / CORNER_X)), reference_direction=(0, 0, 1))
    return (after,)
```

Option D:
```python
def step(BOARD_L, BOARD_W, CORNER_X, CORNER_Z, before):
    _edges = []
    for _sx in (-1, 1):
        for _sz in (-1, 1):
            _window = {'x': (_sx * BOARD_L / 2 - 0.01, _sx * BOARD_L / 2 + 0.01)}
            if _sx < 0:
                _window['z'] = (_sz * BOARD_W / 4 - 4, _sz * BOARD_W / 4 + 4)
            _a = face_sel(kind='PLANE', normal=(_sx, 0, 0), center=_window)
            _b = face_sel(kind='PLANE', normal=(0, 0, _sz), center={'z': (_sz * BOARD_W / 2 - 0.01, _sz * BOARD_W / 2 + 0.01)})
            _edges.extend(_a.shared_boundary(_b, to_kind='edge').exactly(1).resolve(before))
    after = scad.chamfer_rsolid(solid=before, edges=_edges, distance=CORNER_X, angle=math.degrees(math.atan(CORNER_Z / CORNER_X)), reference_direction=(0, 0, -1))
    return (after,)
```

## Files

- Image 1: `/workspace/inputs/image1.png`
- Image 2: `/workspace/inputs/image2.png`

## Answer

Write a single letter (A, B, C or D) to `/workspace/answer.txt`.
