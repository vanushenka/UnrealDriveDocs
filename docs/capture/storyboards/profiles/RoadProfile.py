"""The picture of profiles/RoadProfile.md (shot list: docs/capture/shots/profiles/RoadProfile.json).

The shipped Road Profile 2_Lanes+Borders open in its editor, view Edit (the view it opens in); the first right lane
clicked in the preview, so its properties fill Details; callouts on the Edit / Preview switch, the selected lane and
Details. The preview looks straight down on a road running up the screen, its reference line through the middle: the
right lanes lie right of it, the first one just right of the middle.

Run through capture.py (or in the editor: py "<this file>"); output: DOCS_CAPTURE_OUT, else docs/capture/out/<name>.
"""

import importlib
import os
import sys

CAPTURE_ROOT = os.environ.get("DOCS_CAPTURE_ROOT") or os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(CAPTURE_ROOT, "py"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import docs_capture.ue
import docs_capture.runner
import docs_capture.metaroad
import docs_capture.callouts
import profile_windows
for module in (docs_capture.ue, docs_capture.runner, docs_capture.metaroad, docs_capture.callouts, profile_windows):
    importlib.reload(module)   # Several boards run in one editor: each reloads the library.
import unreal
from docs_capture import callouts as co
from docs_capture import runner as r
from docs_capture.ue import CaptureError
import profile_windows as pw

NAME = "RoadProfile"
OUT_DIR = r.default_out_dir(os.path.join(CAPTURE_ROOT, "out", NAME))
ASSET = pw.PROFILES + "/RoadProfiles/2_Lanes+Borders"

OPENED_STILL = "opened"            # the window as it opens: where its viewport is
VIEWPORT_PROBE = (0.3, 0.5)        # a point of the preview viewport (fractions of the window): it fills the left part
FIRST_RIGHT_LANE = 0.03            # from the viewport's middle to the right, a fraction of its width: inside the first lane
SWITCH_LABEL = "Edit"              # the view switch's text; the menu bar's Edit stands above it
TOOLBAR_DEPTH_PX = 150             # the menu bar and the toolbar lie within this of the window's top
DETAILS_LABEL = "Details"
# The picture: the window from its toolbar's view switch down to below the road, its whole width (the menu bar, the
# empty bottom of the preview and the status bar left out, which keeps it under the window picture's size limit).
FRAME_BOTTOM = 0.78                # a fraction of the window's height, below the road the preview shows
LANE = {}


def find_lane(editor):
    def step(rn):
        x, y, w, h = editor.rect(rn, OPENED_STILL)
        vx, vy, vw, vh = pw.widget_at(rn, x + w * VIEWPORT_PROBE[0], y + h * VIEWPORT_PROBE[1], "SViewport")
        LANE["at"] = (vx + vw * (0.5 + FIRST_RIGHT_LANE), vy + vh * 0.5)
        unreal.log(f"[docs_capture] the preview viewport {vx, vy, vw, vh}, the lane clicked at {LANE['at']}")
        return
        yield
    return step


def view_switch(editor):
    """The view switch's text: of the window's texts reading Edit near its top, the lowest (the toolbar's)."""
    def position(rn):
        x, y, w, h = editor.rect(rn, pw.EDITOR_STILL)
        found = []
        for index in range(6):
            rect = rn.ed.find_text(SWITCH_LABEL, "", index)
            if rect is None:
                break
            if x <= rect[0] < x + w and y <= rect[1] < y + TOOLBAR_DEPTH_PX:
                found.append(rect)
        if not found:
            raise CaptureError(f"no {SWITCH_LABEL!r} in the top of the window")
        tx, ty, tw, th = max(found, key=lambda rect: rect[1])
        return (tx + tw / 2.0, ty + th / 2.0)
    return position


def in_editor(editor):
    return [
        *pw.editor_still(editor, OPENED_STILL),
        find_lane(editor),
        r.click(lambda rn: LANE["at"]),
        r.wait(20),
    ]


def window_point(editor, fx, fy):
    def position(rn):
        x, y, w, h = editor.rect(rn, pw.EDITOR_STILL)
        return (x + w * fx, y + h * fy)
    return position


def frame(editor):
    return co.Around(view_switch(editor), window_point(editor, 0.0, FRAME_BOTTOM), window_point(editor, 1.0, FRAME_BOTTOM))


def callouts(editor):
    return [
        co.Callout(view_switch(editor), side="below"),
        co.Callout(lambda rn: LANE["at"], side="right"),
        co.Callout(r.Text(DETAILS_LABEL), side="above"),   # below it would cover the first row's header
    ]


pw.editor_board(NAME, OUT_DIR, ASSET, "img/profiles/road-profile-editor.png", in_editor=in_editor, callouts=callouts,
                frame=frame)
