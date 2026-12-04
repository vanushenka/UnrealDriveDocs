"""Performance (misc/Performance.md): Project Settings at Plugins > MetaRoad Editor, scrolled to its Performance
category. Project Settings opens as a tab of the main window, so the picture is the window.
Run through capture.py (docs/capture/README.md); output: DOCS_CAPTURE_OUT, else docs/capture/out/<name>.
"""

import importlib
import os
import sys

CAPTURE_ROOT = os.environ.get("DOCS_CAPTURE_ROOT") or os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(CAPTURE_ROOT, "py"))
import docs_capture.ue
import docs_capture.runner
import docs_capture.scenes
import docs_capture.cameras
import docs_capture.metaroad
for module in (docs_capture.ue, docs_capture.runner, docs_capture.scenes, docs_capture.cameras, docs_capture.metaroad):
    importlib.reload(module)   # Several boards run in one editor: each reloads the library.
from docs_capture import scenes
from docs_capture import metaroad as mr
from docs_capture import runner as r
from docs_capture.ue import CaptureError, Editor

NAME = "Performance"
OUT_DIR = r.default_out_dir(os.path.join(CAPTURE_ROOT, "out", NAME))

SETTINGS_TAB_ID = "ProjectSettings"
SETTINGS = "Project Settings"            # the tab's label
FIRST_ITEM = "Description"               # the section list's first item: where the wheel scrolls the list
SECTION = "MetaRoad Editor"              # Plugins > MetaRoad Editor
CATEGORY_ROW = "Enable View LOD"         # the Performance category's first row
NOTCHES_MAX = 80                         # wheel notches a search may take before it fails
SCROLL_FRAMES = 3                        # frames after each notch
SETTINGS_PANE = (0.6, 0.6)               # a point of the settings pane, as fractions of the tab
TITLE_BAR = (800.0, 10.0)                # the pointer parked on the main window's title bar for the still


def scroll_until(text, at):
    """Wheels the list under `at` (resolved once, before it scrolls) a notch at a time until `text` shows in the tab."""
    def step(rn):
        point = r.resolve(at, rn)
        for _ in range(NOTCHES_MAX):
            if rn.ed.find_text(text, SETTINGS) is not None:
                return
            yield from r.wheel(-1, point)(rn)
            for _ in range(SCROLL_FRAMES):
                yield
        raise CaptureError(f"'{text}' did not come into {SETTINGS} after {NOTCHES_MAX} notches")
    return step


def close_settings():
    """On finish, green or red: Project Settings is a tab of the main window, which the host's layout would keep for
    the next board, behind the level's tab where visible_tabs() does not see it: brought to the front, then closed."""
    editor = Editor()
    editor.open_tab(SETTINGS_TAB_ID)
    editor.close_tab(SETTINGS)


def settings_pane(rn):
    x, y, w, h = rn.ed.tab_rect(SETTINGS)
    return (x + w * SETTINGS_PANE[0], y + h * SETTINGS_PANE[1])


r.run([
    r.window(),
    r.call(scenes.new_stage),
    *mr.enter(),
    r.open_tab(SETTINGS_TAB_ID),
    r.wait(30),
    scroll_until(SECTION, r.Text(FIRST_ITEM, tab=SETTINGS)),
    r.click(r.Text(SECTION, tab=SETTINGS)),
    r.wait(30),
    scroll_until(CATEGORY_ROW, settings_pane),
    r.jump(TITLE_BAR),
    r.wait(10),
    r.still("settings"),
], out_dir=OUT_DIR, name=NAME, on_finish=[close_settings], deliver=[
    r.picture("settings", "img/bake/performance-settings.png", crop="window"),
])
