"""The picture of profiles/Profiles.md (shot list: docs/capture/shots/profiles/Profiles.json).

The Content Browser docked again, a right-click on an empty spot of its asset view, the pointer resting on Meta Road:
its submenu lists the six MetaRoad asset kinds. The menu stands over the main window, so the picture is a window still
(the `window` crop), the callout on Meta Road.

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

NAME = "Profiles"
OUT_DIR = r.default_out_dir(os.path.join(CAPTURE_ROOT, "out", NAME))
CATEGORY = "Meta Road"

r.run([
    r.window(),
    *pw.open_content_browser(),
    *pw.open_meta_road_menu(CATEGORY),
    r.still("add_menu"),
    co.mark("add_menu", co.Callout(r.Text(CATEGORY), box=True)),
    r.tap("Escape"),
    r.wait(pw.MENU_FRAMES),
], out_dir=OUT_DIR, name=NAME, deliver=[
    r.picture("add_menu", "img/profiles/profiles-add-menu.png", crop="window"),
])
