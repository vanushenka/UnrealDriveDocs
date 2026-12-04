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

# The pictures of integrations/ZoneGraph: the ZoneGraph lanes of a built crossing, and Project Settings > Plugins >
# MetaRoad Editor, whose first group is Zone Graph, Lane to Zone Graph and its entry expanded by their arrows. Project Settings opens as a
# tab of the main window, not a window of its own: the picture is the main window with that tab in front. Its section
# list is scrolled with the wheel until MetaRoad Editor shows; the tab is closed when the board ends.
#
# Build > Build ZoneGraph is a menu item, and menus are not driven yet. The board asks the engine for the same build:
# with ZoneGraph's "Build ZoneGraph While Editing" on, the engine's ZoneGraph builds on its next tick once a ZoneShape
# is registered, and MetaRoad adds the roads' lanes to that build as it does to the menu's. The ZoneShape stands far off
# the scene; the setting is put back when the board ends (it is never saved). Show > Navigation is the viewport's show
# flag, turned on as a person turns it on from the keyboard (P in the level viewport: the graph makes its drawing only
# when a viewport's own flag is on) and off again at the end, its console variable holding it on meanwhile.
#
# The graph draws its lanes as thin translucent lines at the road's surface, in a blue close to the Preview's driving
# lanes: over the built roads they barely show. The picture is taken with the crossing's actors hidden in the editor for
# that one frame: the graph's zone outlines keep the crossing's shape, its lanes and turns read clearly.

NAME = "ZoneGraph"
OUT_DIR = r.default_out_dir(os.path.join(CAPTURE_ROOT, "out", NAME))
S = {"scene": None, "shape": None, "was": None}

FAR_OFF = unreal.Vector(150000.0, 150000.0, 0.0)   # Where the ZoneShape that starts the build stands, out of the frame.
BUILD_FRAMES = 30
SHOW_NAVIGATION = "ShowFlag.Navigation"
TOGGLE_NAVIGATION_KEY = "P"                         # The level viewport's Show > Navigation key.
# The junction and the start of its four arms. The graph's lanes fade with the camera's distance: the frame stays close.
JUNCTION_WIDTH_CM = 2400.0

SETTINGS_TAB = "ProjectSettings"
SETTINGS_TITLE = "Project Settings"
SECTION = "MetaRoad Editor"
LANE_TO_ZONE_GRAPH = "Lane to Zone Graph"
FIRST_ELEMENT = "Element 0"   # The map's one entry (Driving), expanded to show its tags.
FIRST_ELEMENT_KEY = "Key (Road Zone Type)"   # The entry's first row: shows when the entry is open.
CALL_BUILD_DONE = "Call Zone Graph Data Build Done"
LINK_SOURCE = "Zone Graph Link Source"
EXPANDER_LEFT_OF_NAME = 9     # The row's expander arrow, window pixels left of the start of the row's name.
# The settings' section list: its left column, at this many window pixels from the left of the tab's content and
# halfway down it. The wheel turns there in steps of SCROLL_NOTCHES, at most MAX_SCROLLS times.
SECTION_LIST_X = 100
SCROLL_NOTCHES = 3
MAX_SCROLLS = 40
SCROLL_FRAMES = 3
EXPAND_FRAMES = 15


def build():
    scenes.new_stage()
    S["scene"] = scenes.crossing()


# ZoneGraph's classes by their paths: the settings class is not exposed to Python by name.
SETTINGS_CLASS = "/Script/ZoneGraph.ZoneGraphSettings"
SHAPE_CLASS = "/Script/ZoneGraph.ZoneShape"
DATA_CLASS_NAME = "ZoneGraphData"
BUILD_WHILE_EDITING = "bBuildZoneGraphWhileEditing"


def _class(path):
    found = unreal.load_class(None, path)
    if found is None:
        raise CaptureError(f"no class {path}: is the ZoneGraph plugin enabled on the host?")
    return found


def _settings():
    return unreal.get_default_object(_class(SETTINGS_CLASS))


def _set_build_while_editing(value):
    _settings().set_editor_property(BUILD_WHILE_EDITING, value, unreal.PropertyAccessChangeNotifyMode.NEVER)


def build_zone_graph():
    S["was"] = _settings().get_editor_property(BUILD_WHILE_EDITING)
    _set_build_while_editing(True)
    actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    S["shape"] = actors.spawn_actor_from_class(_class(SHAPE_CLASS), FAR_OFF)
    actors.set_selected_level_actors([])


def zone_graph_built():
    datas = [a for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
             if a.get_class().get_name() == DATA_CLASS_NAME]
    unreal.log(f"[docs_capture] ZoneGraph data actors: {len(datas)}")
    return len(datas) > 0


def show_navigation(on):
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    unreal.SystemLibrary.execute_console_command(world, f"{SHOW_NAVIGATION} {1 if on else 2}")


def put_back():
    """The setting, the show flag and the settings' tab as they were, however the board ends: a window left open fails
    the next board."""
    editor = Editor()
    if SETTINGS_TITLE in editor.visible_tabs():
        editor.close_tab(SETTINGS_TITLE)
    show_navigation(False)
    if S["was"] is not None:
        _set_build_while_editing(S["was"])


def hide_roads(hidden):
    for actor in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
        if isinstance(actor, unreal.MetaRoad):
            actor.set_is_temporarily_hidden_in_editor(hidden)


def expander_of(name):
    """The expander arrow of the settings row called `name`, just left of its name."""
    def at(rn):
        rect = rn.ed.find_text(name, SETTINGS_TITLE, 0)
        if rect is None:
            raise CaptureError(f"no row {name!r} in {SETTINGS_TITLE}")
        return (rect[0] - EXPANDER_LEFT_OF_NAME, rect[1] + rect[3] / 2.0)
    return at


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


def expand(name, shown_when_open):
    """Opens the settings row `name` by its arrow unless `shown_when_open` already shows: the settings keep a row's
    expansion from one session to the next, and the arrow toggles it."""
    def step(rn):
        if rn.ed.find_text(shown_when_open, SETTINGS_TITLE, 0) is not None:
            return
        yield from r.click(expander_of(name))(rn)
        for _ in range(EXPAND_FRAMES):
            yield
    return step


def junction():
    return cameras.three_quarter(unreal.Vector(0.0, 0.0, 0.0), JUNCTION_WIDTH_CM)


r.run([
    r.window(),
    r.call(build),
    *mr.enter(),
    *mr.view(mr.VIEW_PREVIEW),
    r.call(build_zone_graph),
    r.wait(BUILD_FRAMES),
    r.check(zone_graph_built, "no ZoneGraphData after the build"),
    r.focus_viewport(),
    r.tap(TOGGLE_NAVIGATION_KEY),
    r.call(show_navigation, True),
    r.camera(junction, settle=10),
    r.call(hide_roads, True),
    r.wait(20),
    r.still("lanes"),
    r.call(hide_roads, False),
    r.focus_viewport(),
    r.tap(TOGGLE_NAVIGATION_KEY),
    r.wait(5),
    r.open_tab(SETTINGS_TAB),
    r.wait(20),
    scroll_list_to(SECTION, SETTINGS_TITLE),
    r.click(r.Text(SECTION, tab=SETTINGS_TITLE)),
    r.wait(20),
    expand(LANE_TO_ZONE_GRAPH, FIRST_ELEMENT),
    expand(FIRST_ELEMENT, FIRST_ELEMENT_KEY),
    r.jump((0, 0)),
    r.wait(5),
    r.still("settings"),
    co.mark("settings", *(co.Callout(r.Text(name, tab=SETTINGS_TITLE), side="right")
                          for name in (LANE_TO_ZONE_GRAPH, CALL_BUILD_DONE, LINK_SOURCE))),
    r.close_tabs(SETTINGS_TITLE),
], out_dir=OUT_DIR, name=NAME, on_finish=[put_back], deliver=[
    r.picture("lanes", "img/integrations/zone-graph-lanes.png", crop="viewport"),
    r.picture("settings", "img/integrations/zone-graph-settings.png", crop="window"),
])
