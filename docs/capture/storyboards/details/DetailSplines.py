"""The pictures of concepts/DetailSplines.md (shot list: docs/capture/shots/details/DetailSplines.json).

The overview: a T with sidewalks, drawn on with the three tools as a person draws -- a chevron taper in the side road
(the Mark tool, Draw ticked), a sidewalk island in its mouth, a crossing over the main road -- and turn arrows stamped on
the side road's lane beside them (a mark spline laid by the plugin's library); its built meshes, three-quarter, close. The
magnetic segment: a
sidewalk island drawn along a straight road's lane edge, its two points on the edge linked to the lane's corners and the
segment between them made magnetic (members without a script setter: the level goes through an MR Network document),
then the island clicked so its points and dashes show; Schematic, top.

Not taken: the link video (detail-splines-link.mp4) drags a point with the move gizmo under the top camera, which the
capture tooling cannot do yet.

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

NAME = "DetailSplines"
OUT_DIR = r.default_out_dir(os.path.join(CAPTURE_ROOT, "out", NAME))
S = {"scene": None}

CREATE_PALETTE = "Create"
MARK_TILE = "Mark"
SIDEWALK_TILE = "Sidewalk"
CROSSWALK_TILE = "Crosswalk"
MARK_SETTINGS = "DrawMarkSplineToolProperties"
SIDEWALK_TYPE = "SidewalkSplineComponent"

# -- the overview (scene metres: the T's main road along x, its side road from the south) --
TOP_CENTRE = (0.0, -19.0)   # the view the tools draw in: the mouth, the island and the chevron's tip
TOP_WIDTH_M = 46.0
CHEVRON_V = [(-1.0, -17.5), (0.0, -21.0), (1.0, -17.5)]       # a taper south of the island, its tip to the south
ISLAND = [(0.0, -10.5), (1.0, -13.5), (0.0, -16.5), (-1.0, -13.5)]
ON_SIDE_ROAD = "side"   # the chevron, the island and the arrows lie on the side road: drawn on its actor
CROSS_X_M = 8.5                                               # the crossing over the main road's east arm, by the mouth
CROSS_HALF_M = ds.LANE_M + ds.WALK_M - 0.5
# The side road's northbound lane beside the island and the chevron, towards the T: the arrows stand where the lane is
# still wide beside the narrow island.
ARROW_X_M = 2.4
ARROWS = [(ARROW_X_M, -22.0), (ARROW_X_M, -10.0)]
# Northbound, turning right onto the main road, its head away from the island. Not a _Slow arrow: those are stretched
# along the lane for a driver's eye and read as flags from above.
ARROW = "TurnRight"
ARROW_INTERVAL_CM = 600.0
# The overview is a compact scene seen from the south-east: the arrows nearest (about 12 m), the chevron and the
# island beside them, the crossing over the main road behind (17-27 m). The island's kerb is low: from farther away its
# raised paving reads as flat, an outline on the road.
OVERVIEW_CENTRE = (3.5, -12.5)
OVERVIEW_WIDTH_M = 17.0
OVERVIEW_PITCH = -48.0
OVERVIEW_YAW = -125.0    # Unreal's yaw (its y runs south): looking north-west, up the side road to the main road

# -- the magnetic segment: a road of 20 m; the island in its south lane, along the lane's outer edge, end to end --
MAGNETIC_HALF_M = 10.0
EDGE_Y_M = -ds.LANE_M
INNER_Y_M = -ds.LANE_M + 2.0
MAGNETIC_ISLAND = [(-MAGNETIC_HALF_M, EDGE_Y_M), (MAGNETIC_HALF_M, EDGE_Y_M),
                   (MAGNETIC_HALF_M - 3.0, INNER_Y_M), (-MAGNETIC_HALF_M + 3.0, INNER_Y_M)]
LINKED = ((0, "lowS"), (1, "highS"))         # point index -> the road end whose lane corner it is linked to
MAGNETIC_FROM = 0                            # the segment leaving this point follows the edge
ISLAND_FILL = (0.0, (EDGE_Y_M + INNER_Y_M) / 2.0)
MAGNETIC_VIEW_WIDTH_M = 18.0

# -- the link: the same road; an island in its south lane whose east point stops short of the road's end; that point
# dragged east onto the lane's outer corner, then the road's east end dragged north, the linked point following it --
LINK_ISLAND = [(-6.0, EDGE_Y_M), (6.5, EDGE_Y_M), (4.5, INNER_Y_M), (-4.0, INNER_Y_M)]
LINK_POINT = 1                                # the island's point dragged onto the corner
LINK_CORNER = (MAGNETIC_HALF_M, EDGE_Y_M)     # the south lane's outer corner at the road's east (high-S) end
LINK_FILL = (0.0, (EDGE_Y_M + INNER_Y_M) / 2.0)
ROAD_SHIFT_M = 2.5                            # how far the road's east end moves north
LINK_VIEW_CENTRE = (1.0, -0.5)
LINK_VIEW_WIDTH_M = 16.0
FOLLOW_MIN_CM = 100.0                         # the linked point moves at least this much with the road's end


def overview_camera():
    """cameras.three_quarter's framing with its own direction: the library's three-quarter looks north-east, which puts
    the arrows of the side road under the camera."""
    rotation = unreal.Rotator(roll=0.0, pitch=OVERVIEW_PITCH, yaw=OVERVIEW_YAW)
    forward = rotation.get_forward_vector()
    distance = cameras._distance(OVERVIEW_WIDTH_M * ds.CM)
    centre = ds.at(*OVERVIEW_CENTRE)
    return (unreal.Vector(centre.x - forward.x * distance, centre.y - forward.y * distance,
                          centre.z - forward.z * distance), rotation)


def reload_level():
    """The level written as a document and read back unchanged, as a save and a load would."""
    ds.read_back(S, ds.write_level(OUT_DIR, "overview"), OUT_DIR, "overview")


def link_point_location():
    components = ds.home(S, "main").get_components_by_class(unreal.SidewalkSplineComponent)
    if len(components) != 1:
        raise ds.CaptureError(f"the road actor holds {len(components)} sidewalk splines, not one")
    return components[0].get_location_at_spline_point(LINK_POINT, unreal.SplineCoordinateSpace.WORLD)


class LinkPoint:
    """GizmoDrag's scene for the island's point: its 'end' is the point, wherever it stands."""
    def end_location(self, road, high_s):
        return link_point_location()


POINT_REF = {"scene": LinkPoint()}
point_drag = mr.GizmoDrag(POINT_REF, "point", True, "x", lambda scene: ds.at(*LINK_CORNER))
road_drag = mr.GizmoDrag(S, "main", True, "y",
                         lambda scene: ds.at(MAGNETIC_HALF_M, ROAD_SHIFT_M))
FOLLOW = {}


def remember_point():
    FOLLOW["before"] = link_point_location()
    unreal.log(f"[docs_capture] the island's point before the road moved: {FOLLOW['before']}, "
               f"selection {mr.selection()}")


def point_followed():
    moved = (link_point_location() - FOLLOW["before"]).length()
    unreal.log(f"[docs_capture] the linked point moved {moved:.0f} cm with the road's end")
    return moved >= FOLLOW_MIN_CM


def one_selected():
    found = mr.selection()
    unreal.log(f"[docs_capture] selection {found}")
    return len(found) == 1


def build(scene_function, *args):
    def make():
        scenes.new_stage()
        S["scene"] = scene_function(*args)
    return r.call(make)


def count(cls):
    return sum(len(actor.get_components_by_class(cls)) for actor in ds.LEVEL_ROADS["scene"].actors)


def tool(tile, road="main"):
    """A detail tool on the actor holding `road`: a detail spline is built into its own actor's surface only."""
    return [*ds.select_actor(S, road), *mr.open_tile(CREATE_PALETTE, tile), r.wait(6)]


def link_the_edge():
    """The island's two edge points linked to the south lane's outer corners, the segment between them magnetic."""
    document = ds.write_level(OUT_DIR, "magnetic")
    found = ds.components_of(document, SIDEWALK_TYPE)
    if len(found) != 1:
        raise ds.CaptureError(f"the document holds {len(found)} sidewalk splines, not one")
    road = scenes._road_id(S["scene"].road("main"))
    lane = ds.lane_id(document, road, "right", 0)
    members = ds.point_members(found[0])
    for index, kind in LINKED:
        magnetic = members[index].setdefault("magnetic", {})
        magnetic["anchor"] = {"type": "MagneticSplineAnchor_LaneCorner",
                              "end": {"end": {"road": road, "kind": kind}, "lane": lane}, "corner": "outer"}
    members[MAGNETIC_FROM]["magnetic"]["isMagneticSegment"] = True
    ds.read_back(S, document, OUT_DIR, "magnetic")


r.run([
    r.window(),
    # -- the overview --
    build(scenes.t_junction),
    *mr.enter(),
    r.camera(lambda: cameras.top(ds.at(*TOP_CENTRE), TOP_WIDTH_M * ds.CM), settle=10),
    *mr.view(mr.VIEW_SCHEMATIC),
    ds.log_homes(S),
    *tool(MARK_TILE, ON_SIDE_ROAD),
    ds.tool_settings(MARK_SETTINGS, bDrawChevrons=True),
    *ds.clicks(CHEVRON_V),
    *ds.accept(),
    *tool(SIDEWALK_TILE, ON_SIDE_ROAD),
    *ds.clicks(ISLAND),
    *ds.accept(),
    *tool(CROSSWALK_TILE),
    r.drag(ds.world(CROSS_X_M, -CROSS_HALF_M), ds.world(CROSS_X_M, CROSS_HALF_M), frames=30),
    r.wait(10),
    r.check(lambda: (count(unreal.MarkSplineComponent), count(unreal.SidewalkSplineComponent),
                     count(unreal.CrosswalkComponent)) == (1, 1, 1), "the tools did not draw one of each"),
    *ds.select_none(),
    ds.add_mark(S, ARROWS, polygon=ARROW, interval=ARROW_INTERVAL_CM, no_stripe=True, road=ON_SIDE_ROAD),
    # The same result twice: as drawn, and after the level went through a document and back (a reload). The first is
    # kept beside the run only, to compare: the sidewalk island drawn by the tool showed flat in the Preview (r8).
    *ds.built_still(S, "overview_as_drawn", overview_camera),
    r.call(reload_level),
    *mr.enter(),
    *ds.built_still(S, "overview", overview_camera),
    # -- the magnetic segment --
    build(ds.straight_road, MAGNETIC_HALF_M),
    *mr.enter(),
    r.camera(lambda: cameras.top(ds.at(0.0, 0.0), MAGNETIC_VIEW_WIDTH_M * ds.CM), settle=10),
    *tool(SIDEWALK_TILE),
    *ds.clicks(MAGNETIC_ISLAND),
    *ds.accept(),
    *ds.select_none(),
    r.call(link_the_edge),
    *mr.enter(),
    r.camera(lambda: cameras.top(ds.at(0.0, 0.0), MAGNETIC_VIEW_WIDTH_M * ds.CM), settle=10),
    r.click(ds.world(*ISLAND_FILL)),
    r.wait(10),
    r.call(lambda: unreal.log(f"[docs_capture] selection {mr.selection()}")),
    r.move(r.ViewportFrac(0.5, 0.95), frames=4),
    r.wait(6),
    r.still("magnetic"),
    # -- the link (a video) --
    build(ds.straight_road, MAGNETIC_HALF_M),
    *mr.enter(),
    r.camera(lambda: cameras.top(ds.at(*LINK_VIEW_CENTRE), LINK_VIEW_WIDTH_M * ds.CM), settle=10),
    *tool(SIDEWALK_TILE),
    *ds.clicks(LINK_ISLAND),
    *ds.accept(),
    *ds.select_none(),
    *mr.open_spline_mode(),
    r.click(ds.world(*LINK_FILL)),
    r.wait(10),
    r.check(one_selected, "the click on the island's fill did not select the island alone"),
    # The point is clicked before the recording starts: the video opens on the point selected, its gizmo on it, not
    # on the island's gizmo standing mid-road.
    r.click(ds.world(*LINK_ISLAND[LINK_POINT]), frames=8),
    r.wait(10),
    r.record("detail-splines-link", "window"),
    # About 170 frames in all: a video holds at most 8 s at 30 fps, a second of them still.
    r.wait(12),
    r.move(point_drag.grab, frames=6), r.press(), r.wait(2),
    r.move(point_drag.at(0.85), frames=22),
    r.move(point_drag.at(1.0), frames=8, ease="out"),
    r.wait(10),                  # held over the corner: the nearest target turns bold
    r.release(),
    r.wait(8),
    r.call(remember_point),
    *mr.select_road(S, "main"),
    *mr.click_end(S, "main", True),
    r.move(road_drag.grab, frames=6), r.press(), r.wait(2),
    r.move(road_drag.at(1.0), frames=22, ease="out"),
    r.wait(4),
    r.release(),
    r.wait(12),
    r.stop(),
    r.check(point_followed, "the island's point did not follow the road's end: it was not linked"),
], out_dir=OUT_DIR, name=NAME, deliver=[
    r.picture("overview", "img/details/detail-splines-overview.png", crop="viewport"),
    r.picture("magnetic", "img/details/detail-splines-magnetic.png", crop="viewport"),
    r.video("detail-splines-link", "img/details/detail-splines-link.mp4", crop="panel+viewport"),
])
