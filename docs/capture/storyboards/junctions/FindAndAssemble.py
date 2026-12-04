"""The pictures of junctions/FindAndAssemble.md (shot list: docs/capture/shots/junctions/FindAndAssemble.json).

An interchange laid through the plugin's library: a road west to east on the ground, one south to north on a bridge, four
one-way ramps landed on them as slip roads -- eight junctions joined by roads, not yet one junction.

find-assemble-find: Edit > Junction, Find Junctions, a click on a suggestion, Create Junction.
find-assemble-make: the same interchange laid again; Assemble, the eight seams where the ramps meet the through roads
clicked (Ctrl held from the second), Make Junction.
find-assemble-interchange-card: the junction Make Junction made, selected in Select: its card. Top camera, schematic view.
"""

import importlib
import os
import sys

import unreal

CAPTURE_ROOT = os.environ.get("DOCS_CAPTURE_ROOT") or os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(CAPTURE_ROOT, "py"))
# The scenes laid through the plugin's library, shared with the roads pages.
sys.path.insert(0, os.path.join(CAPTURE_ROOT, "storyboards", "roads"))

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

NAME = "FindAndAssemble"
OUT_DIR = r.default_out_dir(os.path.join(CAPTURE_ROOT, "out", NAME))
P = mr.PANEL_TAB
FIND_JUNCTIONS = "Find Junctions"
CREATE_JUNCTION = "Create Junction"
ASSEMBLE = "Assemble"
SELECT = "Select"
RAMPS = ("ramp0", "ramp1", "ramp2", "ramp3")
# The ramps' ends, where each meets a through road: the seams Make Junction is made of.
SEAMS = [(ramp, high_s) for ramp in RAMPS for high_s in (False, True)]
MAKE_JUNCTION = f"Make Junction ({len(SEAMS)} seams)"
# The ramp whose middle is clicked: a suggestion's inside, then the assembled junction's.
PICKED_RAMP = "ramp0"
CENTRE = (0.0, 0.0, 0.0)
# The ramps and the first metres of the through roads (cm): a lane about 50 pixels wide.
FRAME_CM = 7800.0
GLIDE_FRAMES = 10
# The eight seams of the make video are clicked quicker, so the video stays within its eight seconds.
SEAM_GLIDE_FRAMES = 6
SETTLE_FRAMES = 2
SHOWN_FRAMES = 15
BUILT_FRAMES = 24
REST = r.ViewportFrac(0.98, 0.97)
S = {"scene": None}
counts = {}


def build():
    docs_capture.scenes.new_stage()
    S["scene"] = roads_scenes.interchange_open()
    counts["junctions"] = mr.junction_count(S)
    unreal.log(f"[docs_capture] interchange: {counts['junctions']} junctions")


def ramp_middle(rn):
    spline = S["scene"].road(PICKED_RAMP)
    return r.World(spline.get_location_at_distance_along_spline(spline.get_spline_length() / 2.0,
                                                               unreal.SplineCoordinateSpace.WORLD))


def seam(road, high_s):
    def at(rn):
        return r.World(S["scene"].end_location(road, high_s))
    return at


def log_junctions(what):
    def log():
        S["scene"].actors = roads_scenes.ed._metaroads()
        unreal.log(f"[docs_capture] {what}: {mr.junction_count(S)} junctions (were {counts['junctions']})")
    return log


def opening():
    return [
        r.call(build),
        *mr.enter(),
        r.camera(*cameras.top(CENTRE, FRAME_CM), settle=10),
        *mr.view(mr.VIEW_SCHEMATIC),
        *mr.select_actors(S),
        *mr.open_tile(mr.EDIT_PALETTE, mr.JUNCTION_TILE),
        r.jump(REST),
        r.gizmo(False),
    ]


find = opening() + [
    r.record("find", "window"),
    r.click(r.Text(FIND_JUNCTIONS, tab=P), frames=GLIDE_FRAMES),
    r.wait(SHOWN_FRAMES),
    r.click(ramp_middle, frames=GLIDE_FRAMES),
    r.wait(SHOWN_FRAMES),
    r.click(r.Text(CREATE_JUNCTION, tab=P), frames=GLIDE_FRAMES),
    r.wait(BUILT_FRAMES),
    r.stop(),
    r.call(log_junctions("after Create Junction")),
]

# The recording starts in Assemble: the panel keeps the Find view the previous video left, which is not this video's.
make = opening() + [
    r.click(r.Text(ASSEMBLE, tab=P)),
    r.jump(REST),
    r.wait(SETTLE_FRAMES),
    r.record("make", "window"),
    r.click(seam(*SEAMS[0]), frames=SEAM_GLIDE_FRAMES),
    r.wait(SETTLE_FRAMES),
    r.key_down("LeftControl"),
    *[step for place in SEAMS[1:] for step in (r.click(seam(*place), frames=SEAM_GLIDE_FRAMES), r.wait(SETTLE_FRAMES))],
    r.key_up("LeftControl"),
    r.wait(SHOWN_FRAMES),
    r.click(r.Text(MAKE_JUNCTION, tab=P), frames=GLIDE_FRAMES),
    r.wait(BUILT_FRAMES),
    r.stop(),
    r.call(log_junctions("after Make Junction")),
]

# The card's name column is widened by its splitter, as a person drags it, so the group header "Shape Options -- wait
# for Rebuild" reads whole: the splitter stands this far (window pixels) from the panel's left at the panel's width, and
# is dragged this far right, on the Movement Table row.
NAME_COLUMN_PX = 176.0
WIDEN_PX = 60.0


def name_column_edge(rn):
    x, y, w, h = rn.ed.find_text("Movement Table", P, 0)
    return (rn.ed.tab_rect(P)[0] + NAME_COLUMN_PX, y + h / 2.0)


def name_column_widened(rn):
    x, y = name_column_edge(rn)
    return (x + WIDEN_PX, y)


card = [
    r.click(r.Text(SELECT, tab=P)),
    r.wait(SHOWN_FRAMES),
    r.click(ramp_middle),
    r.wait(SHOWN_FRAMES),
    r.drag(name_column_edge, name_column_widened, frames=12),
    r.wait(SHOWN_FRAMES),
    r.jump(REST),
    r.wait(SHOWN_FRAMES),
    r.still("card"),
    co.mark("card",
            co.Callout(r.Text("Assembled", tab=P), side="right"),
            co.Callout(r.Text("Kept as It Stands", tab=P), side="right"),
            co.Callout(r.Text("Through Roads", tab=P), side="right")),
]


r.run([r.window()] + find + make + card, out_dir=OUT_DIR, name=NAME, deliver=[
    r.video("find", "img/junctions/find-assemble-find.mp4", crop="panel+viewport"),
    r.video("make", "img/junctions/find-assemble-make.mp4", crop="panel+viewport"),
    r.picture("card", "img/junctions/find-assemble-interchange-card.png", crop="panel"),
])
