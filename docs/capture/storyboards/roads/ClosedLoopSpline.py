"""The pictures of concepts/ClosedLoopSpline.md (shot list: docs/capture/shots/roads/ClosedLoopSpline.json).

closed-loop-uses: a straight two-way road of 40 m, two driving lanes and a sidewalk each side, and three closed loops on
its actor, laid through the plugin's library: a raised refuge island on the reference line (Sidewalk, Surface), a
crossing's fill across the driving lanes and an arrow on a lane (each Driving with a material of its own, Inlay).
Three-quarter camera, preview view, the viewport.

closed-loop-draw: the straight road, its actor selected; Create > Spline with the Draw Profile emptied (an island has
no lanes), Loop ticked, Looped Road Zone set to Sidewalk, four points of an island clicked on the road, Add to Selected
Actor. Top camera, schematic view, the mode panel and the viewport.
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
CENTRE = (-3.0 * roads_scenes.CM, 0.0, 0.0)
FRAME_CM = 2100.0
REST = r.ViewportFrac(0.98, 0.97)
S = {"scene": None}


def build():
    docs_capture.scenes.new_stage()
    S["scene"] = roads_scenes.road_with_loops(ISLAND_M, CROSSING_M, ARROW_M, CROSSING_ZONE, ARROW_ZONE)


# -- closed-loop-draw: an island drawn on the straight road with the Draw Spline tool ------------------------------------

P = mr.PANEL_TAB
CREATE_PALETTE = "Create"
DRAW_TILE = "Spline"
# The tool's Draw Profile as it opens (the plugin's default) and the asset menu's entry that empties it: an island is a
# ring with no lanes, only its fill.
DEFAULT_PROFILE = "2_Lanes+Borders"
CLEAR = "Clear"
NO_ZONE = "None"
SIDEWALK_ZONE = "Road Zone Sidewalk"
ADD_TO_ACTOR = "Add to Selected Actor"
# The Loop check box stands on the Loop row, this many window pixels left of where the Looped Road Zone's value starts.
LOOP_BOX_LEFT_PX = 18.0
# The island's outline, clicked point by point (scene metres, on the reference line).
DRAWN_ISLAND_M = [(-7.0, -1.2), (7.0, -1.2), (7.0, 1.2), (-7.0, 1.2)]
DRAW_FRAME_CM = 4400.0
GLIDE_FRAMES = 8
MENU_FRAMES = 6
POINT_FRAMES = 3
ACCEPTED_FRAMES = 20
# Empty ground, clicked to select nothing where Escape leaves the actor selected.
EMPTY_GROUND = r.ViewportFrac(0.9, 0.12)
D = {"scene": None}


def build_draw():
    docs_capture.scenes.new_stage()
    D["scene"] = roads_scenes.finish(roads_scenes.straight_road())


def loop_box(rn):
    lx, ly, lw, lh = rn.ed.find_text("Loop", P, 0)
    nx, ny, nw, nh = rn.ed.find_text(NO_ZONE, P, 0)
    return (nx - LOOP_BOX_LEFT_PX, ly + lh / 2.0)


def scene_point(point_m):
    def at(rn):
        return r.World(roads_scenes.ed.world_point(point_m))
    return at


draw = [
    r.selection_outline(True),
    r.call(build_draw),
    *mr.enter(),
    r.camera(*cameras.top((0.0, 0.0, 0.0), DRAW_FRAME_CM), settle=10),
    *mr.view(mr.VIEW_SCHEMATIC),
    *mr.select_actors(D),
    *mr.open_tile(CREATE_PALETTE, DRAW_TILE),
    r.click(r.Text(DEFAULT_PROFILE, tab=P)),
    r.wait(MENU_FRAMES),
    r.click(r.Text(CLEAR)),
    r.wait(MENU_FRAMES),
    r.check(lambda: not r.text_visible(DEFAULT_PROFILE, P)(), "the Draw Profile is not cleared"),
    r.gizmo(False),
    r.jump(REST),
    r.record("draw", "window"),
    r.wait(6),
    r.click(loop_box, frames=GLIDE_FRAMES),
    r.wait(MENU_FRAMES),
    r.click(r.Text(NO_ZONE, tab=P), frames=GLIDE_FRAMES),
    r.wait(MENU_FRAMES),
    r.click(r.Text(SIDEWALK_ZONE), frames=GLIDE_FRAMES),
    r.wait(MENU_FRAMES),
    *[step for point in DRAWN_ISLAND_M for step in (r.click(scene_point(point), frames=GLIDE_FRAMES),
                                                     r.wait(POINT_FRAMES))],
    r.click(r.Text(ADD_TO_ACTOR), frames=GLIDE_FRAMES),
    r.wait(MENU_FRAMES),
    *roads_scenes.calm_end(EMPTY_GROUND),
    r.jump(REST),
    r.wait(ACCEPTED_FRAMES),
    r.stop(),
]


uses = [
    r.call(build),
    *mr.enter(),
    r.camera(*cameras.three_quarter(CENTRE, FRAME_CM), settle=10),
    *mr.result_view(S),
    r.jump(REST),
    r.wait(30),
    r.still("uses"),
]


r.run([r.window()] + uses + draw, out_dir=OUT_DIR, name=NAME, deliver=[
    r.picture("uses", "img/roads/closed-loop-uses.png", crop="viewport"),
    r.video("draw", "img/roads/closed-loop-draw.mp4", crop="panel+viewport"),
])
