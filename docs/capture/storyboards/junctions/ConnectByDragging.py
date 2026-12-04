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
import docs_capture.callouts
for module in (docs_capture.ue, docs_capture.runner, docs_capture.scenes, docs_capture.cameras, docs_capture.metaroad,
               docs_capture.callouts):
    importlib.reload(module)   # Re-running in the same editor picks up edits.
from docs_capture import cameras, scenes
from docs_capture import callouts as co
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

# Each picture is framed on where its gesture happens (top camera: a centre, cm east and north, and the width that fills
# 60 % of the viewport, cm), so a lane is about 40 px wide: the dragged end, the place it is let go and the hint all in
# the frame. North is the scenes' y; the world's y runs south (`on_ground`).
# The end-to-end join: the 10 m gap between the two ends and about 15 m of each road.
ENDS_FRAME = ((0.0, 0.0), 4000.0)
# The T: the side road's end, the main road it lands on and the T's outline.
T_FRAME = ((0.0, -600.0), 4500.0)
# The crossing: the end's way from short of the main road to past its far edge.
CROSSING_FRAME = ((0.0, 200.0), 4800.0)
# The slip road: its end, its way and where it lands on the main road's near lane.
SLIP_FRAME = ((-1200.0, -600.0), 4000.0)
# The targets: road C's dragged end, the main road's free end, its section boundary and the built T.
TARGETS_FRAME = ((-2400.0, -400.0), 4600.0)

# The targets still's callouts, in the order of the shot list. Places on the main road (cm, x east, y north): its free
# end, a lane arrow just inside that end (the south lane runs the way road C runs: white; the north lane runs against
# it: dimmed), the section boundary, a point on the built T's outline; and the drag hint. The discs sit off the road on
# empty ground, `offset` window pixels from the place they mark.
MAIN_WEST_END_CM = -scenes.ROAD_LENGTH_M * CM
ARROW_IN_CM = 80.0
LANE_MIDDLE_CM = 0.5 * scenes.LANE_M * CM
BOUNDARY_CM = MAIN_WEST_END_CM + scenes.SECTION_BOUNDARY_M * CM
OUTLINE_POINT_CM = (-800.0, -950.0)
DRAG_HINT = "Hold to join into another road: slip road, T-junction or crossing"


def ground(east_cm, north_cm):
    """A world location on the ground: the scenes lay north along the world's -y."""
    return unreal.Vector(east_cm, -north_cm, 0.0)


def on_ground(east_cm, north_cm):
    return r.World(ground(east_cm, north_cm))


def top(frame):
    (east_cm, north_cm), width_cm = frame
    return cameras.top(ground(east_cm, north_cm), width_cm)


TARGET_CALLOUTS = (
    co.Callout(on_ground(MAIN_WEST_END_CM, 0.0), offset=(-30, -102)),
    co.Callout(on_ground(MAIN_WEST_END_CM + ARROW_IN_CM, -LANE_MIDDLE_CM), offset=(0, 76)),
    co.Callout(on_ground(MAIN_WEST_END_CM + ARROW_IN_CM, LANE_MIDDLE_CM), offset=(30, -76)),
    co.Callout(on_ground(BOUNDARY_CM, 0.0), offset=(0, -102)),
    co.Callout(on_ground(*OUTLINE_POINT_CM)),
    co.Callout(r.Text(DRAG_HINT), side="right"),
)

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


def corrected(drag):
    """The pointer position that puts the dragged end on its target from where it stands now: the viewport turns the
    pointer's way into the end's way not quite one to one (a busy editor drops some of it), so a drag that has to land
    on a line or a lane ends with this short correction."""
    def position(rn):
        scene = S["scene"]
        target = drag.target(scene) if callable(drag.target) else drag.target
        end = rn.ed.world_to_window(scene.end_location(drag.road, drag.high_s))
        goal = rn.ed.world_to_window(target)
        x, y = rn.pointer
        return (x + goal[0] - end[0], y + goal[1] - end[1])
    return position


def land(drag, hold):
    """A short wait, the correction, and the end held where it landed."""
    return [r.wait(CORRECTION_WAIT_FRAMES), r.move(corrected(drag), frames=CORRECTION_FRAMES), r.wait(hold)]


CORRECTION_WAIT_FRAMES = 4
CORRECTION_FRAMES = 6


# A road is selected by a click this far back from the end it drags: its middle is outside the close frames.
SELECT_BACK_CM = 300.0


def select_near_end(road, high_s=True):
    """Clicks a road a few metres back from one end, as a person selects it there; checked: that road alone."""
    def at(rn):
        spline = S["scene"].road(road)
        length = spline.get_spline_length()
        distance = length - SELECT_BACK_CM if high_s else SELECT_BACK_CM
        return r.World(spline.get_location_at_distance_along_spline(distance, unreal.SplineCoordinateSpace.WORLD))

    def alone():
        addresses = mr.selection()
        if len(addresses) != 1 or "/P#" in addresses[0]:
            unreal.log_warning(f"[docs_capture] selection is {addresses}")
            return False
        return True
    return [r.click(at), r.wait(10), r.check(alone, f"the click did not select road {road} alone")]


def start_drag(drag, first_fraction, frames):
    """Glide to the gizmo's arrow, press, and carry the end part of the way."""
    return [r.move(drag.grab, frames=14), r.press(), r.wait(4), r.move(drag.at(first_fraction), frames=frames)]


# -- the end-to-end join ----------------------------------------------------------------------------------------------

ends_drag = mr.GizmoDrag(S, "A", True, "x", lambda scene: scene.end_location("B", False))
ends = [
    build(scenes.two_roads),
    *mr.enter(),
    r.camera(*top(ENDS_FRAME), settle=10),
    *mr.select_road(S, "A"),
    *mr.open_spline_mode(),
    r.record("connect-drag-ends", "window"),
    *mr.click_end(S, "A", True),
    *start_drag(ends_drag, 0.8, 40),
    r.move(ends_drag.at(1.0), frames=16, ease="out"),
    *land(ends_drag, 14),       # Held over the bar until it snaps and turns green.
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
    r.camera(*top(T_FRAME), settle=10),
    *select_near_end("side"),
    *mr.open_spline_mode(),
    r.record("connect-drag-t", "window"),
    *mr.click_end(S, "side", True),
    *start_drag(t_drag, 0.35, 20),
    r.key_down(SPACE),
    r.wait(10),
    r.move(t_drag.at(1.0), frames=30, ease="out"),
    *land(t_drag, 26),          # Held on the line: the hint reads "T-junction".
    r.release(),
    r.wait(8),
    r.key_up(SPACE),
    r.wait(18),
    r.stop(),
    r.check(r.text_visible(mr.ACCEPT_BUTTON), "the Junction tool did not open with Accept"),
    r.click(r.Text(mr.ACCEPT_BUTTON)),
    r.wait(10),
]


# -- the crossing -----------------------------------------------------------------------------------------------------

def past_the_main_road(scene):
    """Read from the side road's far end, which stays put while its near end is dragged (and corrected)."""
    on_line = main_reference_line(scene)
    start = scene.end_location("side", False)
    direction = (on_line - start).normal()
    return on_line + direction * (CROSSING_PAST_M * CM)


crossing_drag = mr.GizmoDrag(S, "side", True, "y", past_the_main_road)
# The share of the drag at which the end reaches the main road's reference line, where the hint reads "T-junction".
CROSSING_AT_LINE = (scenes.GAP_M + HALF_STREET_M) / (scenes.GAP_M + HALF_STREET_M + CROSSING_PAST_M)
crossing = [
    build(scenes.crossing_open),
    *mr.enter(),
    r.camera(*top(CROSSING_FRAME), settle=10),
    *select_near_end("side"),
    *mr.open_spline_mode(),
    r.record("connect-drag-crossing", "window"),
    *mr.click_end(S, "side", True),
    *start_drag(crossing_drag, 0.2, 14),
    r.key_down(SPACE),
    r.wait(8),
    r.move(crossing_drag.at(CROSSING_AT_LINE), frames=24),
    r.wait(14),                 # The hint reads "T-junction" over the road.
    r.move(crossing_drag.at(1.0), frames=24, ease="out"),
    *land(crossing_drag, 12),   # Past the far edge: "Crossing".
    r.release(),
    r.wait(8),
    r.key_up(SPACE),
    r.wait(16),                 # Shorter than the others: the video's limit is 8 s with the encoder's final hold.
    r.stop(),
    r.check(r.text_visible(mr.ACCEPT_BUTTON), "the Junction tool did not open with Accept"),
    r.click(r.Text(mr.ACCEPT_BUTTON)),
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
    r.camera(*top(SLIP_FRAME), settle=10),
    *select_near_end("slip"),
    *mr.open_spline_mode(),
    r.record("connect-drag-slip", "window"),
    *mr.click_end(S, "slip", True),
    *start_drag(slip_drag, 0.35, 20),
    r.key_down(SPACE),
    r.wait(10),
    r.move(slip_drag.at(1.0), frames=30, ease="out"),
    *land(slip_drag, 14),
    r.release(),
    r.wait(8),
    r.key_up(SPACE),
    r.wait(30),
    r.stop(),
    r.check(r.text_visible(mr.ACCEPT_BUTTON), "the Junction tool did not open with Accept"),
    r.click(r.Text(mr.ACCEPT_BUTTON)),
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
    r.camera(*top(TARGETS_FRAME), settle=10),
    # The T is joined and built first, as in connect-drag-t, not recorded.
    *select_near_end("side"),
    *mr.open_spline_mode(),
    *mr.click_end(S, "side", True),
    *start_drag(built_t_drag, 0.35, 10),
    r.key_down(SPACE),
    r.move(built_t_drag.at(1.0), frames=14),
    *land(built_t_drag, 10),
    r.release(),
    r.wait(4),
    r.key_up(SPACE),
    r.wait(10),
    r.click(r.Text(mr.ACCEPT_BUTTON)),
    r.wait(20),
    r.check(joined, "the T-junction was not made"),
    *select_near_end("C"),
    *mr.open_spline_mode(),
    *mr.click_end(S, "C", True),
    *start_drag(targets_drag, 1.0, 24),
    r.wait(20),
    # Taken with the mouse button still down, the gizmo's arrow under the pointer carrying road C's end.
    r.still("connect-drag-targets", "window", gizmo=True),
    co.mark("connect-drag-targets", *TARGET_CALLOUTS),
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
