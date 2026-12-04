"""The pictures of getting-started/QuickStartConnect.md (shot list: docs/capture/shots/start/QuickStartConnect.json).

The road of Quick Start: Your First Road drawn again, a second road drawn by clicks a few metres past its end; its end
picked and dragged by the move gizmo onto the first road's end (recorded); a third road drawn towards the first road's
side, its end picked and dragged with Space held onto the first road's line (recorded), and the Junction tool that
opens on release accepted. Top camera, schematic view; the result from three-quarter view in the Preview view.

Run through capture.py (docs/capture/README.md); output: DOCS_CAPTURE_OUT, else docs/capture/out/<name>.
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
import quick_start_scenes
for module in (docs_capture.ue, docs_capture.runner, docs_capture.scenes, docs_capture.cameras, docs_capture.metaroad,
               docs_capture.callouts, quick_start_scenes):
    importlib.reload(module)   # Several boards run in one editor: each reloads the library.
from docs_capture import callouts as co
from docs_capture import cameras
from docs_capture import metaroad as mr
from docs_capture import runner as r
import quick_start_scenes as qs

NAME = "QuickStartConnect"
OUT_DIR = r.default_out_dir(os.path.join(CAPTURE_ROOT, "out", NAME))
FIRST, SECOND, THIRD = "road 1", "road 2", "road 3"

P = mr.PANEL_TAB
SPACE = "SpaceBar"
# The result's frame round the first and the third road: wide enough that the first road's ends stay in it.
RESULT_MARGIN = 1.0

B = qs.Board()
counts = {}


def remember_junctions():
    counts["junctions"] = mr.junction_count(B.S)


def joined():
    return mr.junction_count(B.S) == counts["junctions"] + 1


def first_road_line(scene):
    """Where the third road's line meets the first road's line."""
    end = scene.end_location(THIRD, True)
    return unreal.Vector(end.x, scene.end_location(FIRST, True).y, end.z)


# The second road's first end onto the first road's last end, by the gizmo's x arrow; the third road's last end onto
# the first road's line, by its y arrow.
ends_drag = mr.GizmoDrag(B.S, SECOND, False, "x", lambda scene: scene.end_location(FIRST, True))
t_drag = mr.GizmoDrag(B.S, THIRD, True, "y", first_road_line)


def start_drag(drag, first_fraction, frames):
    """Glide to the gizmo's arrow, press, and carry the end part of the way."""
    return [r.move(drag.grab, frames=14), r.press(), r.wait(4), r.move(drag.at(first_fraction), frames=frames)]


r.run([
    r.window(),
    B.stage(),
    *mr.enter(),
    *mr.view(mr.VIEW_SCHEMATIC),
    B.top(qs.TOP_THREE_ROADS),
    # The road of the first quick start.
    *B.draw(FIRST, qs.ROAD_1),
    # Step 1: a second road from a few metres past its end, Create New Actor; step 2 opens Edit > Spline on it.
    *B.draw(SECOND, qs.ROAD_2),
    *mr.open_tile(qs.EDIT_PALETTE, qs.SPLINE_TILE),
    *B.fresh(),
    # The two roads framed close, nothing selected: both in their zones' colours, no hint of a selected road.
    *B.deselect(),
    r.camera(cameras.top_of(B.S, roads=[FIRST, SECOND]), settle=10),
    qs.park(),
    qs.wait_seconds(qs.TOAST_SECONDS),
    r.still("second-road"),
    # Steps 2-3: the second road selected again, its end picked and dragged onto the first road's end (recorded).
    *B.select_road(SECOND),
    qs.park(),
    r.call(remember_junctions),
    r.record("ends", "window"),
    *mr.click_end(B.S, SECOND, False),
    *start_drag(ends_drag, 0.8, 40),
    r.move(ends_drag.at(1.0), frames=16, ease="out"),
    r.wait(24),                 # Held over the bar until it turns green.
    r.release(),
    r.wait(24),
    r.stop(),
    r.check(joined, "the second road's end was not joined to the first road's"),
    # Steps 4-6: a third road towards the first road's side; its end picked and dragged with Space onto the first
    # road's line (recorded).
    B.top(qs.TOP_THREE_ROADS),
    *B.draw(THIRD, qs.ROAD_3),
    *mr.open_spline_mode(),
    qs.park(),
    r.record("t", "window"),
    *mr.click_end(B.S, THIRD, True),
    *start_drag(t_drag, 0.35, 20),
    r.key_down(SPACE),
    r.wait(10),
    r.move(t_drag.at(1.0), frames=30, ease="out"),
    r.wait(24),                 # The hint reads "T-junction", the junction to be outlined in green.
    r.release(),
    r.wait(8),
    r.key_up(SPACE),
    r.wait(30),
    r.stop(),
    # Step 7: the Junction tool opened by the release over the T, Accept and Cancel at the bottom of the viewport.
    r.check(r.text_visible(qs.ACCEPT), "the Junction tool did not open with Accept in the viewport's bar"),
    B.top(qs.TOP_T),
    *B.fresh(),
    qs.park(),
    qs.wait_seconds(qs.TOAST_SECONDS),
    r.still("accept"),
    co.mark("accept", co.Callout(r.Text(qs.ACCEPT), side="above", box=True)),
    *B.accept(),
    # Steps 8-9: the T let go of (no cut lines across its seams, no key hint), every MetaRoad actor selected, Preview,
    # the selection's outline off.
    *B.let_go(qs.ROAD_1_LANE, qs.GROUND_T),
    *B.result_view(),
    # Framed on the T's roads, the first road whole: the second road's far bend may leave the frame.
    B.three_quarter([FIRST, THIRD], margin=RESULT_MARGIN),
    *B.fresh(),
    qs.park(),
    qs.wait_seconds(qs.TOAST_SECONDS),
    r.still("result"),
    r.selection_outline(True),
    *mr.view(mr.VIEW_SCHEMATIC),
], out_dir=OUT_DIR, name=NAME, deliver=[
    r.picture("second-road", "img/start/quick-start-connect-second-road.png"),
    r.video("ends", "img/start/quick-start-connect-ends.mp4"),
    r.video("t", "img/start/quick-start-connect-t.mp4"),
    r.picture("accept", "img/start/quick-start-connect-accept.png"),
    r.picture("result", "img/start/quick-start-connect-result.png", crop="viewport"),
])
