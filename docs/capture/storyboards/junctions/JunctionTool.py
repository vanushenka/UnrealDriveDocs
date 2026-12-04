"""The pictures of create-tools/JunctionTool.md (shot list: docs/capture/shots/junctions/JunctionTool.json).

junction-tool-accept: four two-way roads with sidewalks whose ends stop round an empty square; Create > Junction, the
four road ends clicked one by one, Accept, a click on empty ground. Top camera, schematic view, the mode panel and the viewport.
"""

import importlib
import os
import sys

import unreal

CAPTURE_ROOT = os.environ.get("DOCS_CAPTURE_ROOT") or os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(CAPTURE_ROOT, "py"))
# The scenes of roads with sidewalks laid through the plugin's library, shared with the roads pages.
sys.path.insert(0, os.path.join(CAPTURE_ROOT, "storyboards", "roads"))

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

NAME = "JunctionTool"
OUT_DIR = r.default_out_dir(os.path.join(CAPTURE_ROOT, "out", NAME))
CREATE_PALETTE = "Create"
ACCEPT = "Accept"
ARM_M = 26.0
GAP_M = 12.0
ORDER = ("west", "south", "east", "north")
CENTRE = (0.0, 0.0, 0.0)
FRAME_CM = 5600.0
GLIDE_FRAMES = 8
SETTLE_FRAMES = 3
BUILT_FRAMES = 12
SHOWN_FRAMES = 20
REST = r.ViewportFrac(0.98, 0.97)
S = {"scene": None}
counts = {}


def build():
    docs_capture.scenes.new_stage()
    S["scene"] = roads_scenes.four_ends_round_a_square(ARM_M, GAP_M)
    counts["junctions"] = mr.junction_count(S)


def end_of(name):
    def at(rn):
        return r.World(S["scene"].end_location(name, True))
    return at


def junction_made():
    S["scene"].actors = roads_scenes.ed._metaroads()
    return mr.junction_count(S) == counts["junctions"] + 1


accept = [
    r.call(build),
    *mr.enter(),
    r.camera(*cameras.top(CENTRE, FRAME_CM), settle=10),
    *mr.view(mr.VIEW_SCHEMATIC),
    r.jump(REST),
    r.gizmo(False),
    r.record("junction-tool-accept", "window"),
    *mr.open_tile(CREATE_PALETTE, mr.JUNCTION_TILE),
]
for name in ORDER:
    accept += [r.click(end_of(name), frames=GLIDE_FRAMES), r.wait(SETTLE_FRAMES)]
accept += [
    r.wait(SETTLE_FRAMES),
    r.click(r.Text(ACCEPT), frames=GLIDE_FRAMES),
    r.wait(BUILT_FRAMES),
    # A click on empty ground: the new crossing drawn in its zones' colours, as it stands once nothing is selected.
    r.click(REST, frames=GLIDE_FRAMES),
    r.wait(SHOWN_FRAMES),
    r.stop(),
    r.check(junction_made, "Accept made no junction"),
]


r.run([r.window()] + accept, out_dir=OUT_DIR, name=NAME, deliver=[
    r.video("junction-tool-accept", "img/junctions/junction-tool-accept.mp4", crop="panel+viewport"),
])
