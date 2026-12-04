"""The picture of profiles/AttributeProfile.md (shot list: docs/capture/shots/profiles/AttributeProfile.json).

The Content Browser's right-click menu, Meta Road > Attribute Profile: the Pick Parent Class window opens (a dialog),
taken alone and cancelled, so no asset is made.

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

from docs_capture import metaroad as mr

NAME = "AttributeProfile"
OUT_DIR = r.default_out_dir(os.path.join(CAPTURE_ROOT, "out", NAME))
CATEGORY = "Meta Road"
ENTRY = "Attribute Profile"
DIALOG = "Pick Parent Class"
CANCEL = "Cancel"
DIALOG_FRAMES = 120          # the class tree fills after the window opens


def expect_dialog(open_):
    """Fails the board unless the Pick Parent Class dialog is open (open_) or gone."""
    def step(rn):
        if (rn.ed.modal_window() == DIALOG) != open_:
            raise CaptureError(f"the {DIALOG} window {'did not open' if open_ else 'is still open'}: "
                               f"{rn.ed.modal_window()!r}")
        return
        yield
    return step


r.run([
    r.window(),
    *pw.open_content_browser(),
    *pw.open_meta_road_menu(CATEGORY),
    r.move(pw.into_submenu(CATEGORY, ENTRY), frames=10),
    r.click(r.Text(ENTRY), opens_window=True),
    r.wait(DIALOG_FRAMES),
    expect_dialog(True),
    r.jump((0, 0)),
    r.wait(5),
    r.still("pick_parent", r.Window(DIALOG)),
    r.click(r.Text(CANCEL)),
    r.wait(pw.CLOSE_FRAMES),
    expect_dialog(False),
], out_dir=OUT_DIR, name=NAME, deliver=[
    r.picture("pick_parent", "img/profiles/attribute-profile-pick-parent.png", crop="dialog"),
])
