"""The pictures of editing/WidthMode.md (shot list: docs/capture/shots/roads/WidthMode.json).

A straight two-way road of 40 m, two driving lanes and a sidewalk each side, lane 1 with width keys 350 cm at 0 m, 450 cm
at 20 m and 350 cm at 40 m set through the plugin's library; Edit > Width, the road selected, lane 1 clicked on its
outer edge and then its key at 20 m, as a person does it. Top camera, schematic view, the mode panel and the viewport.

width-mode-drag-followers, width-mode-drag-this-lane-only: road A and road B of 40 m in line, joined end to end, each on
an actor of its own; lane 1 of road A has a width key at the joint. Road A selected, Edit > Width, the lane and then
the key clicked, the key dragged 1.5 m outward by the move gizmo's arrow -- the second time with Space held.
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
import roads_modes_scenes
for module in (docs_capture.ue, docs_capture.runner, docs_capture.scenes, docs_capture.cameras, docs_capture.metaroad,
               docs_capture.callouts, roads_scenes, roads_modes_scenes):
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
FRAME_CM = 3700.0
REST = r.ViewportFrac(0.98, 0.97)
# Where the pointer rests in a video: drawn there, it must cover neither the road nor the key overlay at the
# viewport's bottom right.
VIDEO_REST = r.ViewportFrac(0.75, 0.9)
# The callouts (station cm, cm right of the reference line): the outer edge of lane -1 (unselected), the first width
# key of lane 1 on its outer edge; the overlay's and the Selection panel's titles.
UNSELECTED_EDGE_AT = (1000.0, -roads_scenes.LANE_WIDTH_CM)
FIRST_KEY_AT = OVERVIEW_KEYS[0]
OVERLAY_TITLE = "Width Key"
SELECTION_TITLE = "Width Key 1"
# The panel's title text spans its whole row: its disc goes in the empty row right of the words (window px from the
# row's centre), not past the panel's edge onto the viewport.
SELECTION_DISC_OFFSET = (-60.0, 0.0)
# Disc 1 sits on the edge line it names (window px from the point on the edge).
UNSELECTED_EDGE_DISC_OFFSET = (0.0, 0.0)
S = {"scene": None}


def build():
    docs_capture.scenes.new_stage()
    roads = roads_modes_scenes.straight_road()
    for s_cm, width_cm in OVERVIEW_KEYS:
        roads_scenes.ed.done(roads_scenes.LIB.set_width_key(roads["road"], SPAN, LANE, s_cm, width_cm),
                             f"width key at {s_cm}")
    S["scene"] = roads_scenes.finish(roads)


def selected_key(rn):
    # Lane 1's outer edge stands its width right of the reference line; at the key at 20 m the edge is flat, so the
    # same point is on the edge (the first click) and on the key's handle (the second).
    s_cm, width_cm = OVERVIEW_KEYS[SELECTED_KEY]
    return r.World(roads_scenes.station(S["scene"].road("road"), s_cm, width_cm))


def on_road(place):
    def at(rn):
        return r.World(roads_scenes.station(S["scene"].road("road"), *place))
    return at


def log_selection():
    unreal.log(f"[docs_capture] selection {mr.selection()}")


def key_selected(station_m):
    """A check: a width key at this station (whole metres) is what is selected."""
    def predicate():
        addresses = mr.selection()
        unreal.log(f"[docs_capture] selection {addresses}")
        return any(address.endswith(f"width@{station_m:.0f}") for address in addresses)
    return r.check(predicate, f"the width key at {station_m:.0f} m is not selected")


# -- the drag videos: road A's width key at its far end, where road B carries the lane on -------------------------------

# Road A's lane 1 has a key at its far end (the joint), the lane's own width.
JOINT_S = roads_scenes.ROAD_LENGTH_M * roads_scenes.CM
KEY_WIDTH_CM = roads_scenes.LANE_WIDTH_CM
# The lane is clicked on its outer edge this far before the key (cm), then the key itself.
LANE_CLICK_BEFORE_KEY_CM = 800.0
# The key dragged outward this far (cm).
DRAG_OUT_CM = 150.0
# The joint framed this wide (cm): the last metres of road A and the first of road B.
DRAG_FRAME_CM = 3000.0
GLIDE_FRAMES = 20
DRAG_FRAMES = 36
HOLD_FRAMES = 15
END_FRAMES = 30
DRAG_KEY = "SpaceBar"
D = {"scene": None}


def drag_scene():
    docs_capture.scenes.new_stage()
    roads = roads_modes_scenes.two_roads_joined()
    roads_scenes.ed.done(roads_scenes.LIB.set_width_key(roads["A"], SPAN, LANE, JOINT_S, KEY_WIDTH_CM),
                         "width key at the joint")
    D["scene"] = roads_scenes.finish(roads)


def on_road_a(s_cm, right_cm):
    def at(rn):
        return r.World(roads_scenes.station(D["scene"].road("A"), s_cm, right_cm))
    return at


class _KeyHandle:
    """mr.GizmoDrag's scene for the key: its 'end' is the key's handle on the lane's outer edge, where the gizmo stands."""

    def end_location(self, road, high_s):
        return roads_scenes.station(D["scene"].road("A"), JOINT_S, KEY_WIDTH_CM)


def width_drag(name, this_lane_only):
    """Road A's lane, then its key at the joint, clicked; the key dragged outward by the gizmo's arrow across the road,
    with the drag key held from the press to the release when `this_lane_only`."""
    drag = mr.GizmoDrag({"scene": _KeyHandle()}, "A", True, "y",
                        lambda scene: roads_scenes.station(D["scene"].road("A"), JOINT_S, KEY_WIDTH_CM + DRAG_OUT_CM))
    held = [r.key_down(DRAG_KEY)] if this_lane_only else []
    let_go = [r.wait(3), r.key_up(DRAG_KEY)] if this_lane_only else []
    return [
        r.call(drag_scene),
        r.camera(*cameras.top((0.0, 0.0, 0.0), DRAG_FRAME_CM), settle=10),
        # A new level leaves the Meta Road mode: on again.
        *mr.enter(),
        *mr.view(mr.VIEW_SCHEMATIC),
        *mr.select_road(D, "A"),
        # The road actor's move gizmo takes a click before the lane under it does: hidden until the key holds it.
        r.gizmo(False),
        *mr.open_tile(mr.EDIT_PALETTE, WIDTH_TILE),
        r.click(on_road_a(JOINT_S - LANE_CLICK_BEFORE_KEY_CM, KEY_WIDTH_CM)),
        r.wait(8),
        r.click(on_road_a(JOINT_S, KEY_WIDTH_CM)),
        r.wait(8),
        key_selected(JOINT_S / roads_scenes.CM),
        r.gizmo(True),
        r.jump(VIDEO_REST),
        r.wait(6),
        r.record(name, "window"),
        r.wait(6),
        r.move(drag.grab, frames=GLIDE_FRAMES),
        r.press(),
        *held,
        r.wait(3),
        r.move(drag.at(1.0), frames=DRAG_FRAMES),
        r.wait(HOLD_FRAMES),
        r.release(),
        *let_go,
        r.wait(HOLD_FRAMES),
        # The gizmo would stand over the joint the last second is about.
        r.gizmo(False),
        r.move(VIDEO_REST, frames=GLIDE_FRAMES),
        r.wait(END_FRAMES),
        r.stop(),
    ]


r.run([
    r.window(),
    r.call(build),
    *mr.enter(),
    r.camera(*cameras.top((0.0, 0.0, 0.0), FRAME_CM), settle=10),
    *mr.view(mr.VIEW_SCHEMATIC),
    *mr.select_road(S, "road"),
    # The road actor's move gizmo takes a click before the lane under it does.
    r.gizmo(False),
    *mr.open_tile(mr.EDIT_PALETTE, WIDTH_TILE),
    r.click(selected_key),
    r.wait(8),
    r.call(log_selection),
    r.click(selected_key),
    r.wait(8),
    key_selected(OVERVIEW_KEYS[SELECTED_KEY][0] / roads_scenes.CM),
    r.jump(REST),
    r.wait(6),
    r.still("overview"),
    co.mark("overview",
            co.Callout(on_road(UNSELECTED_EDGE_AT), offset=UNSELECTED_EDGE_DISC_OFFSET),
            co.Callout(on_road(FIRST_KEY_AT), side="left"),
            co.Callout(selected_key, side="below"),
            co.Callout(r.Text(OVERLAY_TITLE), side="left"),
            co.Callout(r.Text(SELECTION_TITLE, tab=mr.PANEL_TAB), offset=SELECTION_DISC_OFFSET)),
    *width_drag("followers", this_lane_only=False),
    *width_drag("this-lane-only", this_lane_only=True),
], out_dir=OUT_DIR, name=NAME, deliver=[
    r.picture("overview", "img/roads/width-mode-overview.png", crop="panel+viewport"),
    r.video("followers", "img/roads/width-mode-drag-followers.mp4", crop="panel+viewport"),
    r.video("this-lane-only", "img/roads/width-mode-drag-this-lane-only.mp4", crop="panel+viewport"),
])
