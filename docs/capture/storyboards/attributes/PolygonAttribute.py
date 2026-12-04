"""The pictures of attributes/PolygonAttribute.md (shot list: docs/capture/shots/attributes/PolygonAttribute.json).

A straight road of one lane each side with its lane lines (solid lines on the centre line and the outer edges); the
right lane carries a Polygon attribute with two keys: a turn arrow and, further along, a give-way line (GiveWay_Slow:
the plugin ships no stop-line profile). Preview, top camera on the road's centre line between the stamps.
The video: the same road with its lane lines and no stamp; Edit > Attribute, the right lane clicked, then the Road
Polygon Profile ForwardTurnRight_Slow dragged from the Content Browser (docked again below the viewport) onto the lane and
released: a stamp lands where it is released. The window crop.

Run through capture.py (or in the editor: py "<this file>"); output: DOCS_CAPTURE_OUT, else docs/capture/out/<name>.
"""

import importlib
import os
import sys

CAPTURE_ROOT = os.environ.get("DOCS_CAPTURE_ROOT") or os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(CAPTURE_ROOT, "py"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import docs_capture.ue
import docs_capture.runner
import docs_capture.scenes
import docs_capture.cameras
import docs_capture.metaroad
for module in (docs_capture.ue, docs_capture.runner, docs_capture.scenes, docs_capture.cameras, docs_capture.metaroad):
    importlib.reload(module)   # Several boards run in one editor: each reloads the library.
import attribute_scenes
importlib.reload(attribute_scenes)
from attribute_scenes import attribute, driving, key, section, sidewalk
from docs_capture import cameras, scenes
from docs_capture import metaroad as mr
from docs_capture import runner as r

NAME = "PolygonAttribute"
OUT_DIR = r.default_out_dir(os.path.join(CAPTURE_ROOT, "out", NAME))
S = {"scene": None}

CM = 100.0
ARROWS = attribute_scenes.PROFILES + "Arrows/"
ARROW = attribute_scenes.asset(ARROWS, "TurnRight_Slow")
LINE = attribute_scenes.asset(ARROWS, "GiveWay_Slow")
ARROW_AT_M, LINE_AT_M = 20.0, 33.0
# The camera looks straight down at the road's centre line between the two stamps (the road's middle is at 20 m).
FOCUS_CM = ((ARROW_AT_M + LINE_AT_M) / 2.0 * CM - 20.0 * CM, 0.0, 0.0)
SUBJECT_WIDTH_CM = 1300.0


def build():
    scenes.new_stage()
    polygon = attribute(key(ARROW_AT_M, refs={"profile": ARROW}), key(LINE_AT_M, refs={"profile": LINE}))
    line = attribute_scenes.lane_line
    S["scene"] = attribute_scenes.straight_road(OUT_DIR, "polygon.mrn", [
        section([driving(Mark=line())], [driving(Polygon=polygon, Mark=line())], centre={"Mark": line()})])


# -- the video: a Road Polygon Profile dropped on a selected lane --------------------------------------------------------

# The Content Browser shows the tile of the name typed into its search first: no other arrow's name holds this one.
DROPPED = "ForwardTurnRight_Slow"
LANE_RIGHT_CM = attribute_scenes.LANE_WIDTH_M / 2.0 * CM
CLICK_AT_CM = 1000.0
DROP_AT_CM = 2500.0
TOP_MARGIN = 0.7
GLIDE_FRAMES = 10
DRAG_FRAMES = 40
END_FRAMES = 30
PLAIN = {"scene": None}


def lined_road():
    scenes.new_stage()
    line = attribute_scenes.lane_line
    PLAIN["scene"] = attribute_scenes.straight_road(OUT_DIR, "lined-road.mrn", [
        section([driving(Mark=line())], [driving(Mark=line())], centre={"Mark": line()})])


drag_drop = [
    r.call(lined_road),
    *mr.enter(),
    *mr.select_road(PLAIN, "road"),
    *mr.open_tile(mr.EDIT_PALETTE, attribute_scenes.ATTRIBUTE_TILE),
    *mr.view(mr.VIEW_SCHEMATIC),
    *attribute_scenes.show_in_content_browser(ARROWS + DROPPED),
    r.camera(cameras.top_of(PLAIN, margin=TOP_MARGIN), settle=10),
    r.gizmo(False),
    r.move(r.ViewportFrac(*attribute_scenes.POINTER_REST), frames=6),
    r.wait(10),
    r.record("drag-drop", "window"),
    r.wait(4),
    r.click(attribute_scenes.on_lane(PLAIN, "road", CLICK_AT_CM, LANE_RIGHT_CM), frames=GLIDE_FRAMES),
    r.wait(mr.SELECT_FRAMES),
    r.check(attribute_scenes.lanes_selected(PLAIN, "road", "R1"), "the click did not select the right lane"),
    *attribute_scenes.drag_asset(attribute_scenes.on_lane(PLAIN, "road", DROP_AT_CM, LANE_RIGHT_CM), DRAG_FRAMES),
    r.wait(END_FRAMES),
    r.stop(),
]


r.run([
    r.window(),
    r.call(build),
    *attribute_scenes.preview_still(S, "stamps", lambda: cameras.top(FOCUS_CM, SUBJECT_WIDTH_CM)),
    *drag_drop,
], out_dir=OUT_DIR, name=NAME, on_finish=[attribute_scenes.close_content_browser], deliver=[
    r.picture("stamps", "img/attributes/polygon-stamps.png", crop="viewport"),
    r.video("drag-drop", "img/attributes/polygon-drag-drop.mp4", crop="window"),
])
