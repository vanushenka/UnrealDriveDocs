"""Bake (baking/BakeStaticMesh.md): the Bake panel of the Create palette, its Generated Assets settings above the four
buttons, with the road actor of a built T-junction selected; then Bake Selected, and the editor with the Outliner
showing the MetaRoad actor and its generated actor, and the Details of the generated actor with its mesh components.
The bake writes its meshes into new packages that nothing saves (Generation Mode: do not autosave); the per-user
subfolder of their path is switched off for the board, so no user name stands in an asset path. The scene is a
crossing whose Driving lanes carry a decal material, so the generated actor lists more than one mesh component.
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
# The panel is widened for its still (PANEL_WIDER_PX below): the block's centre moves right by half of that.
GENERATED_ASSETS_DISC_AT_435_PX = -94.0
S = {"scene": None}

# -- after the bake ----------------------------------------------------------------------------------------------------
OUTLINER_TAB_ID = "LevelEditorSceneOutliner"
DETAILS_TAB_ID = "LevelEditorSelectionDetails"
DETAILS = "Details"
GENERATED_SUFFIX = "_Gen"       # the generated actor's label: the MetaRoad actor's, with this after it
BAKE_FRAMES = 240               # the bake of a T-junction and its notification
COMPONENT_SCROLL_NOTCHES = -1   # the Details' component tree scrolled past its root rows to the mesh components
SURFACE_COMPONENT = "SM_RoadSurface_0"   # the generated actor's first mesh component, the driving surface
# The Outliner's rows, found from its tab's rectangle: its text is not found by its words. Rows top down: the world, the
# folder the model document puts its actors in, the two MetaRoad actors, the folder Stage and its three actors, then
# the two generated actors (the folders open, as the Outliner shows a new folder).
OUTLINER = "Outliner"
OUTLINER_FIRST_ROW_PX = 73.0     # the world row's centre below the tab's top
OUTLINER_ROW_PX = 20.0
OUTLINER_INDENT_PX = 12.0        # a row's label moves this far right a level deeper
OUTLINER_LABEL_PX = 68.0         # a top-level row's label starts this far right of the tab's left
ROADS_ROW, ROADS_DEPTH, ROADS_LABEL_PX = 2, 2, 72.0         # the first MetaRoad actor, its label's width
GEN_ROW, GEN_DEPTH, GEN_LABEL_PX = 3, 1, 102.0              # its generated actor, under the Outliner's search below
# The Outliner's search box (window pixels from its tab's top-left corner) and the words typed into it: the Outliner
# then lists the first MetaRoad actor (in its folder) and its generated actor, and none of the stage's own actors.
OUTLINER_SEARCH_PX = (150.0, 18.0)
OUTLINER_SEARCH_FRAMES = 30


def outliner_search(rn):
    x, y, _, _ = rn.ed.tab_rect(OUTLINER)
    return (x + OUTLINER_SEARCH_PX[0], y + OUTLINER_SEARCH_PX[1])


def first_actor_label():
    return S["scene"].actors[0].get_actor_label()


def type_first_actor_label(rn):
    rn.ed.type_text(first_actor_label())
    return
    yield


# The Bake panel opens 435 px wide, too narrow for its longest setting names: the splitter between the mode panel and
# the viewport is dragged right for the panel's still and back after it (the editor keeps its layout). Window pixels.
PANEL_SPLITTER_X = 444.5
PANEL_SPLITTER_Y = 500.0
PANEL_WIDER_PX = 370.0
PANEL_DRAG_FRAMES = 15
GENERATED_ASSETS_DISC = (GENERATED_ASSETS_DISC_AT_435_PX - PANEL_WIDER_PX / 2.0, 0.0)


def panel_splitter(wider):
    return (PANEL_SPLITTER_X + (PANEL_WIDER_PX if wider else 0.0), PANEL_SPLITTER_Y)


# The stage's own actors (ground, sun, exposure) go into a folder of the Outliner, so its rows are the roads'.
STAGE_FOLDER = "Stage"
STAGE_ACTORS = ("DocsGround", "DocsSun", "DocsExposure")


TIRE_TRACK = "/MetaRoad/MetaRoad/Materials/MI_TireTrack"


def build():
    """A crossing of streets with sidewalks, the junction in an actor of its own; the Driving zone type given the tire
    track as its decal material, so the bake makes the road surface and the Decals layer, a mesh each."""
    scenes.new_stage()
    copy = bs.crossing("Bake")
    bs.set_build(copy, bs.TRIANGULATION, overrideMaterials=bs.zone_materials([bs.ZONE_DRIVING], decal=TIRE_TRACK))
    S["scene"] = bs.realize([copy], OUT_DIR, "bake")
    for actor in _actors().get_all_level_actors():
        if actor.get_actor_label() in STAGE_ACTORS:
            actor.set_folder_path(STAGE_FOLDER)


def _actors():
    return unreal.get_editor_subsystem(unreal.EditorActorSubsystem)


def _generated():
    labels = [actor.get_actor_label() for actor in S["scene"].actors]
    return [actor for actor in _actors().get_all_level_actors()
            if any(actor.get_actor_label() == label + GENERATED_SUFFIX for label in labels)]


def baked():
    return len(_generated()) == len(S["scene"].actors)


def select_generated():
    """The first MetaRoad actor's generated actor selected, as a click on its Outliner row selects it: Details then
    lists its mesh components."""
    label = S["scene"].actors[0].get_actor_label() + GENERATED_SUFFIX
    _actors().set_selected_level_actors([a for a in _generated() if a.get_actor_label() == label])


def outliner_row_end(row, depth, label_px):
    """The right end of a row's label in the Outliner, window pixels."""
    def at(rn):
        x, y, _, _ = rn.ed.tab_rect(OUTLINER)
        return (x + OUTLINER_LABEL_PX + depth * OUTLINER_INDENT_PX + label_px,
                y + OUTLINER_FIRST_ROW_PX + row * OUTLINER_ROW_PX)
    return at


# The splitter under the Details' component tree (window pixels below the Details tab's top, a little right of its
# left edge), dragged down so the tree lists every mesh component of the generated actor.
TREE_SPLITTER_PX = (190.0, 79.0)
TREE_GROWS_PX = 70.0


def tree_splitter(grown):
    def at(rn):
        x, y, _, _ = rn.ed.tab_rect(DETAILS)
        return (x + TREE_SPLITTER_PX[0], y + TREE_SPLITTER_PX[1] + (TREE_GROWS_PX if grown else 0.0))
    return at


def log_components():
    """The generated actor's mesh components, for the run's log: the picture's list is checked against it."""
    for actor in _actors().get_selected_level_actors():
        names = [c.get_name() for c in actor.get_components_by_class(unreal.StaticMeshComponent)]
        unreal.log(f"[docs_capture] {actor.get_actor_label()} components: {names}")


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
    r.drag(panel_splitter(False), panel_splitter(True), frames=PANEL_DRAG_FRAMES),
    r.jump(r.ViewportFrac(0.9, 0.9)),   # The pointer off the panel: no tooltip, no hover highlight.
    r.wait(10),
    *[r.check(r.text_visible(label, P), f"'{label}' is not on the Bake panel") for label in (GENERATED_ASSETS,) + BUTTONS],
    r.still("bake_panel"),
    co.mark("bake_panel",
            co.Callout(r.Text(GENERATED_ASSETS, tab=P), offset=GENERATED_ASSETS_DISC),
            *[co.Callout(r.Text(label, tab=P), side="left") for label in BUTTONS]),
    r.drag(panel_splitter(True), panel_splitter(False), frames=PANEL_DRAG_FRAMES),
    r.wait(10),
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
    r.call(log_components),
    r.jump(r.ViewportFrac(0.99, 0.99)),
    r.wait(20),
    r.drag(tree_splitter(False), tree_splitter(True), frames=15),
    r.wait(10),
    r.wheel(COMPONENT_SCROLL_NOTCHES, component_tree),
    r.jump(r.ViewportFrac(0.99, 0.99)),
    r.wait(10),
    r.check(r.text_visible(SURFACE_COMPONENT, DETAILS), f"'{SURFACE_COMPONENT}' is not in the Details' component tree"),
    r.click(outliner_search),
    r.wait(5),
    type_first_actor_label,
    r.jump(r.ViewportFrac(0.99, 0.99)),
    r.wait(OUTLINER_SEARCH_FRAMES),
    r.still("outliner"),
    co.mark("outliner",
            co.Callout(outliner_row_end(ROADS_ROW, ROADS_DEPTH, ROADS_LABEL_PX), side="right"),
            co.Callout(outliner_row_end(GEN_ROW, GEN_DEPTH, GEN_LABEL_PX), side="right"),
            co.Callout(r.Text(SURFACE_COMPONENT, tab=DETAILS), side="right")),
], out_dir=OUT_DIR, name=NAME, on_finish=[bs.restore_settings], deliver=[
    r.picture("bake_panel", "img/bake/bake-static-mesh-panel.png", crop="panel"),
    r.picture("outliner", "img/bake/bake-static-mesh-outliner.png", crop="window"),
])
