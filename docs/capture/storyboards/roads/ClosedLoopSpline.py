"""The pictures of concepts/ClosedLoopSpline.md (shot list: docs/capture/shots/roads/ClosedLoopSpline.json).

closed-loop-uses: a straight two-way road of 40 m, two driving lanes and a sidewalk each side, and three closed loops on
its actor, laid through the plugin's library: a raised refuge island on the reference line (Sidewalk, Surface), a
crossing's fill across the driving lanes and an arrow on a lane (each Driving with a material of its own, Inlay).
Three-quarter camera, preview view, the viewport.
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
import roads_scenes
for module in (docs_capture.ue, docs_capture.runner, docs_capture.scenes, docs_capture.cameras, docs_capture.metaroad,
               roads_scenes):
    importlib.reload(module)   # Several boards run in one editor: each reloads the library.
from docs_capture import cameras
from docs_capture import metaroad as mr
from docs_capture import runner as r

NAME = "ClosedLoopSpline"
OUT_DIR = r.default_out_dir(os.path.join(CAPTURE_ROOT, "out", NAME))
# The loops, in metres of the scene (x east, y north; the road runs along x, its first right lane south of the line).
ISLAND_M = [(-13.0, -0.8), (-5.0, -0.8), (-5.0, 0.8), (-13.0, 0.8)]
CROSSING_M = [(-2.0, -7.0), (2.0, -7.0), (2.0, 7.0), (-2.0, 7.0)]
ARROW_M = [(4.5, -1.5), (8.0, -1.5), (8.0, -0.9), (10.5, -1.75), (8.0, -2.6), (8.0, -2.0), (4.5, -2.0)]
# The fills' materials: the plugin's own -- a restricted area's for the crossing, a road marking's white for the arrow.
CROSSING_ZONE = "Driving@/MetaRoad/MetaRoad/Materials/MI_Restricted.MI_Restricted"
ARROW_ZONE = "Driving@/MetaRoad/MetaRoad/Materials/M_Mark.M_Mark"
CENTRE = (-1.25 * roads_scenes.CM, 0.0, 0.0)
FRAME_CM = 2500.0
REST = r.ViewportFrac(0.98, 0.97)
S = {"scene": None}


def build():
    docs_capture.scenes.new_stage()
    S["scene"] = roads_scenes.road_with_loops(ISLAND_M, CROSSING_M, ARROW_M, CROSSING_ZONE, ARROW_ZONE)


uses = [
    r.call(build),
    *mr.enter(),
    r.camera(*cameras.three_quarter(CENTRE, FRAME_CM), settle=10),
    *mr.result_view(S),
    r.jump(REST),
    r.wait(30),
    r.still("uses"),
]


r.run([r.window()] + uses, out_dir=OUT_DIR, name=NAME, deliver=[
    r.picture("uses", "img/roads/closed-loop-uses.png", crop="viewport"),
])
