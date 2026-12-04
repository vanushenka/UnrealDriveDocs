"""The pictures of editing/WidthMode.md (shot list: docs/capture/shots/roads/WidthMode.json).

A straight two-way road of 40 m, two driving lanes and a sidewalk each side, lane 1 with width keys 350 cm at 0 m, 450 cm
at 20 m and 350 cm at 40 m set through the plugin's library; Edit > Width, the road selected, lane 1 clicked on its
outer edge and then its key at 20 m, as a person does it. Top camera, schematic view, the mode panel and the viewport.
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

NAME = "WidthMode"
OUT_DIR = r.default_out_dir(os.path.join(CAPTURE_ROOT, "out", NAME))
WIDTH_TILE = "Width"
SPAN = 0
LANE = 1
# Lane 1's keys of the overview: (station cm, width cm).
OVERVIEW_KEYS = [(0.0, 350.0), (2000.0, 450.0), (4000.0, 350.0)]
SELECTED_KEY = 1
# The road (40 m along x round the origin) framed this wide (cm).
FRAME_CM = 5200.0
REST = r.ViewportFrac(0.98, 0.97)
S = {"scene": None}


def build():
    docs_capture.scenes.new_stage()
    roads = roads_scenes.straight_road()
    for s_cm, width_cm in OVERVIEW_KEYS:
        roads_scenes.ed.done(roads_scenes.LIB.set_width_key(roads["road"], SPAN, LANE, s_cm, width_cm),
                             f"width key at {s_cm}")
    S["scene"] = roads_scenes.finish(roads)


def selected_key(rn):
    # Lane 1's outer edge stands its width right of the reference line; at the key at 20 m the edge is flat, so the
    # same point is on the edge (the first click) and on the key's handle (the second).
    s_cm, width_cm = OVERVIEW_KEYS[SELECTED_KEY]
    return r.World(roads_scenes.station(S["scene"].road("road"), s_cm, width_cm))


def log_selection():
    unreal.log(f"[docs_capture] selection {mr.selection()}")


r.run([
    r.window(),
    r.call(build),
    *mr.enter(),
    r.camera(*cameras.top((0.0, 0.0, 0.0), FRAME_CM), settle=10),
    *mr.view(mr.VIEW_SCHEMATIC),
    r.jump(REST),
    r.wait(10),
    r.still("scene"),
    *mr.select_road(S, "road"),
    *mr.open_tile(mr.EDIT_PALETTE, WIDTH_TILE),
    r.click(selected_key),
    r.wait(8),
    r.call(log_selection),
    r.click(selected_key),
    r.wait(8),
    r.call(log_selection),
    r.jump(REST),
    r.wait(6),
    r.still("overview"),
], out_dir=OUT_DIR, name=NAME, deliver=[
    r.picture("overview", "img/roads/width-mode-overview.png", crop="panel+viewport"),
])
