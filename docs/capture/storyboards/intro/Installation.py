"""The picture of introduction/Installation.md that a script can take (shot list: docs/capture/shots/intro/Installation.json).

An empty new level, as a project has before its first road, in the default Selection Mode: the mode list of the level
editor's toolbar opened by a click, the pointer resting on Meta Road so it is highlighted.

  img/intro/installation-mode-list.png   the toolbar's corner with the mode list open, its callouts on the list's button and
                                         on the Meta Road entry
  img/intro/installation-plugins.png     the Plugins window (Edit > Plugins) filtered to MetaRoad, its callouts on the
                                         search field and the plugin's tick box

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
from docs_capture.ue import CaptureError

NAME = "Installation"
OUT_DIR = r.default_out_dir(os.path.join(CAPTURE_ROOT, "out", NAME))
# The toolbar's mode list reads the active mode; its entries read the modes' short names.
DEFAULT_MODE = "Selection Mode"
META_ROAD_ENTRY = "Meta Road"
# The list's button reaches past its label: the mode's icon on the left, the drop-down arrow on the right (window pixels
# at scale 1).
BUTTON_ICON_PX = 26
BUTTON_ARROW_PX = 22
BUTTON_PAD_Y_PX = 4
MENU_FRAMES = 20
HOVER_FRAMES = 10
GROUND_CENTRE = unreal.Vector(0.0, 0.0, 0.0)
GROUND_WIDTH_CM = 4000.0

EDIT_MENU = "Edit"
PLUGINS_ENTRY = "Plugins"
PLUGINS_WINDOW = "Plugins"
PLUGIN_NAME = "MetaRoad"
PLUGINS_OPEN_FRAMES = 120
PLUGINS_FILTER_FRAMES = 60
# From the left end and top of the plugin's title in the list (window pixels at scale 1): a point in the search field's
# empty part right of the typed name, where its disc stands; the plugin's tick box, its disc on its left.
SEARCH_DISC_FROM_TITLE = (-220, -62)
TICK_FROM_TITLE = (-113, 31)
# The Plugins picture, from the same corner: from the search field's top (the window's tab row above it left out) and
# far enough left that the category list shows its names with their counts, down to the plugin row's links.
PLUGINS_FRAME_FROM_TITLE = ((-550, -58), (310, 70))
# The mode list picture: the toolbar's mode button with its disc on the left, down to the list's last entry and across
# its shortcut column; the disc's room left of the button (window pixels).
LAST_SHORTCUT = "SHIFT+9"
BUTTON_DISC_ROOM_PX = 40
# The Meta Road entry's disc stands right of the list: room for it past the shortcut column (window pixels).
ENTRY_DISC_ROOM_PX = 40

S = {"button": None}


def build():
    scenes.new_stage()


def remember_button(rn):
    """The mode list's button, found by its label before the list opens (the open list holds a Selection Mode entry
    too)."""
    found = rn.ed.find_text(DEFAULT_MODE)
    if found is None:
        raise CaptureError(f"the toolbar shows no mode list reading {DEFAULT_MODE!r}")
    S["button"] = found
    return
    yield


def button_corner(left):
    def at(rn):
        x, y, width, height = S["button"]
        if left:
            return (x - BUTTON_ICON_PX, y - BUTTON_PAD_Y_PX)
        return (x + width + BUTTON_ARROW_PX, y + height + BUTTON_PAD_Y_PX)
    return at


def from_plugin_title(dx, dy):
    def at(rn):
        x, y, width, height = rn.ed.find_text(PLUGIN_NAME)
        return (x + dx, y + dy)
    return at


def left_of_button_disc(rn):
    x, y = button_corner(True)(rn)
    return (x - BUTTON_DISC_ROOM_PX, y)


def right_of_entry_disc(rn):
    x, y, width, height = rn.ed.find_text(LAST_SHORTCUT)
    return (x + width + ENTRY_DISC_ROOM_PX, y)


def button_centre(rn):
    x, y, width, height = S["button"]
    return (x + width / 2.0, y + height / 2.0)


r.run([
    r.window(),
    r.call(build),
    *mr.enter(),
    # Straight down at the empty ground: no horizon, no sky.
    r.camera(*cameras.top(GROUND_CENTRE, GROUND_WIDTH_CM), settle=10),
    r.leave_mode(mr.MODE_ID, settle=20),
    remember_button,
    r.click(button_centre),
    r.wait(MENU_FRAMES),
    r.check(r.text_visible(META_ROAD_ENTRY), "the mode list shows no Meta Road entry"),
    r.move(r.Text(META_ROAD_ENTRY), frames=HOVER_FRAMES),
    r.wait(HOVER_FRAMES),
    r.still("mode_list"),
    co.mark("mode_list",
            co.Callout(co.Around(button_corner(True), button_corner(False)), box=True, side="left"),
            co.Callout(r.Text(META_ROAD_ENTRY), side="right")),
    co.frame("mode_list", co.Around(left_of_button_disc, r.Text(META_ROAD_ENTRY), right_of_entry_disc)),
    r.tap("Escape"),
    r.wait(MENU_FRAMES),
    r.click(r.Text(EDIT_MENU)),
    r.wait(MENU_FRAMES),
    r.click(r.Text(PLUGINS_ENTRY)),
    r.wait(PLUGINS_OPEN_FRAMES),
    # The Plugins window opens with its search field focused: typing filters the list.
    r.type_text(PLUGIN_NAME),
    r.wait(PLUGINS_FILTER_FRAMES),
    r.check(r.text_visible(PLUGIN_NAME), "the Plugins window shows no MetaRoad"),
    r.still("plugins", r.Window(PLUGINS_WINDOW)),
    co.mark("plugins",
            co.Callout(from_plugin_title(*SEARCH_DISC_FROM_TITLE), offset=(0, 0)),
            co.Callout(from_plugin_title(*TICK_FROM_TITLE))),
    co.frame("plugins", co.Around(from_plugin_title(*PLUGINS_FRAME_FROM_TITLE[0]),
                                  from_plugin_title(*PLUGINS_FRAME_FROM_TITLE[1]))),
    r.close_tabs(PLUGINS_WINDOW),
    r.wait(MENU_FRAMES),
], out_dir=OUT_DIR, name=NAME, deliver=[
    r.picture("mode_list", "img/intro/installation-mode-list.png", crop="frame", pointer=True),
    r.picture("plugins", "img/intro/installation-plugins.png", crop="frame"),
])
