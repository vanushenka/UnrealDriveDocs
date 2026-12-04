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
# The picture is the menu's lower part, its categories from Animation to World with Meta Road's submenu beside them: the
# whole menu is taller than the window, so a window picture would cut its top entries off. Window pixels from each
# label's text to the picture's edge: room for the numbered disc on the left, the submenu's own edge on the right, and
# the separator above Animation left out at the top.
FIRST_CATEGORY, LAST_CATEGORY, WIDEST_ITEM = "Animation", "World", "Road Polygon Profile"
LEFT_ROOM_PX, TOP_ROOM_PX, RIGHT_ROOM_PX, BOTTOM_ROOM_PX = 48.0, 6.0, 24.0, 10.0


def text_edge(label, dx_px, dy_px, right=False, bottom=False):
    """A point beside a text on screen: its left or right edge, top or bottom, moved by (dx_px, dy_px)."""
    def position(rn):
        rect = rn.ed.find_text(label, "")
        if rect is None:
            raise CaptureError(f"no text {label!r} on screen")
        x, y, w, h = rect
        scale = rn.ed.dpi_scale()
        return (x + (w if right else 0.0) + dx_px * scale, y + (h if bottom else 0.0) + dy_px * scale)
    return position


def menu_part():
    return co.Around(text_edge(CATEGORY, -LEFT_ROOM_PX, 0.0),
                     text_edge(FIRST_CATEGORY, 0.0, -TOP_ROOM_PX),
                     text_edge(WIDEST_ITEM, RIGHT_ROOM_PX, 0.0, right=True),
                     text_edge(LAST_CATEGORY, 0.0, BOTTOM_ROOM_PX, bottom=True))

r.run([
    r.window(),
    *pw.open_content_browser(),
    *pw.open_meta_road_menu(CATEGORY),
    r.still("add_menu"),
    co.frame("add_menu", menu_part(), pad=0),
    co.mark("add_menu", co.Callout(r.Text(CATEGORY), box=True)),
    r.tap("Escape"),
    r.wait(pw.MENU_FRAMES),
], out_dir=OUT_DIR, name=NAME, deliver=[
    r.picture("add_menu", "img/profiles/profiles-add-menu.png", crop="frame"),
])
