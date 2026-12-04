"""The pictures of attributes/LoftingAttribute.md (shot list: docs/capture/shots/attributes/LoftingAttribute.json).

Three short straight roads side by side, each with one of the plugin's sample Lofting profiles on its centre
line: TunnelSample1, BridgeSample1, BridgeSample2; the roads raised 6 m so the decks clear the ground. Preview,
three-quarter camera.
The editor: BridgeSample1 opened in the Lofting Descriptor Editor, a window of its own; a click on the deck (the
widest curve) makes it the active curve, so the Selected Curve tab shows it. The window alone, four callouts.

Run through capture.py (or in the editor: py "<this file>"); output: DOCS_CAPTURE_OUT, else docs/capture/out/<name>.
"""

import importlib
import os
import sys

CAPTURE_ROOT = os.environ.get("DOCS_CAPTURE_ROOT") or os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(CAPTURE_ROOT, "py"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
# The asset editor steps the Profiles boards share (a window of its own opened, taken alone, closed).
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "profiles"))

import docs_capture.ue
import docs_capture.runner
import docs_capture.scenes
import docs_capture.cameras
import docs_capture.metaroad
import docs_capture.callouts
import profile_windows
for module in (docs_capture.ue, docs_capture.runner, docs_capture.scenes, docs_capture.cameras, docs_capture.metaroad,
               docs_capture.callouts, profile_windows):
    importlib.reload(module)   # Several boards run in one editor: each reloads the library.
import attribute_scenes
importlib.reload(attribute_scenes)
from attribute_scenes import attribute, driving, key, section, sidewalk
from docs_capture import callouts as co
from docs_capture import cameras, scenes
from docs_capture import runner as r
from docs_capture.ue import CaptureError
import profile_windows as pw

NAME = "LoftingAttribute"
OUT_DIR = r.default_out_dir(os.path.join(CAPTURE_ROOT, "out", NAME))
S = {"scene": None}

LOFTING = attribute_scenes.PROFILES + "Lofting/"
SAMPLES = ("TunnelSample1", "BridgeSample1", "BridgeSample2")
TYPES = [(name, ("RoadLaneAttributeLoftingValue", attribute_scenes.blueprint_class(LOFTING, name), "step")) for name in SAMPLES]
ROAD_LENGTH_M = 30.0
ROAD_SPACING_M = 22.0
# The roads stand this high above the ground, so a bridge deck's underside is not buried in it.
ROAD_HEIGHT_M = 6.0
CM = 100.0
FRAME_WIDTH_CM = 4800.0


def build():
    scenes.new_stage()
    roads = []
    for index, name in enumerate(SAMPLES):
        y = (1 - index) * ROAD_SPACING_M      # The first to the north, the last to the south.
        points = scenes.straight((-ROAD_LENGTH_M / 2.0, y), (ROAD_LENGTH_M / 2.0, y))
        for point in points:
            point["p"][2] = ROAD_HEIGHT_M
        roads.append((name, attribute_scenes.ROADS_ACTOR + name, points,
                      [section([driving()], [driving()], centre={name: attribute(key(0))})]))
    S["scene"] = attribute_scenes.import_roads(roads, os.path.join(OUT_DIR, "lofting.mrn"), TYPES)


# -- the Lofting Descriptor Editor --------------------------------------------------------------------------------------

EDITED = "BridgeSample1"
OPENED_STILL = "opened"
EDITOR_STILL = "editor"
# A point surely on the canvas, as a fraction of the editor's window: the canvas takes the left 80 % below the toolbar.
CANVAS_PROBE = (0.4, 0.6)
CANVAS_TYPES = ("SLoftingDescriptorCanvas", "SCurve2DCanvas")
# The canvas frames every curve's box grown by this much (its Fit view, made when the editor opens).
FIT_GROWTH = 1.3
# Interior points are searched for on a grid of this many steps across the deck's box.
GRID_STEPS = 24
# The callout on the canvas sits this far (window pixels) in from its top left corner.
CANVAS_CALLOUT_INSET_PX = 40.0
editor = pw.AssetEditor(LOFTING + EDITED)
CANVAS = {}


def _items():
    import unreal
    descriptor = unreal.get_default_object(unreal.load_class(None, attribute_scenes.blueprint_class(LOFTING, EDITED)))
    items = []
    for item in descriptor.get_editor_property("items"):
        curve = item.get_editor_property("curve")
        points = [(p.get_editor_property("out_val").x, p.get_editor_property("out_val").y)
                  for p in curve.get_editor_property("points")]
        items.append((points, curve.get_editor_property("is_looped")))
    if not items:
        raise CaptureError(f"{EDITED} holds no cross-section item")
    unreal.log(f"[docs_capture] {EDITED}'s items: {items}")
    return items


def _inside(point, polygon):
    x, y = point
    inside = False
    for (x0, y0), (x1, y1) in zip(polygon, polygon[1:] + polygon[:1]):
        if (y0 > y) != (y1 > y) and x < x0 + (y - y0) * (x1 - x0) / (y1 - y0):
            inside = not inside
    return inside


def _deck_point(points, looped):
    """A point of the deck to click: inside its fill when it is closed (nearest its box's centre), else the middle of its
    longest segment (on its line)."""
    if not looped:
        a, b = max(zip(points, points[1:]), key=lambda ab: (ab[1][0] - ab[0][0]) ** 2 + (ab[1][1] - ab[0][1]) ** 2)
        return ((a[0] + b[0]) / 2.0, (a[1] + b[1]) / 2.0)
    xs, ys = [p[0] for p in points], [p[1] for p in points]
    centre = ((min(xs) + max(xs)) / 2.0, (min(ys) + max(ys)) / 2.0)
    grid = [(min(xs) + (max(xs) - min(xs)) * i / GRID_STEPS, min(ys) + (max(ys) - min(ys)) * j / GRID_STEPS)
            for i in range(1, GRID_STEPS) for j in range(1, GRID_STEPS)]
    inside = [p for p in grid if _inside(p, points)]
    if not inside:
        raise CaptureError(f"no point inside the deck's curve {points}")
    return min(inside, key=lambda p: (p[0] - centre[0]) ** 2 + (p[1] - centre[1]) ** 2)


def canvas_at(rn, x, y):
    """(x, y, w, h) of the curve canvas under a window pixel."""
    for line in rn.ed.describe_widgets_at(x, y).splitlines():
        found = pw._WIDGET_LINE.match(line.strip())
        if found and found.group(1) in CANVAS_TYPES:
            return tuple(float(v) for v in found.groups()[1:])
    raise CaptureError(f"no curve canvas at ({x:.0f}, {y:.0f}); the widgets there: {rn.ed.describe_widgets_at(x, y)}")


def close_editor():
    """The editor closed however the board ends: a window left open takes the next board's clicks."""
    import unreal
    unreal.get_editor_subsystem(unreal.AssetEditorSubsystem).close_all_editors_for_asset(editor.asset())


def deck(rn):
    """The window pixel of the deck on the canvas, by the canvas's Fit view of every item's points."""
    x, y, w, h = editor.rect(rn, OPENED_STILL)
    CANVAS["rect"] = canvas_at(rn, x + w * CANVAS_PROBE[0], y + h * CANVAS_PROBE[1])
    cx, cy, cw, ch = CANVAS["rect"]
    items = _items()
    every = [p for points, _ in items for p in points]
    xs, ys = [p[0] for p in every], [p[1] for p in every]
    offset = ((min(xs) + max(xs)) / 2.0, (min(ys) + max(ys)) / 2.0)
    scale = min(cw / ((max(xs) - min(xs)) * FIT_GROWTH), ch / ((max(ys) - min(ys)) * FIT_GROWTH))
    widest = max(items, key=lambda item: max(p[0] for p in item[0]) - min(p[0] for p in item[0]))
    px, py = _deck_point(*widest)
    return (cx + cw / 2.0 + (px - offset[0]) * scale, cy + ch / 2.0 - (py - offset[1]) * scale)


def canvas_corner(rn):
    cx, cy, _, _ = CANVAS["rect"]
    return (cx + CANVAS_CALLOUT_INSET_PX, cy + CANVAS_CALLOUT_INSET_PX)


lofting_editor = [
    editor.open(),
    *pw.editor_still(editor, OPENED_STILL),
    r.click(deck),
    r.wait(10),
    r.check(lambda: not r.text_visible("Select Curve")(), "the click on the deck made no curve active"),
    *pw.editor_still(editor, EDITOR_STILL),
    co.mark(EDITOR_STILL,
            co.Callout(canvas_corner, side="right"),
            co.Callout(r.Text("SVG"), side="below"),
            co.Callout(r.Text("Details"), side="left"),
            co.Callout(r.Text("Selected Curve"), side="left")),
    editor.close(),
]


r.run([
    r.window(),
    r.call(build),
    *attribute_scenes.preview_still(S, "samples", lambda: cameras.three_quarter((0.0, 0.0, ROAD_HEIGHT_M * CM), FRAME_WIDTH_CM)),
    *lofting_editor,
], out_dir=OUT_DIR, name=NAME, on_finish=[close_editor], deliver=[
    r.picture("samples", "img/attributes/lofting-samples.png", crop="viewport"),
    r.picture(EDITOR_STILL, "img/attributes/lofting-editor.png", crop="dialog"),
])
