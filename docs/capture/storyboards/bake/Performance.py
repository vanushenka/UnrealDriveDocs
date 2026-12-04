"""Performance (misc/Performance.md): a grid of streets and crossings from far above in the Schematic, Enable View LOD
off and on, side by side (the settings at their defaults; the camera beyond Visualization Simplify Distance from every
road, so with the LOD on each road draws its fills only); then Project Settings at Plugins > MetaRoad Editor, scrolled
to its Performance category, the picture cut round that group's rows.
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
import docs_capture.callouts
importlib.reload(docs_capture.callouts)
import math
import unreal
from docs_capture import callouts as co
from docs_capture import cameras, scenes
from docs_capture import metaroad as mr
from docs_capture import runner as r
from docs_capture.ue import CaptureError, Editor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bake_scenes
importlib.reload(bake_scenes)
import bake_scenes as bs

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
LAST_ROW = "Visualization Simplify World Per Pixel"
# The frame reaches from the category's header, a row above its first setting, to the value boxes' right end: window
# pixels from the labels' left edge (the 1600 x 900 window's layout: labels in the left column, values in the right).
# The header's own text block spans the whole row, so it cannot bound the frame.
HEADER_ROW_PX = 27.0
VALUE_COLUMN_END_PX = 615.0
FRAME_PAD_PX = 16

# -- the levels: a grid of streets crossing, seen from straight above -------------------------------------------------
EDITOR_SETTINGS = "/Script/MetaRoadEditor.MetaRoadEditorSettings"
# The shipped Performance values the picture shows (MetaRoadEditorSettings.h); a host set otherwise fails the board.
DEFAULTS = {"VisualizationSimplifyDistance": 40000.0, "VisualizationCullDistance": 150000.0}
GRID_X_M = (-300.0, -180.0, -60.0, 60.0, 180.0, 300.0)   # the north-south streets
GRID_Y_M = (-180.0, -60.0, 60.0, 180.0)                  # the east-west streets
GRID_PAST_M = 60.0          # how far each street runs past the last crossing
GRID_LANES_EACH_WAY = 2
# The camera's height above the ground: every road's bounds stay beyond the simplify distance (400 m) -- a block's
# street of 120 m has a bounds radius of about 61 m, the nearest one stands 60 m off the camera's foot -- and inside the
# cull distance (1.5 km), so with the LOD on every road is simplified and none culled.
VIEW_HEIGHT_M = 480.0
LOD_FRAMES = 20             # frames after the switch before a still
S = {"scene": None}


def _street_name(axis, line, index):
    return f"{axis}{line}_{index}"


def build_grid():
    """Every street cut at the crossings into blocks, the blocks laid on one actor, a junction made at each crossing over
    the four block ends there."""
    scenes.new_stage()
    roads = []
    sides = scenes.street(lanes_each_way=GRID_LANES_EACH_WAY)
    xs = [GRID_X_M[0] - GRID_PAST_M] + list(GRID_X_M) + [GRID_X_M[-1] + GRID_PAST_M]
    ys = [GRID_Y_M[0] - GRID_PAST_M] + list(GRID_Y_M) + [GRID_Y_M[-1] + GRID_PAST_M]
    for line, y in enumerate(GRID_Y_M):
        for i in range(len(xs) - 1):
            roads.append((_street_name("h", line, i), [(xs[i], y), (xs[i + 1], y)], sides))
    for line, x in enumerate(GRID_X_M):
        for j in range(len(ys) - 1):
            roads.append((_street_name("v", line, j), [(x, ys[j]), (x, ys[j + 1])], sides))

    def join(made, world):
        for line_y in range(len(GRID_Y_M)):
            for line_x in range(len(GRID_X_M)):
                # The crossing of street h<line_y> and v<line_x>: block i of the east-west street ends there at its high
                # end, block i + 1 starts there; the same along the north-south street.
                i, j = line_x + 1, line_y + 1
                scenes.make_junction(made, world, [
                    (_street_name("h", line_y, i - 1), True), (_street_name("h", line_y, i), False),
                    (_street_name("v", line_x, j - 1), True), (_street_name("v", line_x, j), False)])
    S["scene"] = scenes.lay_roads(roads, join=join)


def grid_camera():
    width_cm = VIEW_HEIGHT_M * scenes.CM * cameras.SUBJECT_FILL * 2.0 * math.tan(math.radians(cameras.FOV_DEG) / 2.0)
    return cameras.top(unreal.Vector(0.0, 0.0, 0.0), width_cm)


def view_lod(enabled):
    def step(rn):
        bs.editor_settings(EDITOR_SETTINGS, bEnableViewLOD=enabled)
        for _ in range(LOD_FRAMES):
            yield
    return step


def at_defaults():
    settings = unreal.get_default_object(unreal.load_class(None, EDITOR_SETTINGS))
    found = {name: settings.get_editor_property(name) for name in DEFAULTS}
    unreal.log(f"[docs_capture] Performance settings: {found}")
    return all(abs(found[name] - value) < 0.5 for name, value in DEFAULTS.items())


def _label_rect(rn, label):
    rect = rn.ed.find_text(label, SETTINGS)
    if rect is None:
        raise CaptureError(f"no text {label!r} in {SETTINGS}")
    return rect


def category_header(rn):
    """The category header's left end: a row above the first setting's label."""
    x, y, _, _ = _label_rect(rn, CATEGORY_ROW)
    return (x, y - HEADER_ROW_PX)


def value_column_end(rn):
    """The last setting's value box, its right end."""
    x, y, _, h = _label_rect(rn, LAST_ROW)
    return (x + VALUE_COLUMN_END_PX, y + h)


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
    r.call(build_grid),
    r.check(at_defaults, "the host's Performance settings are not the shipped defaults"),
    *mr.enter(),
    r.camera(grid_camera, settle=10),
    *mr.view(mr.VIEW_SCHEMATIC),
    r.jump(r.ViewportFrac(0.99, 0.99)),
    view_lod(False),
    r.still("lod_off"),
    view_lod(True),
    r.still("lod_on"),
    r.call(scenes.new_stage),
    r.open_tab(SETTINGS_TAB_ID),
    r.wait(30),
    scroll_until(SECTION, r.Text(FIRST_ITEM, tab=SETTINGS)),
    r.click(r.Text(SECTION, tab=SETTINGS)),
    r.wait(30),
    scroll_until(CATEGORY_ROW, settings_pane),
    r.jump(TITLE_BAR),
    r.wait(10),
    r.still("settings"),
    co.frame("settings", co.Around(category_header, value_column_end),
             pad=FRAME_PAD_PX),
], out_dir=OUT_DIR, name=NAME, on_finish=[close_settings, bs.restore_settings], deliver=[
    r.side_by_side(["lod_off", "lod_on"], "img/bake/performance-levels.png", crop="viewport"),
    r.picture("settings", "img/bake/performance-settings.png", crop="frame"),
])
