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

NAME = "PCG"
OUT_DIR = r.default_out_dir(os.path.join(CAPTURE_ROOT, "out", NAME))
SAMPLE_LEVEL = "/MetaRoad/MetaRoad/Samples/PCG"
GENERATE_FRAMES = 240         # The level's PCG components generate after the load.
# The sample is a gallery: each PCG use case on a road of its own, labelled on the ground. The frame takes its "Demo"
# rows: street lights, roadside trees, kerb litter, roadworks, manholes, puddles. Centre (x, y) and width, cm. The
# sample's floor is a speckled texture: as a lossless PNG this frame is about 1.5 MB, over a viewport picture's limit.
DEMO_CENTRE_CM = (15000.0, 1500.0)
DEMO_WIDTH_CM = 12500.0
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


def demo():
    return cameras.three_quarter(unreal.Vector(DEMO_CENTRE_CM[0], DEMO_CENTRE_CM[1], 0.0), DEMO_WIDTH_CM)


r.run([
    r.window(),
    unstepped(open_sample),
    r.wait(GENERATE_FRAMES),
    *mr.enter(),
    *mr.view(mr.VIEW_PREVIEW),
    r.call(show_volumes, False),
    r.camera(demo, settle=10),
    r.wait(30),
    r.still("sample_level"),
], out_dir=OUT_DIR, name=NAME, on_finish=[lambda: show_volumes(True)], deliver=[
    r.picture("sample_level", "img/integrations/pcg-sample-level.png", crop="viewport"),
])
