"""The pictures of editing/OffsetMode.md (shot list: docs/capture/shots/roads/OffsetMode.json).

A straight two-way road of 40 m, two driving lanes and a sidewalk each side, offset keys at 0 m (R = 0), 20 m (R = 300)
and 40 m (R = 0) set through the plugin's library; Edit > Offset, the road selected and the key at 20 m clicked, as a
person does it. Top camera, schematic view, the mode panel and the viewport.

offset-mode-drag-key: the same road with offset keys at 0 m and 40 m only, both R = 0. The road selected, Edit > Offset;
a right-click on the center lane at 20 m > Add Key, and the new key dragged 3 m to the right by the move gizmo's arrow.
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

NAME = "OffsetMode"
OUT_DIR = r.default_out_dir(os.path.join(CAPTURE_ROOT, "out", NAME))
OFFSET_TILE = "Offset"
# The keys of the overview: (station cm, offset cm to the right).
OVERVIEW_KEYS = [(0.0, 0.0), (2000.0, 300.0), (4000.0, 0.0)]
SELECTED_KEY = 1
# The road (40 m along x round the origin) framed this wide (cm).
FRAME_CM = 3700.0
REST = r.ViewportFrac(0.98, 0.97)
# The callouts (station cm, cm right of the reference line): the reference line, the centre lane where it has left
# the line, the first key; the overlay's title.
REFERENCE_LINE_AT = (1000.0, 0.0)
CENTRE_LANE_AT = (3000.0, 150.0)
FIRST_KEY_AT = OVERVIEW_KEYS[0]
OVERLAY_TITLE = "Offset Key"
S = {"scene": None}


def build():
    docs_capture.scenes.new_stage()
    roads = roads_scenes.straight_road()
    for s_cm, offset_cm in OVERVIEW_KEYS:
        roads_scenes.ed.done(roads_scenes.LIB.set_offset_key(roads["road"], s_cm, offset_cm), f"offset key at {s_cm}")
    S["scene"] = roads_scenes.finish(roads)


def selected_key(rn):
    s_cm, offset_cm = OVERVIEW_KEYS[SELECTED_KEY]
    return r.World(roads_scenes.station(S["scene"].road("road"), s_cm, offset_cm))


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
    r.camera(*cameras.top((0.0, 0.0, 0.0), FRAME_CM), settle=10),
    *mr.view(mr.VIEW_SCHEMATIC),
    *mr.select_road(S, "road"),
    *mr.open_tile(mr.EDIT_PALETTE, OFFSET_TILE),
    # The first click selects the road's centre lane, the second its key there, as in the Width sub-mode.
    r.click(selected_key),
    r.wait(8),
    r.call(log_selection),
    r.click(selected_key),
    r.wait(8),
    r.call(log_selection),
    r.jump(REST),
    r.wait(6),
    r.still("overview"),
    co.mark("overview",
            co.Callout(on_road(REFERENCE_LINE_AT), side="above"),
            co.Callout(on_road(CENTRE_LANE_AT), side="below"),
            co.Callout(on_road(FIRST_KEY_AT), side="left"),
            co.Callout(selected_key, side="below"),
            co.Callout(r.Text(OVERLAY_TITLE), side="left")),
], out_dir=OUT_DIR, name=NAME, deliver=[
    r.picture("overview", "img/roads/offset-mode-overview.png", crop="panel+viewport"),
])
