"""The pictures of attributes/RoadMarkAttribute.md (shot list: docs/capture/shots/attributes/RoadMarkAttribute.json).

A straight two-lane road whose centre line's Mark is solid from 0 m and broken from 20 m, in Preview at the
three-quarter camera.

The video: the same road with no Mark; Edit > Section, the right inner lane clicked and the right outer lane
Ctrl+clicked, then the Mark Profile broked_150_3000_4500 dragged from the Content Browser (docked again below the
viewport) onto the right outer lane and released: the mode turns to Attribute with Mark chosen, a key at the start of
each lane. The window crop: the drag starts in the Content Browser, outside the mode panel and the viewport.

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
FOCUS_CM = (0.0, 0.0, 0.0)
SUBJECT_WIDTH_CM = 1500.0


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
DROP_AT_CM = 2000.0
TOP_MARGIN = 0.7
GLIDE_FRAMES = 10
DRAG_FRAMES = 40
END_FRAMES = 30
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
    r.camera(cameras.top_of(PLAIN, margin=TOP_MARGIN), settle=10),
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
    *attribute_scenes.drag_asset(DROPPED, attribute_scenes.on_lane(PLAIN, "road", DROP_AT_CM, OUTER_RIGHT_CM), DRAG_FRAMES),
    r.wait(END_FRAMES),
    r.stop(),
]


r.run([
    r.window(),
    r.call(build),
    *attribute_scenes.preview_still(S, "solid-to-broken", lambda: cameras.three_quarter(FOCUS_CM, SUBJECT_WIDTH_CM)),
    *drop_profile,
], out_dir=OUT_DIR, name=NAME, on_finish=[attribute_scenes.close_content_browser], deliver=[
    r.picture("solid-to-broken", "img/attributes/road-mark-attribute-solid-to-broken.png", crop="viewport"),
    r.video("drop-profile", "img/attributes/road-mark-attribute-drop-profile.mp4", crop="window"),
])
