"""The pictures of editing/SectionMode.md (shot list: docs/capture/shots/roads/SectionMode.json).

A straight two-way road of 40 m, two driving lanes and a sidewalk each side, split into two sections at its middle
(Split Full Section, through the plugin's library); Edit > Section, the road selected and a lane of the second section
clicked, as a person does it. Top camera, schematic view, the mode panel and the viewport.
"""

import importlib
import os
import sys

import unreal

CAPTURE_ROOT = os.environ.get("DOCS_CAPTURE_ROOT") or os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(CAPTURE_ROOT, "py"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import docs_capture.ue
import docs_capture.runner
import docs_capture.scenes
import docs_capture.cameras
import docs_capture.metaroad
import docs_capture.callouts
import roads_scenes
for module in (docs_capture.ue, docs_capture.runner, docs_capture.scenes, docs_capture.cameras, docs_capture.metaroad,
               docs_capture.callouts, roads_scenes):
    importlib.reload(module)   # Several boards run in one editor: each reloads the library.
from docs_capture import cameras
from docs_capture import callouts as co
from docs_capture import metaroad as mr
from docs_capture import runner as r

NAME = "SectionMode"
OUT_DIR = r.default_out_dir(os.path.join(CAPTURE_ROOT, "out", NAME))
SECTION_TILE = "Section"
SPLIT_AT_CM = 2000.0
# The lane clicked: the first lane right of the reference line, in the second section, at its middle across.
LANE_CLICK_S_CM = 2900.0
LANE_CLICK_RIGHT_CM = roads_scenes.LANE_WIDTH_CM / 2.0
FRAME_MARGIN = 0.85
# The callouts' places on the road (station cm, cm right of the reference line): the first section's centre line, the
# handle at the second section's start, the selected lane, the line across the road where the lane was clicked.
CENTRE_LINE_AT = (1000.0, 0.0)
SECTION_START_AT = (SPLIT_AT_CM, 0.0)
SELECTED_LANE_AT = (3500.0, LANE_CLICK_RIGHT_CM)
CLICK_LINE_AT = (LANE_CLICK_S_CM, -1.5 * roads_scenes.LANE_WIDTH_CM)
REST = r.ViewportFrac(0.98, 0.97)
S = {"scene": None}


def build():
    docs_capture.scenes.new_stage()
    roads = roads_scenes.straight_road()
    roads_scenes.ed.done(roads_scenes.LIB.split_section(roads["road"], SPLIT_AT_CM), "split full section")
    S["scene"] = roads_scenes.finish(roads)


def lane_of_second_section(rn):
    return r.World(roads_scenes.station(S["scene"].road("road"), LANE_CLICK_S_CM, LANE_CLICK_RIGHT_CM))


def on_road(place):
    def at(rn):
        return r.World(roads_scenes.station(S["scene"].road("road"), *place))
    return at


def log_selection():
    unreal.log(f"[docs_capture] selection {mr.selection()}")


r.run([
    r.window(),
    r.call(build),
    *mr.enter(),
    r.camera(cameras.top_of(S, margin=FRAME_MARGIN), settle=10),
    *mr.view(mr.VIEW_SCHEMATIC),
    *mr.select_road(S, "road"),
    *mr.open_tile(mr.EDIT_PALETTE, SECTION_TILE),
    r.click(lane_of_second_section),
    r.wait(8),
    r.call(log_selection),
    r.jump(REST),
    r.wait(6),
    r.still("overview"),
    co.mark("overview",
            co.Callout(on_road(CENTRE_LINE_AT), side="above"),
            co.Callout(on_road(SECTION_START_AT), side="above"),
            co.Callout(on_road(SELECTED_LANE_AT), side="below"),
            co.Callout(on_road(CLICK_LINE_AT), side="right"),
            co.Callout(r.Text("S"), side="left"),
            co.Callout(r.Text("Lane 1", tab=mr.PANEL_TAB), side="right")),
], out_dir=OUT_DIR, name=NAME, deliver=[
    r.picture("overview", "img/roads/section-mode-overview.png", crop="panel+viewport"),
])
