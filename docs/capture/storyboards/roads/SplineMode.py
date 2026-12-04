"""The pictures of editing/SplineMode.md (shot list: docs/capture/shots/roads/SplineMode.json).

A T-junction with sidewalks, its side road of three points; Edit > Spline, the side road selected and its middle point
clicked, as a person does it. Top camera, schematic view, the mode panel and the viewport.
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
SIDE_POINTS_M = [(0.0, -22.0), (0.0, -15.0), (0.0, 2.0)]
MIDDLE_POINT = 1
# The framing: the side road and the junction's edge, with a margin round them.
FRAME_MARGIN = 1.1
FRAMED_ROADS = ["side"]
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


r.run([
    r.window(),
    r.call(build),
    *mr.enter(),
    r.camera(cameras.top_of(S, margin=FRAME_MARGIN, roads=FRAMED_ROADS), settle=10),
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
], out_dir=OUT_DIR, name=NAME, deliver=[
    r.picture("overview", "img/roads/spline-mode-overview.png", crop="panel+viewport"),
])
