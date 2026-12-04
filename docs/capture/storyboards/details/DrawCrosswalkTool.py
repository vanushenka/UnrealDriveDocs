"""The pictures of create-tools/DrawCrosswalkTool.md (shot list: docs/capture/shots/details/DrawCrosswalkTool.json).

A straight road with sidewalks, clicked (its actor selected); Create > Crosswalk, then a press on one sidewalk and a drag across the
road to the other. Top camera, Schematic, the mode panel and the viewport.

Run through capture.py (or in the editor: py "<this file>"); output: DOCS_CAPTURE_OUT, else docs/capture/out/<name>.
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
import details_scenes
for module in (docs_capture.ue, docs_capture.runner, docs_capture.scenes, docs_capture.cameras, docs_capture.metaroad,
               details_scenes):
    importlib.reload(module)   # Several boards run in one editor: each reloads the library.
from docs_capture import cameras, scenes
from docs_capture import metaroad as mr
from docs_capture import runner as r
import details_scenes as ds

NAME = "DrawCrosswalkTool"
OUT_DIR = r.default_out_dir(os.path.join(CAPTURE_ROOT, "out", NAME))
S = {"scene": None}

CREATE_PALETTE = "Create"
CROSSWALK_TILE = "Crosswalk"
# The view: the road's 11 m of lanes and sidewalks fill about two thirds of the viewport's height (the camera frames
# its subject width at 60 % of the viewport's width).
VIEW_WIDTH_M = 16.0
ROAD_HALF_M = 20.0
# The drag: across the road at x = 4 m, from the south sidewalk's outer part to the north one's.
CROSS_X_M = 4.0
CROSS_FROM_Y_M = -(ds.LANE_M + ds.WALK_M) + 0.5
CROSS_TO_Y_M = (ds.LANE_M + ds.WALK_M) - 0.5
DRAG_FRAMES = 50


def build():
    scenes.new_stage()
    S["scene"] = ds.straight_road(ROAD_HALF_M)


def crosswalks():
    return len(ds.home(S, "main").get_components_by_class(unreal.CrosswalkComponent))


r.run([
    r.window(),
    r.call(build),
    *mr.enter(),
    r.gizmo(False),            # the road actor stands at the origin, in the middle of the frame
    r.camera(lambda: cameras.top(ds.at(0.0, 0.0), VIEW_WIDTH_M * ds.CM), settle=10),
    *mr.view(mr.VIEW_SCHEMATIC),
    *ds.select_road(S, "main"),   # clicked: its actor is the tool's, and the road keeps its zone colours
    r.click(r.Text(CREATE_PALETTE, tab=mr.PANEL_TAB)),
    r.wait(mr.SELECT_FRAMES),
    r.move(r.ViewportFrac(0.5, 0.9), frames=4),
    r.record("crosswalk-drag", "window"),
    r.click(r.Text(CROSSWALK_TILE, tab=mr.PANEL_TAB)),
    r.wait(12),
    r.drag(ds.world(CROSS_X_M, CROSS_FROM_Y_M), ds.world(CROSS_X_M, CROSS_TO_Y_M), frames=DRAG_FRAMES, approach_frames=24),
    r.wait(30),
    r.stop(),
    r.check(lambda: crosswalks() == 1, "the drag drew no crossing"),
], out_dir=OUT_DIR, name=NAME, deliver=[
    r.video("crosswalk-drag", "img/details/crosswalk-drag.mp4", crop="panel+viewport"),
])
