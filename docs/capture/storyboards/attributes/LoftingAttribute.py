"""The pictures of attributes/LoftingAttribute.md (shot list: docs/capture/shots/attributes/LoftingAttribute.json).

Two short straight roads side by side with their lane markings, each with a copy of one of the plugin's sample
Lofting profiles on its centre line: TunnelSample1 and BridgeSample1; the roads raised 6 m so the deck clears the ground.
BridgeSample2 is left out: its cross-section is an open shell under the deck whose faces look down, so a camera above
the horizon (the stage has no sky) sees only the road over it. The samples draw with a debug material, so the copies, made in memory by the board (attribute_scenes, never
saved), keep each sample's cross-section and draw it in the engine's plain material. Preview, a low camera looking along
the roads at their west ends, where the tunnel's arch and the decks' cross-sections show.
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
SAMPLES = ("TunnelSample1", "BridgeSample1")
# The samples draw with the plugin's UV debug material: the picture builds copies of them made in memory (their
# cross-sections, every item in the engine's plain material in a concrete grey), by these names.
COPIES = {"TunnelSample1": "DocsCaptureTunnel", "BridgeSample1": "DocsCaptureBridge1"}
CONCRETE = "DocsCaptureConcrete"
CONCRETE_COLOR = (0.14, 0.135, 0.13)
ROAD_LENGTH_M = 30.0
ROAD_SPACING_M = 10.0
# The roads stand this high above the ground, so a bridge deck's underside is not buried in it.
ROAD_HEIGHT_M = 6.0
CM = 100.0
# The camera looks along the roads at their west ends, where each profile's cross-section shows, a little from the side.
FRAME_WIDTH_CM = 1550.0
# The camera aims this far above the road, so the tunnel's top and the deck's beams both stay inside the frame.
FOCUS_ABOVE_ROAD_CM = 80.0
FOCUS_INTO_ROADS_CM = 400.0
ALONG_ROADS_YAW = -20.0


def build():
    scenes.new_stage()
    S["concrete"] = attribute_scenes.plain_material(CONCRETE, CONCRETE_COLOR)
    types = [attribute_scenes.lofting_copy(COPIES[name], attribute_scenes.blueprint_class(LOFTING, name), S["concrete"])
             for name in SAMPLES]
    roads = []
    for index, name in enumerate(SAMPLES):
        y = -index * ROAD_SPACING_M      # The first to the north, the next to the south of it.
        points = scenes.straight((-ROAD_LENGTH_M / 2.0, y), (ROAD_LENGTH_M / 2.0, y))
        for point in points:
            point["p"][2] = ROAD_HEIGHT_M
        roads.append((name, attribute_scenes.ROADS_ACTOR + name, points,
                      [section([driving()], [driving()], centre={COPIES[name]: attribute(key(0))})]))
    S["scene"] = attribute_scenes.import_roads(roads, os.path.join(OUT_DIR, "lofting.mrn"), types)
    for name, _, _, given in roads:
        attribute_scenes.mark_as_profile(S["scene"].road(name), given)


def placed():
    attribute_scenes.count_placed("lofted meshes", materials=[S["concrete"]])


# -- the Lofting Descriptor Editor --------------------------------------------------------------------------------------

EDITED = "BridgeSample1"
OPENED_STILL = "opened"
EDITOR_STILL = "editor"
# A point surely on the canvas, as a fraction of the editor's window: the canvas takes the left 80 % below the toolbar.
CANVAS_PROBE = (0.4, 0.6)
CANVAS_TYPES = ("SLoftingDescriptorCanvas", "SCurve2DCanvas")
# The canvas frames every curve's box grown by this much (its Fit view, made when the editor opens).
FIT_GROWTH = 1.3
# The deck is clicked this far along its longest segment: clear of its points and of the canvas' axes.
LINE_CLICK_ALONG = 0.3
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


def _deck_point(points, looped):
    """A point on the deck's line to click, LINE_CLICK_ALONG of the way along its longest segment: the Lofting canvas
    fills no curve, so a curve is made active by a click on its line, away from its points and from the axes."""
    segments = list(zip(points, points[1:] + (points[:1] if looped else [])))
    a, b = max(segments, key=lambda ab: (ab[1][0] - ab[0][0]) ** 2 + (ab[1][1] - ab[0][1]) ** 2)
    return (a[0] + (b[0] - a[0]) * LINE_CLICK_ALONG, a[1] + (b[1] - a[1]) * LINE_CLICK_ALONG)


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
    *attribute_scenes.preview_still(S, "samples", attribute_scenes.low_view(
        (-ROAD_LENGTH_M / 2.0 * CM + FOCUS_INTO_ROADS_CM, ROAD_SPACING_M / 2.0 * CM, ROAD_HEIGHT_M * CM + FOCUS_ABOVE_ROAD_CM),
        FRAME_WIDTH_CM,
        yaw=ALONG_ROADS_YAW),
                                    checks=[r.call(placed)]),
    *lofting_editor,
], out_dir=OUT_DIR, name=NAME, on_finish=[close_editor], deliver=[
    r.picture("samples", "img/attributes/lofting-samples.png", crop="viewport"),
    r.picture(EDITOR_STILL, "img/attributes/lofting-editor.png", crop="dialog"),
])
