"""The pictures of profiles/PolygonProfile.md (shot list: docs/capture/shots/profiles/PolygonProfile.json).

The shipped Road Polygon Profile TurnRight open in its editor; a click on the arrow's fill makes it the active shape and
fills Details: the window alone.

The video polygon-profile-add-hole.mp4: a new Road Polygon Profile (never saved) with one square polygon, added by the
canvas's Add Polygon; recorded, a right-click on its fill, Add Hole in Polygon 0, and one point of the
new hole dragged outward. The editor's window is put inside the main window, so the recording holds its menu.

Run through capture.py (or in the editor: py "<this file>"); output: DOCS_CAPTURE_OUT, else docs/capture/out/<name>.
"""

import importlib
import os
import sys

CAPTURE_ROOT = os.environ.get("DOCS_CAPTURE_ROOT") or os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(CAPTURE_ROOT, "py"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import unreal

import docs_capture.ue
import docs_capture.runner
import docs_capture.metaroad
import docs_capture.callouts
import profile_windows
for module in (docs_capture.ue, docs_capture.runner, docs_capture.metaroad, docs_capture.callouts, profile_windows):
    importlib.reload(module)   # Several boards run in one editor: each reloads the library.
from docs_capture import metaroad as mr
from docs_capture import runner as r
import profile_windows as pw

NAME = "PolygonProfile"
OUT_DIR = r.default_out_dir(os.path.join(CAPTURE_ROOT, "out", NAME))
ASSET = pw.PROFILES + "/Arrows/TurnRight"

OPENED_STILL = "opened"
# A point of the arrow's head, where its fill is, as a fraction of the editor's window (the canvas is framed the same
# way every time the editor opens).
FILL_AT = (0.352, 0.43)


def activate(editor):
    def fill(rn):
        x, y, w, h = editor.rect(rn, OPENED_STILL)
        return (x + w * FILL_AT[0], y + h * FILL_AT[1])
    return [*pw.editor_still(editor, OPENED_STILL), r.click(fill), r.wait(10)]


# -- the add-hole video --------------------------------------------------------------------------------------------------

HOLE_RECORDING = "add-hole"
# The new profile's name, as the Content Browser names a new one.
NEW_PROFILE = "NewRoadPolygonProfile"
# The editor's window in the video: the video's width at 1:1, so the menu's text keeps its pixels.
HOLE_WINDOW = (1280, 720)
# A point surely on the canvas (the left part of the window, below the toolbar), as a fraction of the window: where
# the canvas widget is looked up.
CANVAS_PROBE = (0.3, 0.55)
CANVAS_WIDGET = "SPolygonCanvas"
# The canvas's Add Polygon makes a square and fits the view to it: its box grown by 30 % on each side fills the canvas's
# smaller side, the square in the canvas's centre.
FIT_GROWTH = 1.3
# Add Hole makes a square half as wide as its polygon, centred on the click.
HOLE_OF_POLYGON = 0.5
# The hole's point dragged (its upper right one), and how far outward, as a fraction of the hole's half side: it stays
# inside the polygon (whose half side is twice the hole's).
DRAG_OUTWARD = 0.6
# Where the pointer rests when the recording starts, from the square's centre in pixels (left of and below it).
REST_OFFSET = (-260.0, 150.0)
MENU_FRAMES = 14
SETTLE_FRAMES = 18


class Canvas:
    """The new profile's canvas, measured once its editor's window is placed: the square's centre and the size of the
    hole Add Hole makes there."""

    def __init__(self):
        self.center = None
        self.hole_half = None

    def measure(self):
        def step(rn):
            w, h = HOLE_WINDOW
            x, y, cw, ch = pw.widget_at(rn, w * CANVAS_PROBE[0], h * CANVAS_PROBE[1], CANVAS_WIDGET)
            self.center = (x + cw / 2, y + ch / 2)
            polygon_half = min(cw, ch) / FIT_GROWTH / 2
            self.hole_half = polygon_half * HOLE_OF_POLYGON
            unreal.log(f"[docs_capture] canvas ({x}, {y}, {cw} x {ch}); hole half side {self.hole_half:.0f} px")
            return
            yield
        return step

    def at(self, dx, dy):
        """A position (dx, dy) pixels from the square's centre, once measured."""
        return lambda rn: (self.center[0] + dx, self.center[1] + dy)

    def hole_point(self, outward=0.0):
        """The hole's upper right point, moved `outward` of its half side away from the centre."""
        return lambda rn: (self.center[0] + self.hole_half * (1 + outward),
                           self.center[1] - self.hole_half * (1 + outward))


def add_hole_steps():
    make, path = pw.new_asset(NEW_PROFILE, unreal.RoadPolygonProfile, unreal.RoadPolygonProfileFactory())
    editor = pw.AssetEditor(path)
    canvas = Canvas()
    centre = canvas.at(0, 0)
    return [
        make,
        editor.open(),
        pw.place_window(editor, *HOLE_WINDOW),
        canvas.measure(),
        # The scene: one square polygon.
        r.click(centre, button="right"), r.wait(MENU_FRAMES),
        r.click(r.Text("Add Polygon")), r.wait(MENU_FRAMES),
        r.jump(canvas.at(*REST_OFFSET)), r.wait(SETTLE_FRAMES),
        # The gesture.
        r.record(HOLE_RECORDING, editor.window),
        r.wait(5),
        r.click(centre, button="right", frames=18), r.wait(MENU_FRAMES),
        r.move(r.Text("Add Hole in Polygon 0"), frames=16), r.wait(6),
        r.click(), r.wait(SETTLE_FRAMES),
        r.move(canvas.hole_point(), frames=18), r.wait(4),
        r.press(), r.move(canvas.hole_point(DRAG_OUTWARD), frames=28), r.wait(4), r.release(),
        r.wait(SETTLE_FRAMES),
        r.stop(),
        editor.close(),
    ]


still_steps, still_picture = pw.editor_steps(ASSET, "img/profiles/polygon-profile-editor.png", in_editor=activate)
r.run([r.window(), *mr.enter(), *still_steps, *add_hole_steps()], out_dir=OUT_DIR, name=NAME,
      deliver=[still_picture, r.video(HOLE_RECORDING, "img/profiles/polygon-profile-add-hole.mp4", crop="dialog")])
