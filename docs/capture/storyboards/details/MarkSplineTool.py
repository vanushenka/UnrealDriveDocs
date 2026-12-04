"""The pictures of create-tools/MarkSplineTool.md (shot list: docs/capture/shots/details/MarkSplineTool.json).

The video: a slip road leaving a road of two lanes each way, the actor selected; Create > Mark, Draw ticked in Chevron
Profile, three clicks -- on the main road's edge, at the gore, on the slip road's edge -- and Accept (top camera,
Schematic, the mode panel and the viewport). The still: a crossing with sidewalks and five mark splines -- a stripe
along a lane edge, a chevron island (drawn with the tool), turn arrows stamped on a lane, a closed spline filled with a
zone, a closed spline with a Waffle (Box Junction) pattern where an arm leaves the middle -- the built meshes from
three-quarter.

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

NAME = "MarkSplineTool"
OUT_DIR = r.default_out_dir(os.path.join(CAPTURE_ROOT, "out", NAME))
S = {"scene": None}

CREATE_PALETTE = "Create"
MARK_TILE = "Mark"
DRAW_LABEL = "Draw"                  # Chevron Profile's Draw: the first "Draw" of the options
TOOL_SETTINGS = "DrawMarkSplineToolProperties"

# The gore of the slip road: where its left edge (the reference line of a one-way road) leaves the main road's south
# edge, two lanes out from its line. The landed slip road bends into the main road, so the gore is found on the road as
# it is built: the V's tip there, its open end 15 m further along the slip road, its other leg on the main road's edge.
MAIN_EDGE_Y_M = -2.0 * ds.LANE_M
SAMPLE_STEP_M = 0.1
V_LEG_M = 15.0
GORE = {}                            # "main", "tip", "slip": the V's three clicks (scene metres), found after the build
# The view's centre from the V's tip: close on the V (about half the viewport's width), the main road's near lanes
# above it and the slip road's lane below.
SLIP_VIEW_FROM_TIP = (7.5, 0.5)
SLIP_VIEW_WIDTH_M = 18.0
# After Accept the new mark is selected and the roads of its actor draw in the grey checker: a click on empty ground,
# south-west of the V's tip, ends the edit and the video ends on every road in its zone colours.
EMPTY_GROUND_FROM_TIP = (-3.0, -6.0)

# The crossing's five marks (scene metres; the arms are 40 m, lanes 3.5 m, sidewalks 2 m), on the actor of its west arm,
# each on an arm close to the junction so the three-quarter view takes them all in near its middle.
MARK_HOME = "west"
CROSSING_VIEW_WIDTH_M = 40.0
STRIPE = [(0.0, 10.0), (0.0, 20.0)]                                      # the north arm's centre line, yellow
CHEVRON_V = [(-16.0, 1.6), (-23.0, 0.0), (-16.0, -1.6)]                  # a painted taper in the west arm, past the box
ARROWS = [(ds.LANE_M / 2.0, -21.0), (ds.LANE_M / 2.0, -10.0)]            # the south arm's northbound lane
ISLAND = [(10.0, 0.0), (12.5, 1.4), (15.0, 0.0), (12.5, -1.4)]           # a filled island in the east arm's middle
# The box on the west arm where it leaves the junction: a Waffle fill is not built over a junction's inside.
BOX_FROM_X_M = -9.0
BOX_TO_X_M = -14.0
BOX_HALF_Y_M = 3.3
BOX = [(BOX_FROM_X_M, -BOX_HALF_Y_M), (BOX_TO_X_M, -BOX_HALF_Y_M), (BOX_TO_X_M, BOX_HALF_Y_M), (BOX_FROM_X_M, BOX_HALF_Y_M)]
ARROW = "TurnRight"
ARROW_INTERVAL_CM = 500.0
ISLAND_ZONE = "Biking"
NEAR_CENTRE = (-3.0, -2.0)
NEAR_WIDTH_M = 33.0


def build(scene_function):
    def make():
        scenes.new_stage()
        S["scene"] = scene_function(OUT_DIR)
    return r.call(make)


def marks():
    return len(ds.home(S, MARK_HOME).get_components_by_class(unreal.MarkSplineComponent))


def find_gore():
    """The V's three points on the slip road as it is built (see MAIN_EDGE_Y_M)."""
    spline = S["scene"].road("slip")
    length_m = spline.get_spline_length() / ds.CM
    def point(distance_m):
        return ds.scene_point(spline.get_location_at_distance_along_spline(
            distance_m * ds.CM, unreal.SplineCoordinateSpace.WORLD))
    distance = 0.0
    while point(distance)[1] > MAIN_EDGE_Y_M:
        distance += SAMPLE_STEP_M
        if distance + V_LEG_M > length_m:
            raise ds.CaptureError("the slip road's left edge never leaves the main road's edge")
    GORE["tip"] = point(distance)
    GORE["slip"] = point(distance + V_LEG_M)
    GORE["main"] = (GORE["slip"][0], MAIN_EDGE_Y_M)
    unreal.log(f"[docs_capture] the gore's V: {GORE}")


def gore(name):
    return lambda rn: ds.world(*GORE[name])


def open_mark_tool():
    return [*ds.select_actor(S, MARK_HOME), *mr.open_tile(CREATE_PALETTE, MARK_TILE), r.wait(6)]



def features_camera():
    return cameras.three_quarter(ds.at(*NEAR_CENTRE), NEAR_WIDTH_M * ds.CM)


r.run([
    r.window(),
    # -- the video --
    build(ds.slip_road),
    *mr.enter(),
    r.gizmo(False),                     # the clicked road's end point stands in the frame: no move gizmo on it
    r.call(find_gore),
    r.camera(lambda: cameras.top(ds.at(GORE["tip"][0] + SLIP_VIEW_FROM_TIP[0], GORE["tip"][1] + SLIP_VIEW_FROM_TIP[1]),
                                 SLIP_VIEW_WIDTH_M * ds.CM), settle=10),
    *ds.select_road(S, "main"),   # clicked: the main road keeps its zone colours while the tool draws
    *mr.view(mr.VIEW_SCHEMATIC),
    ds.tool_settings(TOOL_SETTINGS, running=False, bDrawChevrons=False),   # the tool keeps its options between runs
    r.click(r.Text(CREATE_PALETTE, tab=mr.PANEL_TAB)),
    r.wait(mr.SELECT_FRAMES),
    r.move(r.ViewportFrac(0.5, 0.9), frames=4),
    r.record("mark-spline-draw", "window"),
    r.click(r.Text(MARK_TILE, tab=mr.PANEL_TAB)),
    r.wait(6),
    r.click(ds.checkbox_beside(DRAW_LABEL)),
    r.wait(6),
    r.click(gore("main")), r.wait(4), r.click(gore("tip")), r.wait(4), r.click(gore("slip")), r.wait(4),
    r.wait(6),
    *ds.accept(),
    r.wait(8),
    r.click(lambda rn: ds.world(GORE["tip"][0] + EMPTY_GROUND_FROM_TIP[0], GORE["tip"][1] + EMPTY_GROUND_FROM_TIP[1])),
    r.wait(14),
    r.stop(),
    r.check(lambda: len(ds.home(S, "main").get_components_by_class(unreal.MarkSplineComponent)) == 1,
            "Accept left no mark spline"),
    # -- the still --
    build(scenes.crossing),
    *mr.enter(),
    r.camera(lambda: cameras.top(ds.at(0.0, 0.0), CROSSING_VIEW_WIDTH_M * ds.CM), settle=10),
    *open_mark_tool(),
    ds.tool_settings(TOOL_SETTINGS, bDrawChevrons=True),
    *ds.clicks(CHEVRON_V),
    *ds.accept(),
    r.check(lambda: marks() == 1, "Accept left no chevron island"),
    *ds.select_none(),
    ds.log_homes(S),
    ds.add_mark(S, STRIPE, profile="solid_150_y", road=MARK_HOME),
    ds.add_mark(S, ARROWS, polygon=ARROW, interval=ARROW_INTERVAL_CM, no_stripe=True, road=MARK_HOME),
    ds.add_mark(S, ISLAND, closed=True, looped_zone=ISLAND_ZONE, inlay=True, road=MARK_HOME),
    ds.add_mark(S, BOX, profile="solid_150_y", closed=True, fill_mark="solid_100_y", road=MARK_HOME),
    *ds.built_still(S, "features", features_camera),
], out_dir=OUT_DIR, name=NAME, deliver=[
    r.video("mark-spline-draw", "img/details/mark-spline-draw.mp4", crop="panel+viewport"),
    r.picture("features", "img/details/mark-spline-features.png", crop="viewport"),
])
