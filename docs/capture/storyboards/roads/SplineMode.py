"""The pictures of editing/SplineMode.md (shot list: docs/capture/shots/roads/SplineMode.json).

A T-junction with sidewalks, its side road of three points; Edit > Spline, the side road selected and its middle point
clicked, as a person does it. Top camera, schematic view, the mode panel and the viewport.

spline-mode-follow: a main road of two lanes each way with a point 17 m west of where a one-lane slip road joins it from
the south-west; the main road clicked, that point clicked and dragged 5 m north by the move gizmo's arrow: the main road
bends and the slip road's end follows it, still along the lane.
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

NAME = "SplineMode"
OUT_DIR = r.default_out_dir(os.path.join(CAPTURE_ROOT, "out", NAME))
# The side road from the south: its middle point well off the middle of its length, where a click selects the road.
SIDE_POINTS_M = [(0.0, -24.0), (0.0, -18.5), (0.0, 2.0)]
MIDDLE_POINT = 1
# The framing (scene metres, cm): the whole T, the side road from its first point to the main road's far sidewalk, the
# side road's first point above the viewport's Space hint.
OVERVIEW_CENTRE_M = (0.0, -11.5)
OVERVIEW_FRAME_CM = 3400.0
# Where the pointer rests while a still is taken: a corner of the viewport, over nothing.
REST = r.ViewportFrac(0.98, 0.97)
# Where the reference line is marked: this far along the side road from its first point (cm), between its first two.
REFERENCE_LINE_AT_CM = 350.0
TANGENT_HANDLE_SHARE = 0.5
SELECTION_HEADER = 1     # the second text "Spline" in the panel: the Selection panel's title (the first is the tile)
S = {"scene": None}


def build():
    docs_capture.scenes.new_stage()
    S["scene"] = roads_scenes.t_junction(SIDE_POINTS_M)


def middle_point(rn):
    spline = S["scene"].road("side")
    return r.World(spline.get_location_at_spline_point(MIDDLE_POINT, unreal.SplineCoordinateSpace.WORLD))


def on_side(distance_from_start_cm):
    """A point of the side road's reference line, this far along it from its first point."""
    def at(rn):
        spline = S["scene"].road("side")
        return r.World(spline.get_location_at_distance_along_spline(distance_from_start_cm,
                                                                  unreal.SplineCoordinateSpace.WORLD))
    return at


def tangent_handle(rn):
    """The leave tangent's handle of the selected point: the editor draws it half the tangent away from the point."""
    spline = S["scene"].road("side")
    point = spline.get_location_at_spline_point(MIDDLE_POINT, unreal.SplineCoordinateSpace.WORLD)
    tangent = spline.get_leave_tangent_at_spline_point(MIDDLE_POINT, unreal.SplineCoordinateSpace.WORLD)
    return r.World(point + tangent * TANGENT_HANDLE_SHARE)


def joined_end(rn):
    return r.World(S["scene"].end_location("side", True))


def point_selected():
    addresses = mr.selection()
    unreal.log(f"[docs_capture] selection {addresses}")
    return len(addresses) == 1 and "/P#" in addresses[0]


# -- spline-mode-follow: the main road's point nearest the slip road dragged sideways -----------------------------------

# The main road with a point of its own west of where the slip road joins it (scene metres); the slip road from the
# south-west, its end on the eastbound lanes.
FOLLOW_MAIN_POINTS_M = [(-30.0, 0.0), (-15.0, 0.0), (30.0, 0.0)]
FOLLOW_SLIP_POINTS_M = [(-24.0, -16.0), (-10.0, -8.5), (2.0, -5.25)]
DRAGGED_POINT_M = FOLLOW_MAIN_POINTS_M[1]
# Where the main road is clicked to select it (scene metres): on its line, away from the junction.
MAIN_CLICK_M = (-23.0, 0.0)
# The point dragged this far north (cm; the level's +y runs south).
DRAG_NORTH_CM = 500.0
# The framing (cm, the level's +y runs south): the bent main road and the whole slip road, centred between them.
FOLLOW_CENTRE = (-600.0, 300.0, 0.0)
FOLLOW_FRAME_CM = 4000.0
GLIDE_FRAMES = 12
DRAG_FRAMES = 36
HOLD_FRAMES = 10
END_FRAMES = 30
# Empty ground north-east of the bent main road, clicked to select nothing where Escape leaves the road selected.
EMPTY_GROUND = r.ViewportFrac(0.9, 0.08)
F = {"scene": None}


def build_follow():
    docs_capture.scenes.new_stage()
    F["scene"] = roads_scenes.slip_road(FOLLOW_MAIN_POINTS_M, FOLLOW_SLIP_POINTS_M)


def scene_point(point_m):
    def at(rn):
        return r.World(roads_scenes.ed.world_point(point_m))
    return at


def dragged_point(rn):
    """The main road's point nearest where the scene put it: the build may have re-laid the road."""
    return r.World(roads_scenes.nearest_point(F["scene"].road("main"), roads_scenes.ed.world_point(DRAGGED_POINT_M))[1])


def main_point_selected():
    addresses = mr.selection()
    unreal.log(f"[docs_capture] selection {addresses}")
    return len(addresses) == 1 and "/P#" in addresses[0]


def dragged_target(scene):
    return roads_scenes.ed.world_point(DRAGGED_POINT_M) + unreal.Vector(0.0, -DRAG_NORTH_CM, 0.0)


follow_drag = mr.GizmoDrag({"scene": roads_scenes.PointHandle(F, roads_scenes.ed.world_point(DRAGGED_POINT_M))},
                           "main", True, "y", dragged_target)


follow = [
    r.call(build_follow),
    *mr.enter(),
    *mr.view(mr.VIEW_SCHEMATIC),
    r.camera(*cameras.top(FOLLOW_CENTRE, FOLLOW_FRAME_CM), settle=10),
    r.click(scene_point(MAIN_CLICK_M)),
    r.wait(8),
    *mr.open_spline_mode(),
    r.describe_hit(dragged_point),
    r.click(dragged_point),
    r.wait(8),
    # Where the first click selects the road again rather than its point, a second click takes the point.
    r.when(lambda: not main_point_selected(), r.click(dragged_point)),
    r.wait(8),
    r.check(main_point_selected, "the click did not select the main road's point west of the slip road"),
    r.gizmo(True),
    r.jump(REST),
    r.wait(6),
    r.record("follow", "window"),
    r.wait(6),
    r.move(follow_drag.grab, frames=GLIDE_FRAMES),
    r.press(),
    r.wait(3),
    r.move(follow_drag.at(1.0), frames=DRAG_FRAMES),
    r.wait(HOLD_FRAMES),
    r.release(),
    r.gizmo(False),
    *roads_scenes.calm_end(EMPTY_GROUND),
    r.jump(REST),
    r.wait(END_FRAMES),
    r.stop(),
]


r.run([
    r.window(),
    r.call(build),
    *mr.enter(),
    r.camera(*cameras.top(roads_scenes.ed.world_point(OVERVIEW_CENTRE_M), OVERVIEW_FRAME_CM), settle=10),
    *mr.view(mr.VIEW_SCHEMATIC),
    *mr.select_road(S, "side"),
    *mr.open_spline_mode(),
    r.click(middle_point),
    r.wait(8),
    r.check(point_selected, "the click did not select the side road's middle point"),
    r.jump(REST),
    r.wait(6),
    r.still("overview"),
    co.mark("overview",
            co.Callout(on_side(REFERENCE_LINE_AT_CM), side="right"),
            co.Callout(middle_point, side="left"),
            co.Callout(tangent_handle, side="right"),
            co.Callout(joined_end, side="right"),
            co.Callout(r.Text("Spline", tab=mr.PANEL_TAB, index=SELECTION_HEADER), side="right")),
    *follow,
], out_dir=OUT_DIR, name=NAME, deliver=[
    r.picture("overview", "img/roads/spline-mode-overview.png", crop="panel+viewport"),
    r.video("follow", "img/roads/spline-mode-follow.mp4", crop="panel+viewport"),
])
