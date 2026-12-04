"""The pictures of junctions/ConnectByDragging.md (shot list: docs/capture/shots/junctions/ConnectByDragging.json).

Each picture gets its scene, built in a new unsaved level; a road is selected, Edit > Spline opened and an end point
clicked as a person does it, then the end is dragged with an arrow of the move gizmo, Space held where the shot says.
Top camera, schematic view, the mode panel and the viewport.

Run through capture.py (or in the editor: py "<this file>"); output: DOCS_CAPTURE_OUT, else docs/capture/out/<name>.
"""

import importlib
import os
import sys

import unreal

CAPTURE_ROOT = os.environ.get("DOCS_CAPTURE_ROOT") or os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(CAPTURE_ROOT, "py"))

import docs_capture.ue
import docs_capture.runner
import docs_capture.scenes
import docs_capture.cameras
import docs_capture.metaroad
for module in (docs_capture.ue, docs_capture.runner, docs_capture.scenes, docs_capture.cameras, docs_capture.metaroad):
    importlib.reload(module)   # Re-running in the same editor picks up edits.
from docs_capture import cameras, scenes
from docs_capture import metaroad as mr
from docs_capture import runner as r

NAME = "ConnectByDragging"
OUT_DIR = r.default_out_dir(os.path.join(CAPTURE_ROOT, "out", NAME))
WINDOW_SIZE = (1600, 900)
SPACE = "SpaceBar"
CM = 100.0

# Half a street of the scenes: one lane and its sidewalk.
HALF_STREET_M = scenes.LANE_M + scenes.SIDEWALK_M
# A crossing's end is dragged this far past the crossed street's reference line: past its far edge (half a street) by
# more than the dragged street's own width (two halves).
CROSSING_PAST_M = 3 * HALF_STREET_M + 2.5
# A slip road lands between the main road's near edge and the middle of its near lane (the slip scene has no sidewalk).
SLIP_LANDING_NORTH_M = -0.75 * scenes.LANE_M
# The feeder's end is dragged this far towards the main road for the targets still.
TARGETS_DRAG_M = 5.0

S = {"scene": None}
counts = {}


def build(scene_function):
    def make():
        scenes.new_stage()
        S["scene"] = scene_function(OUT_DIR)
        counts["junctions"] = mr.junction_count(S)
    return r.call(make)


def joined():
    return mr.junction_count(S) == counts["junctions"] + 1


def start_drag(drag, first_fraction, frames):
    """Glide to the gizmo's arrow, press, and carry the end part of the way."""
    return [r.move(drag.grab, frames=14), r.press(), r.wait(4), r.move(drag.at(first_fraction), frames=frames)]


# -- the end-to-end join ----------------------------------------------------------------------------------------------

ends_drag = mr.GizmoDrag(S, "A", True, "x", lambda scene: scene.end_location("B", False))
ends = [
    build(scenes.two_roads),
    *mr.enter(),
    r.camera(cameras.top_of(S), settle=10),
    *mr.select_road(S, "A"),
    *mr.open_spline_mode(),
    r.record("connect-drag-ends", "window"),
    *mr.click_end(S, "A", True),
    *start_drag(ends_drag, 0.8, 40),
    r.move(ends_drag.at(1.0), frames=16, ease="out"),
    r.wait(24),                 # Held over the bar until it snaps and turns green.
    r.release(),
    r.wait(24),
    r.stop(),
    r.check(joined, "road A's end was not joined to road B's"),
]


# -- the T-junction ---------------------------------------------------------------------------------------------------

def main_reference_line(scene):
    """Where the side road's line meets the main road's reference line."""
    end = scene.end_location("side", True)
    return unreal.Vector(end.x, scene.end_location("main", False).y, end.z)


t_drag = mr.GizmoDrag(S, "side", True, "y", main_reference_line)
t_junction = [
    build(scenes.t_junction_open),
    *mr.enter(),
    r.camera(cameras.top_of(S), settle=10),
    *mr.select_road(S, "side"),
    *mr.open_spline_mode(),
    r.record("connect-drag-t", "window"),
    *mr.click_end(S, "side", True),
    *start_drag(t_drag, 0.35, 20),
    r.key_down(SPACE),
    r.wait(10),
    r.move(t_drag.at(1.0), frames=30, ease="out"),
    r.wait(24),
    r.release(),
    r.wait(8),
    r.key_up(SPACE),
    r.wait(30),
    r.stop(),
    r.check(r.text_visible(mr.ACCEPT_BUTTON, mr.PANEL_TAB), "the Junction tool did not open with Accept"),
    r.click(r.Text(mr.ACCEPT_BUTTON, tab=mr.PANEL_TAB)),
    r.wait(10),
]


# -- the crossing -----------------------------------------------------------------------------------------------------

def past_the_main_road(scene):
    on_line = main_reference_line(scene)
    end = scene.end_location("side", True)
    direction = (on_line - end).normal()
    return on_line + direction * (CROSSING_PAST_M * CM)


crossing_drag = mr.GizmoDrag(S, "side", True, "y", past_the_main_road)
# The share of the drag at which the end reaches the main road's reference line, where the hint reads "T-junction".
CROSSING_AT_LINE = (scenes.GAP_M + HALF_STREET_M) / (scenes.GAP_M + HALF_STREET_M + CROSSING_PAST_M)
crossing = [
    build(scenes.crossing_open),
    *mr.enter(),
    r.camera(cameras.top_of(S), settle=10),
    *mr.select_road(S, "side"),
    *mr.open_spline_mode(),
    r.record("connect-drag-crossing", "window"),
    *mr.click_end(S, "side", True),
    *start_drag(crossing_drag, 0.2, 14),
    r.key_down(SPACE),
    r.wait(8),
    r.move(crossing_drag.at(CROSSING_AT_LINE), frames=24),
    r.wait(14),                 # The hint reads "T-junction" over the road.
    r.move(crossing_drag.at(1.0), frames=24, ease="out"),
    r.wait(22),                 # Past the far edge: "Crossing".
    r.release(),
    r.wait(8),
    r.key_up(SPACE),
    r.wait(30),
    r.stop(),
    r.check(r.text_visible(mr.ACCEPT_BUTTON, mr.PANEL_TAB), "the Junction tool did not open with Accept"),
    r.click(r.Text(mr.ACCEPT_BUTTON, tab=mr.PANEL_TAB)),
    r.wait(10),
]


# -- the slip road ----------------------------------------------------------------------------------------------------

def slip_landing(scene):
    end = scene.end_location("slip", True)
    return unreal.Vector(end.x, -SLIP_LANDING_NORTH_M * CM, end.z)


slip_drag = mr.GizmoDrag(S, "slip", True, "y", slip_landing)
slip = [
    build(scenes.slip_road_open),
    *mr.enter(),
    r.camera(cameras.top_of(S), settle=10),
    *mr.select_road(S, "slip"),
    *mr.open_spline_mode(),
    r.record("connect-drag-slip", "window"),
    *mr.click_end(S, "slip", True),
    *start_drag(slip_drag, 0.35, 20),
    r.key_down(SPACE),
    r.wait(10),
    r.move(slip_drag.at(1.0), frames=30, ease="out"),
    r.wait(24),
    r.release(),
    r.wait(8),
    r.key_up(SPACE),
    r.wait(30),
    r.stop(),
    r.check(r.text_visible(mr.ACCEPT_BUTTON, mr.PANEL_TAB), "the Junction tool did not open with Accept"),
    r.click(r.Text(mr.ACCEPT_BUTTON, tab=mr.PANEL_TAB)),
    r.wait(10),
]


# -- the targets offered during a drag (a still) ----------------------------------------------------------------------

def towards_main_west_end(scene):
    end = scene.end_location("C", True)
    return unreal.Vector(end.x + TARGETS_DRAG_M * CM, end.y, end.z)


built_t_drag = mr.GizmoDrag(S, "side", True, "y", main_reference_line)
targets_drag = mr.GizmoDrag(S, "C", True, "x", towards_main_west_end)
targets = [
    build(scenes.t_junction_and_feeder),
    *mr.enter(),
    r.camera(cameras.top_of(S), settle=10),
    # The T is joined and built first, as in connect-drag-t, not recorded.
    *mr.select_end(S, "side", True),
    *start_drag(built_t_drag, 0.35, 10),
    r.key_down(SPACE),
    r.move(built_t_drag.at(1.0), frames=14),
    r.wait(10),
    r.release(),
    r.wait(4),
    r.key_up(SPACE),
    r.wait(10),
    r.click(r.Text(mr.ACCEPT_BUTTON, tab=mr.PANEL_TAB)),
    r.wait(20),
    r.check(joined, "the T-junction was not made"),
    *mr.select_road(S, "C"),
    *mr.open_spline_mode(),
    *mr.click_end(S, "C", True),
    *start_drag(targets_drag, 1.0, 24),
    r.wait(20),
    r.still("connect-drag-targets", "window"),   # Taken with the mouse button still down.
    r.release(),
    r.wait(4),
]


r.run(
    [r.window(*WINDOW_SIZE)] + ends + t_junction + crossing + slip + targets,
    out_dir=OUT_DIR, name=NAME,
    deliver=[
        r.video("connect-drag-ends", "img/junctions/connect-drag-ends.mp4"),
        r.video("connect-drag-t", "img/junctions/connect-drag-t.mp4"),
        r.video("connect-drag-crossing", "img/junctions/connect-drag-crossing.mp4"),
        r.video("connect-drag-slip", "img/junctions/connect-drag-slip.mp4"),
        r.picture("connect-drag-targets", "img/junctions/connect-drag-targets.png", pointer=True),
    ])
