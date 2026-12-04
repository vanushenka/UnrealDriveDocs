"""The picture of concepts/RoadSnapshot.md (shot list: docs/capture/shots/concepts/RoadSnapshot.json).

The scene is the demo T-junction (scenes.t_junction); a plain straight road is not used, as a lone straight street laid
by script draws nothing in Schematic. The side road's free end is dragged a few metres with the move gizmo, which puts
the actor's snapshot out of date; the actor is then selected and the Details tab opened, whose Snapshot category shows
the Status row and the Update button.

  img/concepts/road-snapshot-details.png   the window with the Details tab: Snapshot's Status reading Out of date and
                                           Update, a callout on each. Details is a tab of the main window, not a window
                                           of its own: the picture is a frame round the Snapshot category.

Run through capture.py (docs/capture/README.md); output: DOCS_CAPTURE_OUT, else docs/capture/out/<name>.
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
    importlib.reload(module)   # Several boards run in one editor: each reloads the library.
from docs_capture import callouts as co
from docs_capture import cameras, scenes
from docs_capture import metaroad as mr
from docs_capture import runner as r

NAME = "RoadSnapshot"
OUT_DIR = r.default_out_dir(os.path.join(CAPTURE_ROOT, "out", NAME))
DETAILS_TAB_ID = "LevelEditorSelectionDetails"
DT = "Details"
STATUS = "Status"
OUT_OF_DATE = "Out of date"
UPDATE = "Update"
# The picture: the Snapshot category from its header down to its last row.
SNAPSHOT = "Snapshot"
LAST_ROW = "Surface Storage"
# The side road's free end is carried this share of the way towards the main street.
DRAG_SHARE = 0.4
DRAG_FRAMES = 30
DETAILS_FRAMES = 30
# Wheel notches a step and steps at most while the Details tab scrolls to the Snapshot category.
WHEEL_NOTCHES = 3
WHEEL_STEPS = 40
WHEEL_FRAMES = 3

S = {"scene": None, "free_high": None}


def build():
    scenes.new_stage()
    scene = scenes.t_junction()
    # The side road's free end is the one far from the junction at the origin.
    S["free_high"] = scene.end_location("side", True).length() > scene.end_location("side", False).length()
    S["scene"] = scene


def towards_main(scene):
    end = scene.end_location("side", S["free_high"])
    return unreal.Vector(end.x, end.y * (1.0 - DRAG_SHARE), end.z)


class FreeEndDrag(mr.GizmoDrag):
    """The side road's free end, known once the scene is built."""

    def _measure(self, rn):
        self.high_s = S["free_high"]
        super()._measure(rn)


drag = FreeEndDrag(S, "side", None, "y", towards_main)


def free_end(rn):
    return r.World(S["scene"].end_location("side", S["free_high"]))


def scroll_to_snapshot(rn):
    x, y, width, height = rn.ed.tab_rect(DT)
    for _ in range(WHEEL_STEPS):
        if rn.ed.find_text(STATUS, DT) is not None and rn.ed.find_text(UPDATE, DT) is not None:
            return
        rn.ed.wheel(x + width / 2.0, y + height / 2.0, -WHEEL_NOTCHES)
        for _ in range(WHEEL_FRAMES):
            yield
    raise docs_capture.ue.CaptureError("the Details tab shows no Snapshot Status and Update")


r.run([
    r.window(),
    r.call(build),
    *mr.enter(),
    *mr.view(mr.VIEW_SCHEMATIC),
    r.camera(cameras.top_of(S, margin=1.2), settle=10),
    *mr.select_road(S, "side"),
    *mr.open_spline_mode(),
    r.click(free_end),
    r.wait(mr.SELECT_FRAMES),
    r.move(drag.grab, frames=14),
    r.press(),
    r.wait(4),
    r.move(drag.at(1.0), frames=DRAG_FRAMES),
    r.release(),
    r.wait(DETAILS_FRAMES),
    r.open_tab(DETAILS_TAB_ID),
    *mr.select_actors(S),
    r.wait(DETAILS_FRAMES),
    scroll_to_snapshot,
    r.jump(r.ViewportFrac(0.9, 0.1)),
    r.wait(DETAILS_FRAMES),
    r.check(r.text_visible(OUT_OF_DATE, DT), "the snapshot's Status does not read Out of date"),
    r.still("details"),
    co.mark("details",
            co.Callout(r.Text(STATUS, tab=DT), side="right"),
            co.Callout(r.Text(UPDATE, tab=DT), side="right")),
    co.frame("details", co.Around(r.Text(SNAPSHOT, tab=DT), r.Text(LAST_ROW, tab=DT), r.Text(UPDATE, tab=DT))),
    r.close_tabs(DT),
], out_dir=OUT_DIR, name=NAME, deliver=[
    r.picture("details", "img/concepts/road-snapshot-details.png", crop="frame"),
])
