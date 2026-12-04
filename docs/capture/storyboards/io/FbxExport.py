import importlib, os, sys

CAPTURE_ROOT = os.environ.get("DOCS_CAPTURE_ROOT") or os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(CAPTURE_ROOT, "py"))
import docs_capture.ue, docs_capture.runner, docs_capture.scenes, docs_capture.cameras, docs_capture.metaroad
for module in (docs_capture.ue, docs_capture.runner, docs_capture.scenes, docs_capture.cameras, docs_capture.metaroad):
    importlib.reload(module)   # Several boards run in one editor: each reloads the library.
import json
import unreal
from docs_capture import scenes
from docs_capture import metaroad as mr
from docs_capture import runner as r
from docs_capture.ue import CaptureError

# The Export FBX window (baking/FbxExport): one actor of the T-junction selected, so Export Selected is enabled; I/O >
# Export > FBX; every option at its default. The window is one of its own (not modal): it is taken alone and closed by
# its title bar's close button.

NAME = "FbxExport"
OUT_DIR = r.default_out_dir(os.path.join(CAPTURE_ROOT, "out", NAME))
S = {"scene": None}

IO_PALETTE = "I/O"
EXPORT_GROUP = "Export"
TILE = "FBX"
WINDOW_TITLE = "Export FBX"
OPEN_FRAMES = 20
# The title bar's close button, from the window's top-right corner (window pixels): the editor's own window chrome.
CLOSE_FROM_RIGHT = 18
CLOSE_FROM_TOP = 14
MAX_TILES_OF_A_LABEL = 4
# The window's Output Directory shows the host's own folder by default (its Saved/Export/FBX): the picture shows the
# same default under a generic project folder instead. The setting is the export settings' default object, which the
# window edits; it is set without the edit's notification (so nothing is written to the config) and put back at the end.
SETTINGS_CLASS = "/Script/MetaRoadEditor.MetaRoadFbxExportSettings"
OUTPUT_DIRECTORY = "OutputDirectory"   # By its native name: the class is not exposed to Python by type.
SHOWN_OUTPUT_DIRECTORY = "C:/Unreal Projects/MyProject/Saved/Export/FBX"      # A label shows at most once in each of the I/O groups.


def build():
    scenes.new_stage()
    S["scene"] = scenes.t_junction()


def _export_settings():
    found = unreal.load_class(None, SETTINGS_CLASS)
    if found is None:
        raise CaptureError(f"no class {SETTINGS_CLASS}")
    return unreal.get_default_object(found)


def show_generic_output_directory():
    settings = _export_settings()
    S["output_directory"] = settings.get_editor_property(OUTPUT_DIRECTORY)
    settings.set_editor_property(OUTPUT_DIRECTORY, unreal.DirectoryPath(path=SHOWN_OUTPUT_DIRECTORY),
                                 unreal.PropertyAccessChangeNotifyMode.NEVER)


def put_back():
    if S.get("output_directory") is not None:
        _export_settings().set_editor_property(OUTPUT_DIRECTORY, S["output_directory"],
                                               unreal.PropertyAccessChangeNotifyMode.NEVER)


def select_one_actor():
    actors = S["scene"].actors
    if not actors:
        raise CaptureError("the T-junction made no actor")
    unreal.get_editor_subsystem(unreal.EditorActorSubsystem).set_selected_level_actors([actors[0]])


def export_tile(label):
    """The tile `label` of the I/O palette's Export group: the first one below the group's heading (Import's tiles of
    the same label stand above it)."""
    def at(rn):
        heading = rn.ed.find_text(EXPORT_GROUP, mr.PANEL_TAB, 0)
        if heading is None:
            raise CaptureError(f"no {EXPORT_GROUP!r} group in the I/O palette")
        for index in range(MAX_TILES_OF_A_LABEL):
            rect = rn.ed.find_text(label, mr.PANEL_TAB, index)
            if rect is None:
                break
            if rect[1] > heading[1]:
                return (rect[0] + rect[2] / 2.0, rect[1] + rect[3] / 2.0)
        raise CaptureError(f"no tile {label!r} under {EXPORT_GROUP!r}")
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


def close_button(still, title):
    """The close button of the window a still took by its title, from the still's record of the window's rectangle."""
    def at(rn):
        with open(os.path.join(OUT_DIR, still + ".json"), encoding="utf-8") as handle:
            x, y, w, h = json.load(handle)["window_rect"]
        return (x + w - CLOSE_FROM_RIGHT, y + CLOSE_FROM_TOP)
    return at


r.run([
    r.window(),
    r.call(build),
    *mr.enter(),
    r.call(select_one_actor),
    r.call(show_generic_output_directory),
    r.click(r.Text(IO_PALETTE, tab=mr.PANEL_TAB)),
    r.wait(10),
    r.click(export_tile(TILE)),
    r.wait(OPEN_FRAMES),
    expect_window(WINDOW_TITLE, True),
    r.jump((0, 0)),
    r.wait(5),
    r.still("export_window", r.Window(WINDOW_TITLE)),
    r.click(close_button("export_window", WINDOW_TITLE)),
    r.wait(10),
    expect_window(WINDOW_TITLE, False),
], out_dir=OUT_DIR, name=NAME, on_finish=[put_back], deliver=[
    r.picture("export_window", "img/io/fbx-export-window.png", crop="dialog"),
])
