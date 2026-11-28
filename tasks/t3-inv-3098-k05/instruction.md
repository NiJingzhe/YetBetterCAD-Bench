# Identify a CAD operation

The code uses the SimpleCADAPI Python SDK (`scad`); `before` is the solid before this operation and the function returns the new solid `after`.

Parameters:
```python
def _():
    # ---- params ----
    WIDTH = scad.var("width", 109.5, unit="mm", comment="Overall enclosure width")
    LENGTH = scad.var("length", 138.5, unit="mm", comment="Overall enclosure length")
    HEIGHT = scad.var("height", 59.0, unit="mm", comment="Open rim elevation")
    FLOOR = scad.var("floor", 1.0, unit="mm", comment="Floor thickness")
    SIDE_WALL = scad.var("side_wall", 1.0, unit="mm", comment="Wall thickness in the width direction")
    END_WALL = scad.var("end_wall", 1.5, unit="mm", comment="Wall thickness in the length direction")
    VENT_WIDTH = scad.var("vent_width", 10.0, unit="mm", comment="Common arched vent width")
    VENT_PITCH = scad.var("vent_pitch", 20.0, unit="mm", comment="Common wall vent pitch")
    VENT_BOTTOM = scad.var("vent_bottom", 13.0, unit="mm", comment="Wall vent sill elevation")
    VENT_ARCH = scad.var("vent_arch", 49.0, unit="mm", comment="Wall vent arch centre elevation")
    SIDE_FIRST = scad.var("side_first", 54.25, unit="mm", comment="First side vent centre measured from the length datum")
    SLOT_WIDTH = scad.var("slot_width", 5.0, unit="mm", comment="Floor drainage slot width")
    SLOT_LENGTH = scad.var("slot_length", 119.5, unit="mm", comment="Floor drainage slot length")
    SLOT_PITCH = scad.var("slot_pitch", 15.0, unit="mm", comment="Floor drainage slot pitch")
    EDGE_RADIUS = scad.var("edge_radius", 3.0, unit="mm", comment="Inside and outside bottom and vertical corner radius")
    PAD_RADIUS = scad.var("pad_radius", 10.0, unit="mm", comment="Circular corner pad radius")
    PAD_THICKNESS = scad.var("pad_thickness", 0.4, unit="mm", comment="Thin corner pad thickness")
    TAB_WIDTH = scad.var("tab_width", 30.0, unit="mm", comment="Rear tab overall width")
    TAB_REACH = scad.var("tab_reach", 15.0, unit="mm", comment="Rear tab projection beyond the back wall")
    TAB_TIP = scad.var("tab_tip", 2.0, unit="mm", comment="Vertical tab tip thickness above its diagonal")
    TAB_WEB = scad.var("tab_web", 2.0, unit="mm", comment="Normal thickness of the diagonal tab web")
    TAB_SIDE = scad.var("tab_side", 2.5, unit="mm", comment="Tab cheeks on either side of its triangular opening")
    return EDGE_RADIUS, END_WALL, FLOOR, HEIGHT, LENGTH, PAD_RADIUS, PAD_THICKNESS, SIDE_FIRST, SIDE_WALL, SLOT_LENGTH, SLOT_PITCH, SLOT_WIDTH, TAB_REACH, TAB_SIDE, TAB_TIP, TAB_WEB, TAB_WIDTH, VENT_ARCH, VENT_BOTTOM, VENT_PITCH, VENT_WIDTH, WIDTH

def _(corner_pads):
    model = scad.Part(part_id="model", body=corner_pads)
    return (model,)

# helper functions
def arched_vent_face(name, plane, width, bottom, arch):
    """A semicircular arch tangent to equal-height vertical sides."""
    _s = scad.make_sketch_rsketch(name=name, plane=plane)
    for _pid, _u, _v in (("p0", -width / 2, bottom), ("p1", width / 2, bottom), ("p2", width / 2, arch), ("p3", -width / 2, arch), ("c", 0.0, arch)):
        _s = scad.add_point_rsketch(sketch=_s, point_id=_pid, x=_u, y=_v)
    _s = scad.add_line_rsketch(sketch=_s, entity_id="sill", start="p0", end="p1")
    _s = scad.add_line_rsketch(sketch=_s, entity_id="right", start="p1", end="p2")
    _s = scad.add_arc_rsketch(sketch=_s, entity_id="arch", start="p2", end="p3", center="c")
    _s = scad.add_line_rsketch(sketch=_s, entity_id="left", start="p3", end="p0")
    _s = scad.constrain_fix_rsketch(sketch=_s, target="p0")
    _s = scad.constrain_horizontal_rsketch(sketch=_s, line="sill")
    _s = scad.constrain_vertical_rsketch(sketch=_s, line="left")
    _s = scad.constrain_vertical_rsketch(sketch=_s, line="right")
    _s = scad.constrain_tangent_rsketch(sketch=_s, a="arch", b="right", at_a="start")
    _s = scad.constrain_tangent_rsketch(sketch=_s, a="arch", b="left", at_a="end")
    _s = scad.constrain_radius_rsketch(sketch=_s, circle="arch", value=width / 2)
    _s = scad.constrain_length_rsketch(sketch=_s, line="right", value=arch - bottom)
    return scad.make_face_from_sketch_rface(sketch=_s, profile="sill", require_fully_constrained=True)
```

Image 1 shows `before`, image 2 shows `after`. Each image shows the part in four panels: two opposite isometric views (camera at +X,-Y,+Z, then at -X,+Y,-Z; Z up), an X-ray wireframe from the first view's direction (visible edges solid, hidden edges dashed), and a DETAIL panel that zooms on the orange box drawn in one of the views. All images in this question share the same scale, framing and zoom box.

Which operation turns `before` into `after`?

Option A:
```python
def step(SIDE_FIRST, SIDE_WALL, VENT_ARCH, VENT_BOTTOM, VENT_PITCH, VENT_WIDTH, WIDTH, before):
    after = before
    for _i in range(6):
        _plane = {'origin': (-WIDTH / 2 - SIDE_WALL, SIDE_FIRST - _i * VENT_PITCH, 0.0), 'x_axis': (0.0, 1.0, 0.0), 'y_axis': (0.0, 0.0, 1.0)}
        _face = arched_vent_face(name=f'side_vent_{_i}', plane=_plane, width=VENT_WIDTH, bottom=VENT_BOTTOM, arch=VENT_ARCH)
        _tool = scad.extrude_rsolid(profile=_face, direction=(-1.0, 0.0, 0.0), distance=WIDTH + 2 * SIDE_WALL)
        after = scad.cut_rsolid(after, _tool)
    return (after,)
```

Option B:
```python
def step(SIDE_FIRST, SIDE_WALL, VENT_ARCH, VENT_BOTTOM, VENT_PITCH, VENT_WIDTH, WIDTH, before):
    after = before
    for _i in range(6):
        _plane = {'origin': (-WIDTH / 2 - SIDE_WALL, SIDE_FIRST - _i * VENT_PITCH, 0.0), 'x_axis': (0.0, 1.0, 0.0), 'y_axis': (0.0, 0.0, 1.0)}
        _face = arched_vent_face(name=f'side_vent_{_i}', plane=_plane, width=VENT_WIDTH, bottom=VENT_BOTTOM, arch=VENT_ARCH)
        _tool = scad.extrude_rsolid(profile=_face, direction=(1.0, 0.0, 0.0), distance=WIDTH + 2 * SIDE_WALL)
        after = scad.union_rsolid(after, _tool)
    return (after,)
```

Option C:
```python
def step(SIDE_FIRST, SIDE_WALL, VENT_ARCH, VENT_BOTTOM, VENT_PITCH, VENT_WIDTH, WIDTH, before):
    after = before
    for _i in range(6):
        _plane = {'origin': (-WIDTH / 2 - SIDE_WALL, SIDE_FIRST - _i * VENT_PITCH, 0.0), 'x_axis': (0.0, 1.0, 0.0), 'y_axis': (0.0, 0.0, 1.0)}
        _face = arched_vent_face(name=f'side_vent_{_i}', plane=_plane, width=VENT_WIDTH, bottom=VENT_BOTTOM, arch=VENT_ARCH)
        _tool = scad.extrude_rsolid(profile=_face, direction=(1.0, 0.0, 0.0), distance=WIDTH + 2 * SIDE_WALL)
        after = scad.cut_rsolid(after, _tool)
    return (after,)
```

Option D:
```python
def step(SIDE_WALL, TAB_WIDTH, VENT_ARCH, VENT_BOTTOM, VENT_PITCH, VENT_WIDTH, WIDTH, before):
    after = before
    for _i in range(6):
        _plane = {'origin': (-WIDTH / 2 - SIDE_WALL, TAB_WIDTH - _i * VENT_PITCH, 0.0), 'x_axis': (0.0, 1.0, 0.0), 'y_axis': (0.0, 0.0, 1.0)}
        _face = arched_vent_face(name=f'side_vent_{_i}', plane=_plane, width=VENT_WIDTH, bottom=VENT_BOTTOM, arch=VENT_ARCH)
        _tool = scad.extrude_rsolid(profile=_face, direction=(1.0, 0.0, 0.0), distance=WIDTH + 2 * SIDE_WALL)
        after = scad.cut_rsolid(after, _tool)
    return (after,)
```

## Files

- Image 1: `/workspace/inputs/image1.png`
- Image 2: `/workspace/inputs/image2.png`

## Answer

Write a single letter (A, B, C or D) to `/workspace/answer.txt`.
