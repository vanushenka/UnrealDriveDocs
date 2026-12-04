"""The pictures of create-tools/DrawSplineTool.md (shot list: docs/capture/shots/roads/DrawSplineTool.json).

draw-spline-four-clicks: flat ground and no road; Create > Spline, four points clicked (the third pressed and dragged,
so the road curves), Create New Actor. Top camera, schematic view, the mode panel and the viewport.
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
import roads_scenes
for module in (docs_capture.ue, docs_capture.runner, docs_capture.scenes, docs_capture.cameras, docs_capture.metaroad,
               roads_scenes):
    importlib.reload(module)   # Several boards run in one editor: each reloads the library.
from docs_capture import cameras
from docs_capture import metaroad as mr
from docs_capture import runner as r

NAME = "DrawSplineTool"
OUT_DIR = r.default_out_dir(os.path.join(CAPTURE_ROOT, "out", NAME))
CREATE_PALETTE = "Create"
SPLINE_TILE = "Spline"
CREATE_NEW_ACTOR = "Create New Actor"
# The ground the road is drawn on, framed this wide (cm) round the origin.
DRAW_FRAME_CM = 5000.0
# The four points of the drawn road (world cm); the third is pressed at THIRD and dragged to THIRD_DRAG.
FIRST = (-2000.0, 600.0, 0.0)
SECOND = (-900.0, -200.0, 0.0)
THIRD = (300.0, -400.0, 0.0)
THIRD_DRAG = (900.0, -400.0, 0.0)
FOURTH = (2000.0, 300.0, 0.0)
# A video holds at most about 180 frames of steps (8 s at 30 fps, the first and the last second held still).
CLICK_GLIDE_FRAMES = 9
DRAG_FRAMES = 16
SETTLE_FRAMES = 3
BUILT_FRAMES = 18
REST = r.ViewportFrac(0.98, 0.97)
S = {"scene": None}


def build():
    docs_capture.scenes.new_stage()


def at(location):
    return r.World(unreal.Vector(*location))


def roads_in_level():
    return sum(len(actor.get_components_by_class(unreal.RoadSplineComponent)) for actor in roads_scenes.ed._metaroads())


four_clicks = [
    r.call(build),
    *mr.enter(),
    r.camera(*cameras.top((0.0, 0.0, 0.0), DRAW_FRAME_CM), settle=10),
    *mr.view(mr.VIEW_SCHEMATIC),
    r.jump(REST),
    r.gizmo(False),
    r.record("four-clicks", "window"),
    *mr.open_tile(CREATE_PALETTE, SPLINE_TILE),
    r.click(at(FIRST), frames=CLICK_GLIDE_FRAMES),
    r.wait(SETTLE_FRAMES),
    r.click(at(SECOND), frames=CLICK_GLIDE_FRAMES),
    r.wait(SETTLE_FRAMES),
    r.drag(at(THIRD), at(THIRD_DRAG), frames=DRAG_FRAMES, approach_frames=CLICK_GLIDE_FRAMES),
    r.wait(SETTLE_FRAMES),
    r.click(at(FOURTH), frames=CLICK_GLIDE_FRAMES),
    r.wait(SETTLE_FRAMES),
    r.click(r.Text(CREATE_NEW_ACTOR), frames=CLICK_GLIDE_FRAMES),
    r.wait(BUILT_FRAMES),
    r.stop(),
    r.check(lambda: roads_in_level() == 1, "Create New Actor made no road"),
]


r.run([r.window()] + four_clicks, out_dir=OUT_DIR, name=NAME, deliver=[
    r.video("four-clicks", "img/roads/draw-spline-four-clicks.mp4", crop="panel+viewport"),
])
