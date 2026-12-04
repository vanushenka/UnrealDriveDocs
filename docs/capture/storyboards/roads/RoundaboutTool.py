"""The pictures of create-tools/RoundaboutTool.md (shot list: docs/capture/shots/roads/RoundaboutTool.json).

roundabout-drag: flat ground and no road; Create > Roundabout, a press at the centre, a drag out to about 15 m, a
release, Create New Actor. Top camera, schematic view, the mode panel and the viewport.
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

NAME = "RoundaboutTool"
OUT_DIR = r.default_out_dir(os.path.join(CAPTURE_ROOT, "out", NAME))
CREATE_PALETTE = "Create"
ROUNDABOUT_TILE = "Roundabout"
CREATE_NEW_ACTOR = "Create New Actor"
RADIUS_CM = 1200.0
# The ring and its lanes, framed this wide (cm) round the centre.
FRAME_CM = 6400.0
CENTRE = (0.0, 0.0, 0.0)
# The drag runs out to the east and a little south, as a hand's does.
DRAG_END = (RADIUS_CM * 0.97, RADIUS_CM * 0.24, 0.0)
GLIDE_FRAMES = 10
DRAG_FRAMES = 32
SETTLE_FRAMES = 5
BUILT_FRAMES = 10
DESELECT_FRAMES = 10
# A click on the panel's Schematic button (the view already shown) takes the keyboard focus off the viewport, whose
# focus frame would stand round the result; a click on the panel's text does not (a text takes no focus).
FOCUS_OFF_VIEWPORT = mr.VIEW_SCHEMATIC
REST = r.ViewportFrac(0.98, 0.97)
EMPTY_GROUND = r.ViewportFrac(0.9, 0.12)


def build():
    docs_capture.scenes.new_stage()


def at(location):
    return r.World(unreal.Vector(*location))


def roads_in_level():
    return sum(len(actor.get_components_by_class(unreal.RoadSplineComponent)) for actor in roads_scenes.ed._metaroads())


drag = [
    r.call(build),
    *mr.enter(),
    r.camera(*cameras.top(CENTRE, FRAME_CM), settle=10),
    *mr.view(mr.VIEW_SCHEMATIC),
    r.jump(REST),
    r.gizmo(False),
    r.record("roundabout-drag", "window"),
    *mr.open_tile(CREATE_PALETTE, ROUNDABOUT_TILE),
    r.drag(at(CENTRE), at(DRAG_END), frames=DRAG_FRAMES, approach_frames=GLIDE_FRAMES, ease="out"),
    r.wait(SETTLE_FRAMES),
    r.click(r.Text(CREATE_NEW_ACTOR), frames=GLIDE_FRAMES),
    r.wait(BUILT_FRAMES),
    # A click on empty ground leaves nothing selected: the result shows in its zones' colours.
    r.click(EMPTY_GROUND, frames=DESELECT_FRAMES),
    r.wait(BUILT_FRAMES),
    r.click(r.Text(FOCUS_OFF_VIEWPORT, tab=mr.PANEL_TAB), frames=DESELECT_FRAMES),
    r.wait(BUILT_FRAMES),
    r.stop(),
    r.check(lambda: roads_in_level() >= 1, "Create New Actor made no ring"),
]


r.run([r.window()] + drag, out_dir=OUT_DIR, name=NAME, deliver=[
    r.video("roundabout-drag", "img/roads/roundabout-drag.mp4", crop="panel+viewport"),
])
