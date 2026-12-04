import importlib, os, sys

CAPTURE_ROOT = os.environ.get("DOCS_CAPTURE_ROOT") or os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(CAPTURE_ROOT, "py"))
import docs_capture.ue, docs_capture.runner, docs_capture.scenes, docs_capture.cameras, docs_capture.metaroad
for module in (docs_capture.ue, docs_capture.runner, docs_capture.scenes, docs_capture.cameras, docs_capture.metaroad):
    importlib.reload(module)   # Several boards run in one editor: each reloads the library.
import unreal
from docs_capture import cameras, scenes
from docs_capture import metaroad as mr
from docs_capture import runner as r
from docs_capture.ue import CaptureError

# The pictures of integrations/PCG that the editor's main window shows: the plugin's PCG sample level. The graph
# picture (pcg-roads-from-input) is a PCG graph editor, a window of its own: not taken here.
#
# The sample level is opened as it is shipped and only looked at: nothing is saved. Its PCG components make their
# results when the level loads; the board waits for them.
#
# The sample is a gallery: each PCG use case on a road of its own, its name written on the ground beside it. The picture
# frames four neighbouring exhibits, found by those labels, so their roads and what the graphs scatter fill the frame.
# It is a result: every road actor selected (the Preview builds the meshes of the selected actors) and Game View, so no
# selection drawing covers them.

NAME = "PCG"
OUT_DIR = r.default_out_dir(os.path.join(CAPTURE_ROOT, "out", NAME))
S = {"centre": None, "width": None}
SAMPLE_LEVEL = "/MetaRoad/MetaRoad/Samples/PCG"
GENERATE_FRAMES = 240         # The level's PCG components generate after the load.
EXHIBITS = ("Street lights", "Roadside trees", "Kerb litter", "Zone furniture")
FRAME_MARGIN = 1.1            # The frame's width over the exhibits' extent.
PREVIEW_FRAMES = 90           # The Preview's meshes of every road of the sample, and the graphs' answer to them.
# The sample's PCG volumes draw as boxes in the editor; they are hidden for the picture by the show flag's console
# variable, its override taken back at the end.
SHOW_VOLUMES = "ShowFlag.Volumes"


def unstepped(fn):
    """A call that may show the editor's progress window (a level load, a large rebuild): that window ticks Slate, and
    Slate's tick steps the runner, which would step into this very call again. The runner's stepping is held while it
    runs (its tick still counts frames; nothing else of it changes)."""
    def step(rn):
        rn._advance = lambda: None
        try:
            fn()
        finally:
            del rn._advance
        return
        yield
    return step


def _actors():
    return unreal.get_editor_subsystem(unreal.EditorActorSubsystem)


def open_sample():
    world = unreal.EditorLoadingAndSavingUtils.load_map(SAMPLE_LEVEL)
    if world is None:
        raise CaptureError(f"the sample level {SAMPLE_LEVEL} did not open")
    roads = [a for a in _actors().get_all_level_actors() if isinstance(a, unreal.MetaRoad)]
    if not roads:
        raise CaptureError(f"the sample level {SAMPLE_LEVEL} holds no MetaRoad actor")
    # As the out-of-date notice's Rebuild does: the viewport then shows no notice (nothing is saved).
    up_to_date, asked, refusal, cancelled, left = unreal.MetaRoadBlueprintLibrary.rebuild_road_actors(roads, False)
    if up_to_date != asked or refusal or cancelled:
        raise CaptureError(f"rebuild of the sample's roads: {up_to_date} of {asked} up to date; {refusal} {list(left)}")
    _actors().set_selected_level_actors([])
    # As the boards' own stage does: no dithering noise over the 8-bit output.
    unreal.SystemLibrary.execute_console_command(world, f"r.BackbufferQuantizationDitheringOverride {scenes.DITHER_BITS}")


def show_volumes(on):
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    unreal.SystemLibrary.execute_console_command(world, f"{SHOW_VOLUMES} {2 if on else 0}")


def _roads():
    return [a for a in _actors().get_all_level_actors() if isinstance(a, unreal.MetaRoad)]


def find_exhibits():
    """The frame of the exhibits named EXHIBITS: each one's label (a text written on the ground) and the road nearest
    to it. Fails naming the labels the level holds when one is missing."""
    labels = {}
    for actor in _actors().get_all_level_actors():
        for component in actor.get_components_by_class(unreal.TextRenderComponent):
            labels[str(component.get_editor_property("text")).strip().lower()] = component
    missing = [name for name in EXHIBITS if name.lower() not in labels]
    if missing:
        raise CaptureError(f"no label {missing} in the sample level; its labels: {sorted(labels)}")
    roads = _roads()
    xs, ys = [], []
    for name in EXHIBITS:
        label = labels[name.lower()]
        unreal.log(f"[docs_capture] label {name!r}: hidden in game {label.get_editor_property('hidden_in_game')}, "
                   f"editor only {label.get_editor_property('is_editor_only')}")
        if label.get_editor_property("hidden_in_game"):
            label.set_editor_property("hidden_in_game", False)   # Game View shows only what a game draws.
        at = label.get_world_location()
        road = min(roads, key=lambda a: (a.get_actor_location() - at).length())
        origin, extent = road.get_actor_bounds(False)
        xs += [at.x, origin.x - extent.x, origin.x + extent.x]
        ys += [at.y, origin.y - extent.y, origin.y + extent.y]
        unreal.log(f"[docs_capture] exhibit {name!r}: label at ({at.x:.0f}, {at.y:.0f}), road {road.get_actor_label()}")
    S["centre"] = unreal.Vector((min(xs) + max(xs)) / 2.0, (min(ys) + max(ys)) / 2.0, 0.0)
    S["width"] = max(max(xs) - min(xs), max(ys) - min(ys)) * FRAME_MARGIN


def select_roads():
    _actors().set_selected_level_actors(_roads())


def exhibits():
    return cameras.three_quarter(S["centre"], S["width"])


r.run([
    r.window(),
    unstepped(open_sample),
    r.wait(GENERATE_FRAMES),
    *mr.enter(),
    r.call(show_volumes, False),
    r.call(find_exhibits),
    r.camera(exhibits, settle=10),
    r.call(select_roads),
    *mr.view(mr.VIEW_PREVIEW),
    r.selection_outline(False),
    r.wait(PREVIEW_FRAMES),
    r.still("sample_level"),
    r.selection_outline(True),
], out_dir=OUT_DIR, name=NAME, on_finish=[lambda: show_volumes(True)], deliver=[
    r.picture("sample_level", "img/integrations/pcg-sample-level.png", crop="viewport"),
])
