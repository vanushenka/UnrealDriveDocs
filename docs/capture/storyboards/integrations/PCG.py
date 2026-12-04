import importlib, os, sys

CAPTURE_ROOT = os.environ.get("DOCS_CAPTURE_ROOT") or os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(CAPTURE_ROOT, "py"))
import docs_capture.ue, docs_capture.runner, docs_capture.scenes, docs_capture.cameras, docs_capture.metaroad
for module in (docs_capture.ue, docs_capture.runner, docs_capture.scenes, docs_capture.cameras, docs_capture.metaroad):
    importlib.reload(module)   # Several boards run in one editor: each reloads the library.
# The asset editor steps the profiles' boards share, and the PCG graph laid beside this board.
sys.path.insert(0, os.path.join(CAPTURE_ROOT, "storyboards", "profiles"))
sys.path.insert(0, os.path.join(CAPTURE_ROOT, "storyboards", "integrations"))
import docs_capture.callouts
import profile_windows
import pcg_graph
for module in (docs_capture.callouts, profile_windows, pcg_graph):
    importlib.reload(module)
import math
import unreal
from docs_capture import cameras, scenes
from docs_capture import metaroad as mr
from docs_capture import runner as r
from docs_capture.ue import CaptureError

# The pictures of integrations/PCG: the plugin's PCG sample level in the main window, then the graph picture
# (pcg-roads-from-input), a PCG graph laid in memory and its editor, a window of its own (pcg_graph.py).
#
# The sample level is opened as it is shipped and only looked at: nothing is saved. Its PCG components make their
# results when the level loads; the board waits for them.
#
# The sample is a gallery: each PCG use case on a road of its own, its name written on the ground beside it. Street
# lights, Kerb litter and Zone furniture stand in one column along +y, their labels written along +y in front of them
# (-x); Roadside trees stands behind them (+x). The camera looks along +x at that column, so the three stand in a row
# across the frame with their labels reading left to right, the trees behind. The exhibits are found by their labels.
# It is a result: every road actor selected (the Preview builds the meshes of the selected actors) and Game View, so no
# selection drawing covers them.

NAME = "PCG"
OUT_DIR = r.default_out_dir(os.path.join(CAPTURE_ROOT, "out", NAME))
S = {"centre": None, "width": None}
SAMPLE_LEVEL = "/MetaRoad/MetaRoad/Samples/PCG"
GENERATE_FRAMES = 240         # The level's PCG components generate after the load.
ROW = ("Street lights", "Kerb litter", "Zone furniture")    # Framed across the picture, left to right.
BEHIND = ("Roadside trees",)  # Found and reported, framed only as far as the row's camera shows it.
ROW_YAW = 0.0                 # Looking along +x: +y runs to the right.
# Steeper than the three-quarter camera: no sky above the sample's ground, and the labels written on the ground of the
# row behind read less foreshortened.
ROW_PITCH = -50.0
# The part of the viewport's width the row fills at the camera's aim, which lies AIM_TOWARD_ROADS of the way from the
# labels to their roads' middles (further aims leave less empty ground in front of the labels): the labels stand nearer
# the camera and spread wider than that.
ROW_FILL = 0.5
AIM_TOWARD_ROADS = 2.0           # Past the roads: the labels then stand near the frame's lower edge.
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
    """The frame of the ROW: each exhibit's label (a text written on the ground) and the road nearest to it. Fails
    naming the labels the level holds when one is missing."""
    labels = {}
    for actor in _actors().get_all_level_actors():
        for component in actor.get_components_by_class(unreal.TextRenderComponent):
            labels[str(component.get_editor_property("text")).strip().lower()] = component
    missing = [name for name in ROW + BEHIND if name.lower() not in labels]
    if missing:
        raise CaptureError(f"no label {missing} in the sample level; its labels: {sorted(labels)}")
    roads = _roads()
    ys, label_xs, road_xs = [], [], []
    for name in ROW + BEHIND:
        label = labels[name.lower()]
        if label.get_editor_property("hidden_in_game"):
            label.set_editor_property("hidden_in_game", False)   # Game View shows only what a game draws.
        at = label.get_world_location()
        road = min(roads, key=lambda a: (a.get_actor_location() - at).length())
        origin, extent = road.get_actor_bounds(False)
        unreal.log(f"[docs_capture] exhibit {name!r}: label at ({at.x:.0f}, {at.y:.0f}), road {road.get_actor_label()} "
                   f"at ({origin.x:.0f}, {origin.y:.0f}) +- ({extent.x:.0f}, {extent.y:.0f})")
        if name in ROW:
            label_xs.append(at.x)
            road_xs.append(origin.x)
            ys += [at.y, origin.y - extent.y, origin.y + extent.y]
    label_x, road_x = sum(label_xs) / len(label_xs), sum(road_xs) / len(road_xs)
    aim_x = label_x + (road_x - label_x) * AIM_TOWARD_ROADS
    S["centre"] = unreal.Vector(aim_x, (min(ys) + max(ys)) / 2.0, 0.0)
    S["width"] = max(ys) - min(ys)


def select_roads():
    _actors().set_selected_level_actors(_roads())


def row_camera():
    """Pitched ROW_PITCH, looking along +x at the row's middle, the row filling ROW_FILL of the viewport's width."""
    rotation = unreal.Rotator(roll=0.0, pitch=ROW_PITCH, yaw=ROW_YAW)
    forward = rotation.get_forward_vector()
    distance = S["width"] / (ROW_FILL * 2.0 * math.tan(math.radians(cameras.FOV_DEG) / 2.0))
    c = S["centre"]
    return (unreal.Vector(c.x - forward.x * distance, c.y - forward.y * distance, c.z - forward.z * distance), rotation)


r.run([
    r.window(),
    unstepped(open_sample),
    r.wait(GENERATE_FRAMES),
    *mr.enter(),
    r.call(show_volumes, False),
    r.call(find_exhibits),
    r.camera(row_camera, settle=10),
    r.call(select_roads),
    *mr.view(mr.VIEW_PREVIEW),
    r.selection_outline(False),
    r.wait(PREVIEW_FRAMES),
    r.still("sample_level"),
    r.selection_outline(True),
    *pcg_graph.steps(),
], out_dir=OUT_DIR, name=NAME, on_finish=[lambda: show_volumes(True)], deliver=[
    r.picture("sample_level", "img/integrations/pcg-sample-level.png", crop="viewport"),
    pcg_graph.picture(),
])
