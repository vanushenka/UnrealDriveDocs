"""The pictures of attributes/RoadMarkAttribute.md (shot list: docs/capture/shots/attributes/RoadMarkAttribute.json).

A straight two-lane road whose centre line's Mark is solid from 0 m and broken from 20 m, in Preview at the
three-quarter camera.

The video: the same road with no Mark; Edit > Section, the right inner lane clicked and the right outer lane
Ctrl+clicked, then the Mark Profile broked_150_3000_4500 dragged from the Content Browser (docked again below the
viewport) onto the right outer lane and released: the mode turns to Attribute with Mark chosen, a key at the start of
each lane. The mode draws a key's square only on the selected lane, and the drop leaves the outer lane selected: its
square shows first, then the inner lane is clicked and its square shows at its start. The window crop: the drag starts
in the Content Browser, outside the mode panel and the viewport.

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

NAME = "RoadMarkAttribute"
OUT_DIR = r.default_out_dir(os.path.join(CAPTURE_ROOT, "out", NAME))
S = {"scene": None}


# The camera looks at the centre line where it turns broken (20 m along the road: its middle).
# Low and close, along the road and turned a little toward its right side, at the key: the solid line runs in from
# the frame's foot, the change stands mid-frame, the dashes beyond it.
FOCUS_CM = (0.0, 0.0, 0.0)
SUBJECT_WIDTH_CM = 900.0
ALONG_ROAD_YAW = -20.0


def build():
    scenes.new_stage()
    mark = attribute(key(0, refs={"profile": attribute_scenes.asset(attribute_scenes.MARKS, "solid_150")}),
                     key(20, refs={"profile": attribute_scenes.asset(attribute_scenes.MARKS, "broked_150_3000_4500")}))
    S["scene"] = attribute_scenes.straight_road(OUT_DIR, "road-mark.mrn", [
        section([driving(), driving()], [driving(), driving()], centre={"Mark": mark})])


# -- the video: a Mark Profile dropped on two selected lanes -------------------------------------------------------------

CM = 100.0
DROPPED = "broked_150_3000_4500"
SECTION_TILE = "Section"
# The right lanes' middles: half a lane and a lane and a half right of the reference line.
INNER_RIGHT_CM = 0.5 * attribute_scenes.LANE_WIDTH_M * CM
OUTER_RIGHT_CM = 1.5 * attribute_scenes.LANE_WIDTH_M * CM
CLICK_AT_CM = 1000.0
DROP_AT_CM = 1400.0
# The top camera close on the right lanes' first 25 m, where the new Mark keys stand at the lanes' start, so their
# squares and the dashes read: centred across on the line between the two right lanes, so they fill the short viewport
# over the Content Browser from the centre line down, the road's start near the viewport's left edge.
VIDEO_CENTER_CM = (-900.0, 1.0 * attribute_scenes.LANE_WIDTH_M * CM, 0.0)
VIDEO_WIDTH_CM = 1600.0
# How long the outer lane's new key shows before the inner lane is clicked.
OUTER_KEY_FRAMES = 20
# After the drop the panel shows the Attribute sub-mode with Mark chosen; its tree, three rows high over the Content
# Browser, is scrolled one notch down from its column header so the Mark row shows.
TREE_HEADER = "Type"
TREE_BELOW_HEADER_PX = 30.0
TREE_SCROLL_NOTCHES = -1


def attribute_tree(rn):
    x, y = r.Text(TREE_HEADER, tab=mr.PANEL_TAB).resolve(rn)
    return (x, y + TREE_BELOW_HEADER_PX)
GLIDE_FRAMES = 10
DRAG_FRAMES = 36
END_FRAMES = 18
PLAIN = {"scene": None}


def plain_road():
    scenes.new_stage()
    PLAIN["scene"] = attribute_scenes.straight_road(OUT_DIR, "plain-road.mrn", [
        section([driving(), driving()], [driving(), driving()])])


drop_profile = [
    r.call(plain_road),
    *mr.enter(),
    *mr.select_road(PLAIN, "road"),
    *mr.open_tile(mr.EDIT_PALETTE, SECTION_TILE),
    *mr.view(mr.VIEW_SCHEMATIC),
    *attribute_scenes.show_in_content_browser(attribute_scenes.MARKS + DROPPED),
    r.camera(*cameras.top(VIDEO_CENTER_CM, VIDEO_WIDTH_CM), settle=10),
    r.gizmo(False),
    r.move(r.ViewportFrac(*attribute_scenes.POINTER_REST), frames=6),
    r.wait(10),
    r.record("drop-profile", "window"),
    r.wait(4),
    r.click(attribute_scenes.on_lane(PLAIN, "road", CLICK_AT_CM, INNER_RIGHT_CM), frames=GLIDE_FRAMES),
    r.wait(mr.SELECT_FRAMES),
    r.focus_viewport(),
    r.key_down("LeftControl"),
    r.click(attribute_scenes.on_lane(PLAIN, "road", CLICK_AT_CM, OUTER_RIGHT_CM), frames=GLIDE_FRAMES),
    r.key_up("LeftControl"),
    r.wait(mr.SELECT_FRAMES),
    r.check(attribute_scenes.lanes_selected(PLAIN, "road", "R1", "R2"),"the right inner and outer lanes are not the selection"),
    *attribute_scenes.drag_asset(attribute_scenes.on_lane(PLAIN, "road", DROP_AT_CM, OUTER_RIGHT_CM), DRAG_FRAMES),
    r.wait(mr.SELECT_FRAMES),
    r.wait(OUTER_KEY_FRAMES),
    r.click(attribute_scenes.on_lane(PLAIN, "road", CLICK_AT_CM, INNER_RIGHT_CM), frames=GLIDE_FRAMES),
    r.wait(mr.SELECT_FRAMES),
    r.wheel(TREE_SCROLL_NOTCHES, attribute_tree),
    r.wait(END_FRAMES),
    r.stop(),
]


r.run([
    r.window(),
    r.call(build),
    *attribute_scenes.preview_still(S, "solid-to-broken", attribute_scenes.low_view(FOCUS_CM, SUBJECT_WIDTH_CM,
                                                                                   yaw=ALONG_ROAD_YAW)),
    *drop_profile,
], out_dir=OUT_DIR, name=NAME, on_finish=[attribute_scenes.close_content_browser], deliver=[
    r.picture("solid-to-broken", "img/attributes/road-mark-attribute-solid-to-broken.png", crop="viewport"),
    r.video("drop-profile", "img/attributes/road-mark-attribute-drop-profile.mp4", crop="window"),
])
