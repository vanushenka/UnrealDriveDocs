import importlib, os, sys

CAPTURE_ROOT = os.environ.get("DOCS_CAPTURE_ROOT") or os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(CAPTURE_ROOT, "py"))
import docs_capture.ue, docs_capture.runner, docs_capture.scenes, docs_capture.cameras, docs_capture.metaroad
import docs_capture.callouts
for module in (docs_capture.ue, docs_capture.runner, docs_capture.scenes, docs_capture.cameras, docs_capture.metaroad,
               docs_capture.callouts):
    importlib.reload(module)   # Several boards run in one editor: each reloads the library.
import unreal
from docs_capture import cameras, scenes
from docs_capture import callouts as co
from docs_capture import metaroad as mr
from docs_capture import runner as r
from docs_capture.ue import CaptureError, Editor

# The pictures of integrations/AiAgents: the right-click menu of a selected road with Copy Address (Utils), and Editor
# Preferences > Plugins > MetaRoad MCP. The menu is caught open in a window still (a menu is pasted in at its place)
# and closed with Escape; the preferences open as a window of their own, its section list is scrolled with the wheel
# until MetaRoad MCP shows, the window is taken alone and its tab closed. The picture is cut to the Server group's three
# rows: the section's description above them is a sentence the window's width cuts with an ellipsis.

NAME = "AiAgents"
OUT_DIR = r.default_out_dir(os.path.join(CAPTURE_ROOT, "out", NAME))
S = {"scene": None}

COPY_ADDRESS = "Copy Address"
# Where along the main road the right-click lands: east of the side road, so the menu, which opens down and to the
# right of the pointer, covers neither the side road nor the junction.
CLICK_ALONG = 0.75
MENU_FRAMES = 15
PREFERENCES_TAB = "EditorSettings"
PREFERENCES_TITLE = "Editor Preferences"
MCP_SECTION = "MetaRoad MCP"
# The preferences' section list: its left column, at this many window pixels from the left of the tab's content and
# halfway down it. The wheel turns there in steps of SCROLL_NOTCHES, at most MAX_SCROLLS times.
SECTION_LIST_X = 100
SCROLL_NOTCHES = 3
MAX_SCROLLS = 40
SCROLL_FRAMES = 3
# The cut: the Server group from its header to its last row, right to the end of the Port box (this many window pixels
# right of the start of the rows' names; the value column starts about 520 px right of them in the window's own size).
# The header's text block stretches across the pane: its top-left corner is the anchor.
SERVER_GROUP = "Server"
AUTO_START = "Auto Start"
LAST_ROW = "Register Tools in Epic's Toolset Registry"
PORT_BOX_END_RIGHT_OF_NAMES = 650
SETTINGS_FRAME_PAD = 12       # Small: the section's description stands just above the header.


def build():
    scenes.new_stage()
    S["scene"] = scenes.t_junction()


def along_main(fraction):
    def at(rn):
        spline = S["scene"].road("main")
        distance = spline.get_spline_length() * fraction
        return r.World(spline.get_location_at_distance_along_spline(distance, unreal.SplineCoordinateSpace.WORLD))
    return at


def expect_window(title, present):
    """Fails the board unless a window of its own titled `title` is open (present) or gone (not present)."""
    def step(rn):
        if any(title in line for line in rn.ed.other_windows()) != present:
            raise CaptureError(f"the {title} window {'did not open' if present else 'is still open'}: "
                               f"{rn.ed.other_windows()}")
        return
        yield
    return step


def scroll_list_to(text, tab):
    """Turns the wheel over the tab's section list until `text` shows in the tab, then one step further so it stands
    clear of the list's lower edge."""
    def step(rn):
        for _ in range(MAX_SCROLLS):
            x, y, w, h = rn.ed.tab_rect(tab)
            at = (x + SECTION_LIST_X, y + h / 2.0)
            found = rn.ed.find_text(text, tab, 0) is not None
            rn.ed.wheel(at[0], at[1], -SCROLL_NOTCHES)
            for _ in range(SCROLL_FRAMES):
                yield
            if found:
                return
        raise CaptureError(f"{text!r} did not show in {tab!r} after {MAX_SCROLLS} turns of the wheel")
    return step


def port_box_end(rn):
    """The right end of the Port box, at the height of the first row."""
    rect = rn.ed.find_text(AUTO_START, PREFERENCES_TITLE, 0)
    if rect is None:
        raise CaptureError(f"no row {AUTO_START!r} in {PREFERENCES_TITLE}")
    return (rect[0] + PORT_BOX_END_RIGHT_OF_NAMES, rect[1] + rect[3] / 2.0)


def server_corner(rn):
    """The Server group header's top-left corner."""
    rect = rn.ed.find_text(SERVER_GROUP, PREFERENCES_TITLE, 0)
    if rect is None:
        raise CaptureError(f"no group {SERVER_GROUP!r} in {PREFERENCES_TITLE}")
    return (rect[0], rect[1])


def close_preferences():
    """The preferences' tab, closed when the board ends however it ends: a window left open fails the next board."""
    editor = Editor()
    if PREFERENCES_TITLE in editor.visible_tabs():
        editor.close_tab(PREFERENCES_TITLE)


r.run([
    r.window(),
    r.call(build),
    *mr.enter(),
    *mr.view(mr.VIEW_SCHEMATIC),
    r.camera(cameras.top_of(S, margin=1.2), settle=10),
    *mr.select_road(S, "main"),
    r.click(along_main(CLICK_ALONG), button="right"),
    r.wait(MENU_FRAMES),
    r.move(r.Text(COPY_ADDRESS), frames=10),
    r.wait(10),
    r.still("copy_address"),
    co.mark("copy_address", co.Callout(r.Text(COPY_ADDRESS), side="right")),
    r.tap("Escape"),
    r.wait(10),
    r.open_tab(PREFERENCES_TAB),
    r.wait(20),
    expect_window(PREFERENCES_TITLE, True),
    scroll_list_to(MCP_SECTION, PREFERENCES_TITLE),
    r.click(r.Text(MCP_SECTION, tab=PREFERENCES_TITLE)),
    r.wait(20),
    r.jump((0, 0)),
    r.wait(5),
    r.still("settings", r.Window(PREFERENCES_TITLE)),
    co.frame("settings", co.Around(server_corner, r.Text(LAST_ROW, tab=PREFERENCES_TITLE), port_box_end),
             pad=SETTINGS_FRAME_PAD),
    r.close_tabs(PREFERENCES_TITLE),
    r.wait(10),
    expect_window(PREFERENCES_TITLE, False),
], out_dir=OUT_DIR, name=NAME, on_finish=[close_preferences], deliver=[
    r.picture("copy_address", "img/integrations/ai-agents-copy-address.png", crop="viewport"),
    r.picture("settings", "img/integrations/ai-agents-settings.png", crop="frame"),
])
