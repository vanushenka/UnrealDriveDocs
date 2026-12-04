"""The pictures of editor-mode/MetaRoadEditorMode.md (shot list: docs/capture/shots/editor/MetaRoadEditorMode.json).

The scene is the demo T-junction (scenes.t_junction): a main street with sidewalks and a side street from the south
landed on it; for the whole-mode picture and the Accept / Cancel bar the same T with each street on an actor of its own.
Top camera.

  img/editor/editor-mode-schematic.png      the T up close in Schematic, nothing selected (Schematic draws every road)
  img/editor/editor-mode-preview.png        the same frame in Preview, the road actors selected (Preview builds the mesh
                                            of the selected actors) with no selection outline
  img/editor/editor-mode-window.png         the whole editor: Edit > Spline, the side road's free end held mid-drag
                                            towards the main street, with its six callouts (the last on the drag's hint)
  img/editor/editor-mode-accept-cancel.png  the bottom of the viewport while Create > Junction runs: its Accept / Cancel
                                            bar marked, the side road above it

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
from docs_capture import cameras, scenes
from docs_capture import callouts as co
from docs_capture import metaroad as mr
from docs_capture import runner as r

NAME = "MetaRoadEditorMode"
OUT_DIR = r.default_out_dir(os.path.join(CAPTURE_ROOT, "out", NAME))
CM = 100.0
P = mr.PANEL_TAB

# The close-up of the two views: centred south of the junction so the side road's first metres show, 36 m of subject
# across 60 % of the viewport -- a 3.5 m lane comes out about 65 px wide.
CLOSE_CENTRE = unreal.Vector(0.0, 8.0 * CM, 0.0)
CLOSE_WIDTH_CM = 36.0 * CM
# The whole-mode picture: wide enough that the side road's free end, 40 m south, stands clear of the frame's edge.
WIDE_CENTRE = unreal.Vector(0.0, 20.0 * CM, 0.0)
WIDE_WIDTH_CM = 56.0 * CM
# Frames the Preview gets beyond the view switch's own, to build the meshes of the selected actors.
PREVIEW_BUILD_FRAMES = 90
PANEL_FRAMES = 10
CREATE_PALETTE = "Create"
# A document tab another board may have left open beside the level editor's (the host's layout persists).
STRAY_TAB = "Project Settings"
MAIN_ACTOR = "Main Street"
SIDE_ACTOR = "Side Street"
# The hint line the viewport shows while a road end is dragged: what releasing it there does with Space held.
DRAG_HINT = "Hold to join into another road: slip road, T-junction or crossing"
# The side road's free end is held mid-drag this share of the way towards the main street.
DRAG_SHARE = 0.5
DRAG_FRAMES = 30
# How far above a tile's label its icon reaches (window pixels): the tiles' box takes the icons in.
TILE_ICON_PX = 24
# The Accept / Cancel buttons reach this far round their labels: their box takes the whole buttons in.
BAR_BUTTON_PAD_PX = 10
# The bar's disc, from the middle of the two buttons' box (window pixels): beside the bar's left end, on the ground,
# clear of the bar's own icon and of the roads.
BAR_DISC_OFFSET_PX = (-130, 0)
# The Accept / Cancel picture: the bar and the T above it, at the window's own pixels -- from this fraction of the
# viewport's height down to the bar, this wide. The camera stands north of the T so the T sits just above the bar.
BAR_FRAME_TOP = 0.4
BAR_FRAME_WIDTH_PX = 720
BAR_CENTRE = unreal.Vector(0.0, -3.5 * CM, 0.0)
SPACE = "SpaceBar"

S = {"scene": None}


def build():
    scenes.new_stage()
    finish(scenes.t_junction())


def build_two_actors():
    """The same T with each street on a MetaRoad actor of its own, as a user lays roads: the main street's actor is not
    selected with the side street, so the main street keeps its zone colours (a road whose actor is selected but which
    is not itself selected draws dimmed)."""
    scenes.new_stage()
    actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    owners = {}
    for name, label in (("main", MAIN_ACTOR), ("side", SIDE_ACTOR)):
        owners[name] = actors.spawn_actor_from_class(unreal.MetaRoad, unreal.Vector(0.0, 0.0, 0.0))
        owners[name].set_actor_label(label)
    roads = {
        "main": scenes.lay_road(owners["main"], [(-scenes.ROAD_LENGTH_M, 0.0), (scenes.ROAD_LENGTH_M, 0.0)], scenes.street()),
        "side": scenes.lay_road(owners["side"], [(0.0, -scenes.ROAD_LENGTH_M), (0.0, scenes.SIDE_PAST_LINE_M)],
                                scenes.street()),
    }
    scenes.land_end(roads, world, "side", True, "main")
    owners = [a for a in actors.get_all_level_actors() if isinstance(a, unreal.MetaRoad)]
    # Built as the level's Rebuild builds them, as the scene functions do: no out-of-date notice in the viewport.
    scenes._rebuild(owners)
    finish(scenes.Scene(owners, roads))


def finish(scene):
    # The side road's free end is the one far from the junction at the origin.
    low = scene.end_location("side", False)
    high = scene.end_location("side", True)
    S["side_free_high"] = high.length() > low.length()
    deselect()
    S["scene"] = scene


def deselect():
    unreal.get_editor_subsystem(unreal.EditorActorSubsystem).set_selected_level_actors([])


def click_free_end():
    """Clicks the side road's free end (resolved when the step starts: the build says which end it is)."""
    def at(rn):
        return r.World(S["scene"].end_location("side", S["side_free_high"]))
    return [r.click(at), r.wait(mr.SELECT_FRAMES),
            r.check(lambda: len(mr.selection()) == 1 and "/P#" in mr.selection()[0],
                    "the click did not select the side road's free end alone")]


def towards_main(scene):
    end = scene.end_location("side", S["side_free_high"])
    return unreal.Vector(end.x, end.y * (1.0 - DRAG_SHARE), end.z)


class FreeEndDrag(mr.GizmoDrag):
    """The side road's free end, known once the scene is built."""

    def _measure(self, rn):
        self.high_s = S["side_free_high"]
        super()._measure(rn)


drag = FreeEndDrag(S, "side", None, "y", towards_main)


def build_open_t():
    """The T before it is built: the side street's end short of the main street, for the Junction tool to take."""
    scenes.new_stage()
    S["scene"] = scenes.t_junction_open()
    deselect()


def side_end(rn):
    return r.World(S["scene"].end_location("side", True))


def side_line_on_main(rn):
    """Where the side street's line meets the main street's line: the cut a Space-click makes there."""
    end = S["scene"].end_location("side", True)
    return r.World(unreal.Vector(end.x, S["scene"].end_location("main", False).y, end.z))


def rebuild():
    """The dragged end's road built again: the next still shows no out-of-date notice."""
    scenes._rebuild(S["scene"].actors)


def first_tile_icon(rn):
    """A point on the first tile's icon, above its label: the tiles' box reaches up to the icons."""
    x, y, width, height = rn.ed.find_text(mr.SPLINE_TILE, P, 0)
    return (x, y - TILE_ICON_PX)


r.run([
    r.window(),
    r.call(build),
    # A stray document tab is brought to the front and closed, so the window picture shows the level editor's alone.
    r.when(r.text_visible(STRAY_TAB), r.click(r.Text(STRAY_TAB))),
    r.wait(PANEL_FRAMES),
    r.close_tabs(STRAY_TAB),
    *mr.enter(),
    r.camera(*cameras.top(CLOSE_CENTRE, CLOSE_WIDTH_CM), settle=10),
    *mr.view(mr.VIEW_SCHEMATIC),
    r.still("schematic"),
    *mr.result_view(S),
    r.wait(PREVIEW_BUILD_FRAMES),
    r.still("preview"),
    r.selection_outline(True),
    *mr.view(mr.VIEW_SCHEMATIC),
    r.call(build_two_actors),
    *mr.enter(),
    *mr.view(mr.VIEW_SCHEMATIC),
    r.camera(*cameras.top(WIDE_CENTRE, WIDE_WIDTH_CM), settle=10),
    *mr.select_road(S, "side"),
    *mr.open_spline_mode(),
    *click_free_end(),
    r.move(drag.grab, frames=14),
    r.press(),
    r.wait(4),
    r.move(drag.at(1.0), frames=DRAG_FRAMES),
    r.wait(PANEL_FRAMES),
    r.check(r.text_visible(DRAG_HINT), "the viewport shows no hint line while the end is dragged"),
    r.still("window", gizmo=True),
    co.mark("window",
            co.Callout(r.Tab(P), side="above"),
            co.Callout(co.Around(r.Text(CREATE_PALETTE, tab=P), r.Text("Misc", tab=P)), box=True),
            co.Callout(co.Around(first_tile_icon, r.Text(mr.SPLINE_TILE, tab=P, index=0), r.Text("Preset", tab=P)),
                       box=True, side="right"),
            co.Callout(co.Around(r.Text(mr.VIEW_SCHEMATIC, tab=P), r.Text(mr.VIEW_PREVIEW, tab=P)), box=True),
            co.Callout(r.Text("Select Spline Points", tab=P), side="right"),
            co.Callout(r.Text(DRAG_HINT), side="above")),
    r.release(),
    r.wait(PANEL_FRAMES),
    r.call(rebuild),
    r.call(deselect),
    # The Junction tool with something to write: the side street's end clicked, then the main street cut where the
    # side street's line meets it (a click with Space held); its preview stands and Accept is enabled.
    r.call(build_open_t),
    *mr.enter(),
    *mr.view(mr.VIEW_SCHEMATIC),
    r.camera(*cameras.top(BAR_CENTRE, WIDE_WIDTH_CM), settle=10),
    *mr.open_tile(CREATE_PALETTE, mr.JUNCTION_TILE),
    r.click(side_end),
    r.wait(PANEL_FRAMES),
    r.key_down(SPACE),
    r.wait(4),
    r.click(side_line_on_main),
    r.wait(4),
    r.key_up(SPACE),
    r.jump(r.ViewportFrac(0.9, 0.1)),
    r.wait(PREVIEW_BUILD_FRAMES),
    r.check(r.text_visible(mr.ACCEPT_BUTTON), "the Junction tool shows no Accept"),
    r.still("accept_cancel"),
    co.mark("accept_cancel",
            co.Callout(co.Around(r.Text(mr.ACCEPT_BUTTON), r.Text("Cancel")), box=True, offset=BAR_DISC_OFFSET_PX,
                       pad=BAR_BUTTON_PAD_PX)),
    co.frame("accept_cancel", co.Around(r.Text(mr.ACCEPT_BUTTON), r.Text("Cancel"), r.ViewportFrac(0.5, BAR_FRAME_TOP)),
             min_size=(BAR_FRAME_WIDTH_PX, 0)),
], out_dir=OUT_DIR, name=NAME, deliver=[
    r.picture("schematic", "img/editor/editor-mode-schematic.png", crop="viewport"),
    r.picture("preview", "img/editor/editor-mode-preview.png", crop="viewport"),
    r.picture("window", "img/editor/editor-mode-window.png", crop="window"),
    r.picture("accept_cancel", "img/editor/editor-mode-accept-cancel.png", crop="frame"),
])
