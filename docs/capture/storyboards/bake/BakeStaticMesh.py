"""Bake (baking/BakeStaticMesh.md): the Bake panel of the Create palette, its Generated Assets settings above the four
buttons, with the road actor of a built T-junction selected; then Bake Selected, and the editor with the Outliner
showing the MetaRoad actor and its generated actor, and the Details of the generated actor with its mesh components.
The bake writes its meshes into new packages that nothing saves (Generation Mode: do not autosave); the per-user
subfolder of their path is switched off for the board, so no user name stands in an asset path. The scene is the docs'
model crossing (streets with sidewalks and marks).
Run through capture.py (docs/capture/README.md); output: DOCS_CAPTURE_OUT, else docs/capture/out/<name>.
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
import docs_capture.scenes
import docs_capture.cameras
import docs_capture.metaroad
import docs_capture.callouts
import bake_scenes
for module in (docs_capture.ue, docs_capture.runner, docs_capture.scenes, docs_capture.cameras, docs_capture.metaroad,
               docs_capture.callouts, bake_scenes):
    importlib.reload(module)   # Several boards run in one editor: each reloads the library.
import unreal
from docs_capture import callouts as co
from docs_capture import cameras, scenes
from docs_capture import metaroad as mr
from docs_capture import runner as r
import bake_scenes as bs

NAME = "BakeStaticMesh"
OUT_DIR = r.default_out_dir(os.path.join(CAPTURE_ROOT, "out", NAME))
P = mr.PANEL_TAB
CREATE_PALETTE = "Create"
BAKE_TILE = "Bake"
GENERATED_ASSETS = "Generated Assets"
BAKE_SELECTED = "Bake Selected"
BUTTONS = (BAKE_SELECTED, "Bake All", "Clear Selected", "Clear All")
# The heading's text block spans the panel's width: its disc sits just past the words, back from the block's centre
# (window pixels); above it would cover the Preview button, right of it falls off the panel.
GENERATED_ASSETS_DISC = (-94.0, 0.0)
S = {"scene": None}

# -- after the bake ----------------------------------------------------------------------------------------------------
OUTLINER_TAB_ID = "LevelEditorSceneOutliner"
DETAILS_TAB_ID = "LevelEditorSelectionDetails"
DETAILS = "Details"
GENERATED_SUFFIX = "_Gen"       # the generated actor's label: the MetaRoad actor's, with this after it
BAKE_FRAMES = 240               # the bake of a T-junction and its notification
COMPONENT_SCROLL_NOTCHES = -1   # the Details' component tree scrolled past its root rows to the mesh components
SURFACE_COMPONENT = "SM_RoadSurface_0"   # the generated actor's first mesh component, the driving surface
# The Outliner's rows of the MetaRoad actor and of its generated actor, in window pixels: the Outliner's text is not
# found by its words, and the host's layout docks the Outliner at the window's top right.
OUTLINER_ROADS = co.Rect(1285, 277, 36, 15)
OUTLINER_ROADS_GEN = co.Rect(1285, 297, 66, 15)


# The stage's own actors (ground, sun, exposure) go into a folder of the Outliner, so its rows are the roads'.
STAGE_FOLDER = "Stage"
STAGE_ACTORS = ("DocsGround", "DocsSun", "DocsExposure")


def build():
    """The docs' model crossing: streets with sidewalks and their lane marks, the junction in an actor of its own, so the
    bake makes a mesh per layer."""
    scenes.new_stage()
    for actor in _actors().get_all_level_actors():
        if actor.get_actor_label() in STAGE_ACTORS:
            actor.set_folder_path(STAGE_FOLDER)
    S["scene"] = scenes.import_model("crossing")


def _actors():
    return unreal.get_editor_subsystem(unreal.EditorActorSubsystem)


def _generated():
    labels = [actor.get_actor_label() for actor in S["scene"].actors]
    return [actor for actor in _actors().get_all_level_actors()
            if any(actor.get_actor_label() == label + GENERATED_SUFFIX for label in labels)]


def baked():
    return len(_generated()) == len(S["scene"].actors)


def select_generated():
    """The generated actor selected, as a click on its Outliner row selects it."""
    _actors().set_selected_level_actors(_generated())


def component_tree(rn):
    """A point in the Details' component tree: below the Add button's row."""
    x, y = r.Text("Add", tab=DETAILS).resolve(rn)
    return (x - 120.0, y + 40.0)


r.run([
    r.window(),
    r.call(build),
    *mr.enter(),
    r.camera(cameras.top_of(S, margin=1.2), settle=10),
    *mr.view(mr.VIEW_SCHEMATIC),
    *mr.select_actors(S),
    *mr.open_tile(CREATE_PALETTE, BAKE_TILE),
    r.jump(r.ViewportFrac(0.9, 0.9)),   # The pointer off the panel: no tooltip, no hover highlight.
    r.wait(10),
    *[r.check(r.text_visible(label, P), f"'{label}' is not on the Bake panel") for label in (GENERATED_ASSETS,) + BUTTONS],
    r.still("bake_panel"),
    co.mark("bake_panel",
            co.Callout(r.Text(GENERATED_ASSETS, tab=P), offset=GENERATED_ASSETS_DISC),
            *[co.Callout(r.Text(label, tab=P), side="left") for label in BUTTONS]),
    # -- Bake Selected, then the generated actor in the Outliner and Details --------------------------------------------
    r.call(bs.editor_settings, bs.BAKE_SETTINGS, bUsePerUserAutogenSubfolder=False),
    r.open_tab(OUTLINER_TAB_ID),
    r.open_tab(DETAILS_TAB_ID),
    r.camera(cameras.three_quarter_of(S, margin=1.2), settle=10),
    *mr.result_view(S),
    r.click(r.Text(BAKE_SELECTED, tab=P)),
    r.wait(BAKE_FRAMES),
    r.check(baked, "Bake Selected made no generated actor"),
    r.call(select_generated),
    r.jump(r.ViewportFrac(0.99, 0.99)),
    r.wait(20),
    r.wheel(COMPONENT_SCROLL_NOTCHES, component_tree),
    r.jump(r.ViewportFrac(0.99, 0.99)),
    r.wait(10),
    r.check(r.text_visible(SURFACE_COMPONENT, DETAILS), f"'{SURFACE_COMPONENT}' is not in the Details' component tree"),
    r.still("outliner"),
    co.mark("outliner",
            co.Callout(OUTLINER_ROADS, side="right"),
            co.Callout(OUTLINER_ROADS_GEN, side="right"),
            co.Callout(r.Text(SURFACE_COMPONENT, tab=DETAILS), side="right")),
], out_dir=OUT_DIR, name=NAME, on_finish=[bs.restore_settings], deliver=[
    r.picture("bake_panel", "img/bake/bake-static-mesh-panel.png", crop="panel"),
    r.picture("outliner", "img/bake/bake-static-mesh-outliner.png", crop="window"),
])
