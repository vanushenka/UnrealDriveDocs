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
import roads_modes_scenes
for module in (docs_capture.ue, docs_capture.runner, docs_capture.scenes, docs_capture.cameras, docs_capture.metaroad,
               docs_capture.callouts, roads_scenes, roads_modes_scenes):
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
# Where the pointer rests in a video: drawn there, it must cover neither the road nor the key overlay at the
# viewport's bottom right.
VIDEO_REST = r.ViewportFrac(0.75, 0.9)
# The callouts (station cm, cm right of the reference line): the reference line, the centre lane where it has left
# the line, the first key; the overlay's title.
REFERENCE_LINE_AT = (1000.0, 0.0)
CENTRE_LANE_AT = (3000.0, 150.0)
FIRST_KEY_AT = OVERVIEW_KEYS[0]
OVERLAY_TITLE = "Offset Key"
S = {"scene": None}


def build():
    docs_capture.scenes.new_stage()
    roads = roads_modes_scenes.straight_road()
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


def key_selected(station_m):
    """A check: an offset key at this station (whole metres) is what is selected."""
    def predicate():
        addresses = mr.selection()
        unreal.log(f"[docs_capture] selection {addresses}")
        return any(address.endswith(f"offset@{station_m:.0f}") for address in addresses)
    return r.check(predicate, f"the offset key at {station_m:.0f} m is not selected")


# -- the drag video: a key added at 20 m and dragged to the right ------------------------------------------------------

VIDEO_KEYS = [(0.0, 0.0), (4000.0, 0.0)]
ADD_KEY_S_CM = 2000.0
DRAG_RIGHT_CM = 300.0
ADD_KEY_ITEM = "Add Key"
GLIDE_FRAMES = 14
MENU_FRAMES = 12
DRAG_FRAMES = 30
HOLD_FRAMES = 10
END_FRAMES = 20
V = {"scene": None}


def video_scene():
    docs_capture.scenes.new_stage()
    roads = roads_modes_scenes.straight_road()
    for s_cm, offset_cm in VIDEO_KEYS:
        roads_scenes.ed.done(roads_scenes.LIB.set_offset_key(roads["road"], s_cm, offset_cm), f"offset key at {s_cm}")
    V["scene"] = roads_scenes.finish(roads)


def on_video_road(s_cm, right_cm):
    def at(rn):
        return r.World(roads_scenes.station(V["scene"].road("road"), s_cm, right_cm))
    return at


class _NewKey:
    """mr.GizmoDrag's scene for the added key: its 'end' is the key on the center lane, where the gizmo stands."""

    def end_location(self, road, high_s):
        return roads_scenes.station(V["scene"].road("road"), ADD_KEY_S_CM, 0.0)


def drag_key():
    drag = mr.GizmoDrag({"scene": _NewKey()}, "road", True, "y",
                        lambda scene: roads_scenes.station(V["scene"].road("road"), ADD_KEY_S_CM, DRAG_RIGHT_CM))
    return [
        r.call(video_scene),
        r.camera(*cameras.top((0.0, 0.0, 0.0), FRAME_CM), settle=10),
        # A new level leaves the Meta Road mode: on again.
        *mr.enter(),
        *mr.view(mr.VIEW_SCHEMATIC),
        *mr.select_road(V, "road"),
        # The road actor's move gizmo takes a click before the lane under it does: hidden until the new key holds it.
        r.gizmo(False),
        *mr.open_tile(mr.EDIT_PALETTE, OFFSET_TILE),
        r.jump(VIDEO_REST),
        r.wait(6),
        r.record("drag-key", "window"),
        r.wait(6),
        r.click(on_video_road(ADD_KEY_S_CM, 0.0), button="right", frames=GLIDE_FRAMES),
        r.wait(MENU_FRAMES),
        r.click(r.Text(ADD_KEY_ITEM), frames=MENU_FRAMES),
        r.wait(MENU_FRAMES),
        key_selected(ADD_KEY_S_CM / roads_scenes.CM),
        r.gizmo(True),
        r.wait(3),
        r.move(drag.grab, frames=GLIDE_FRAMES),
        r.press(),
        r.wait(3),
        r.move(drag.at(1.0), frames=DRAG_FRAMES),
        r.wait(HOLD_FRAMES),
        r.release(),
        r.wait(HOLD_FRAMES),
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
    # The road actor's move gizmo takes a click before the key under it does.
    r.gizmo(False),
    *mr.open_tile(mr.EDIT_PALETTE, OFFSET_TILE),
    # The first click selects the road's centre lane (its keys are drawn from then on), the second its key there.
    r.click(selected_key),
    r.wait(20),
    r.call(log_selection),
    r.describe_hit(selected_key),
    r.click(selected_key),
    r.wait(8),
    key_selected(OVERVIEW_KEYS[SELECTED_KEY][0] / roads_scenes.CM),
    r.jump(REST),
    r.wait(6),
    r.still("overview"),
    co.mark("overview",
            co.Callout(on_road(REFERENCE_LINE_AT), side="above"),
            co.Callout(on_road(CENTRE_LANE_AT), side="below"),
            co.Callout(on_road(FIRST_KEY_AT), side="left"),
            co.Callout(selected_key, side="below"),
            co.Callout(r.Text(OVERLAY_TITLE), side="left")),
    *drag_key(),
], out_dir=OUT_DIR, name=NAME, deliver=[
    r.picture("overview", "img/roads/offset-mode-overview.png", crop="panel+viewport"),
    r.video("drag-key", "img/roads/offset-mode-drag-key.mp4", crop="panel+viewport"),
])
