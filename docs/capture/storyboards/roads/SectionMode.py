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
import roads_modes_scenes
for module in (docs_capture.ue, docs_capture.runner, docs_capture.scenes, docs_capture.cameras, docs_capture.metaroad,
               docs_capture.callouts, roads_scenes, roads_modes_scenes):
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
# Where the pointer rests in a video: drawn there, it must cover neither the road nor the key overlay at the
# viewport's bottom right.
VIDEO_REST = r.ViewportFrac(0.75, 0.9)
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


# -- the video: the right side split at the middle, a lane added to the right of the new section -------------------------
# The same road, whole. Section mode, the road selected; the outer right driving lane clicked at the road's middle,
# right-click > Split Right section; the outer right driving lane of the new section clicked, right-click > Add Lane to
# Right: the new lane opens from zero.

V = {"scene": None}
VIDEO_SPLIT_S_CM = 2000.0
VIDEO_SECOND_CLICK_S_CM = 3000.0
# The outer right driving lane, at its middle across (two driving lanes of 3.5 m right of the reference line).
OUTER_RIGHT_LANE_CM = 1.5 * roads_scenes.LANE_WIDTH_CM
SPLIT_RIGHT_ITEM = "Split Right section"
ADD_LANE_RIGHT_ITEM = "Add Lane to Right"
# The camera's centre this far south of the road's line (cm): the road stands high in the view, so the menus that open
# under the pointer on the right lanes stay inside the viewport.
VIDEO_CENTRE_SOUTH_CM = 1250.0
VIDEO_FRAME_CM = 4400.0
GLIDE_FRAMES = 12
MENU_FRAMES = 8
END_FRAMES = 20


def video_scene():
    docs_capture.scenes.new_stage()
    V["scene"] = roads_scenes.finish(roads_modes_scenes.straight_road())


def on_video_road(s_cm, right_cm):
    def at(rn):
        return r.World(roads_scenes.station(V["scene"].road("road"), s_cm, right_cm))
    return at


def lane_command(s_cm, label):
    """The outer right lane clicked at a station, right-clicked there, and the menu's item `label` chosen."""
    return [
        r.click(on_video_road(s_cm, OUTER_RIGHT_LANE_CM), frames=GLIDE_FRAMES),
        r.wait(MENU_FRAMES),
        r.call(log_selection),
        r.click(on_video_road(s_cm, OUTER_RIGHT_LANE_CM), button="right", frames=MENU_FRAMES),
        r.wait(MENU_FRAMES),
        r.click(r.Text(label), frames=GLIDE_FRAMES),
        r.wait(MENU_FRAMES),
    ]


def split_add_lane():
    return [
        r.call(video_scene),
        r.camera(*cameras.top((0.0, VIDEO_CENTRE_SOUTH_CM, 0.0), VIDEO_FRAME_CM), settle=10),
        # A new level leaves the Meta Road mode: on again.
        *mr.enter(),
        *mr.view(mr.VIEW_SCHEMATIC),
        *mr.select_road(V, "road"),
        *mr.open_tile(mr.EDIT_PALETTE, SECTION_TILE),
        r.gizmo(False),
        r.jump(VIDEO_REST),
        r.wait(6),
        r.record("split-add-lane", "window"),
        r.wait(6),
        *lane_command(VIDEO_SPLIT_S_CM, SPLIT_RIGHT_ITEM),
        *lane_command(VIDEO_SECOND_CLICK_S_CM, ADD_LANE_RIGHT_ITEM),
        r.move(VIDEO_REST, frames=GLIDE_FRAMES),
        r.wait(END_FRAMES),
        r.stop(),
    ]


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
    *split_add_lane(),
], out_dir=OUT_DIR, name=NAME, deliver=[
    r.picture("overview", "img/roads/section-mode-overview.png", crop="panel+viewport"),
    r.video("split-add-lane", "img/roads/section-mode-split-add-lane.mp4", crop="panel+viewport"),
])
