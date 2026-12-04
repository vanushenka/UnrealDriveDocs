import importlib, os, sys

CAPTURE_ROOT = os.environ.get("DOCS_CAPTURE_ROOT") or os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(CAPTURE_ROOT, "py"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import docs_capture.ue, docs_capture.runner, docs_capture.scenes, docs_capture.cameras, docs_capture.metaroad
import docs_capture.callouts
for module in (docs_capture.ue, docs_capture.runner, docs_capture.scenes, docs_capture.cameras, docs_capture.metaroad,
               docs_capture.callouts):
    importlib.reload(module)   # Several boards run in one editor: each reloads the library.
import landscape_scenes
importlib.reload(landscape_scenes)
import unreal
from docs_capture import cameras
from docs_capture import callouts as co
from docs_capture import metaroad as mr
from docs_capture import runner as r
from landscape_scenes import DETAILS_TAB, LANDSCAPE_MODE, ROAD

# The pictures of integrations/Landscape. The scene is landscape_scenes': a hilly Landscape made in the Landscape mode,
# its RoadSplines edit layer added from the Edit Layers list, a street over the hills whose actor names the Landscape.
#
# landscape-setup.png is the whole window: the Landscape mode's panel on the left with the Edit Layers list, the
# viewport, and on the right the Details panel locked on the street's MetaRoad actor (the Landscape mode selects only
# Landscapes), its Meta Road and Snapshot groups folded so the Landscape group shows whole. The groups are opened and
# the panel unlocked again before the video.
#
# landscape-follow-road.mp4: in the Meta Road mode the street's middle point is selected and dragged with the move
# gizmo, first up, then sideways (north, away from the camera), in the Preview; the terrain under the street follows.
#
# landscape-paint.png: the Landscape's material swapped for one with two paint layers, their target layers and layer
# infos made in Landscape Mode > Paint (landscape_scenes.paint_layer_steps), Gravel named in the street's Landscape Layer
# Name; the still in the Preview with the video's camera. The terrain material and no layer are put back before the video.

NAME = "Landscape"
OUT_DIR = r.default_out_dir(os.path.join(CAPTURE_ROOT, "out", NAME))
S = {"scene": None}
FOLDED_GROUPS = ("Meta Road", "Snapshot")
SETUP_VIEW_WIDTH_CM = 9000.0
SETUP_VIEW_CENTRE = (0.0, 0.0, 250.0)
# The viewport between the two widened panels is taller than wide, so the three-quarter camera's 35 degrees would show
# the sky: the setup looks down steeply enough that the viewport's top edge still meets the ground.
SETUP_PITCH, SETUP_YAW = -60.0, -40.0
POINTER_REST = (800, 8)                     # the window's title bar
# The Landscape mode draws its brush where the pointer last crossed the terrain: the pointer leaves the viewport by its
# far top-left corner, so the brush stands small at the edge of the picture.
BRUSH_CORNER = r.ViewportFrac(0.01, 0.01)
# The Landscape panel is widened so the Edit Layers list shows the layer's whole name (RoadSplines), by its splitter
# with the viewport, and narrowed back before the video.
PANEL_WIDER_PX = 110
SPLITTER_RIGHT_OF_PANEL_PX = 3
PANEL = {"right": None}
# The Details panel is widened too, by its splitter with the viewport, so the Landscape field's value column shows the
# set Landscape's name whole; narrowed back before the video.
DETAILS_WIDER_PX = 170
SPLITTER_LEFT_OF_DETAILS_PX = 3
DETAILS = {"left": None}

VIDEO_CENTRE = (0.0, 0.0, 300.0)
VIDEO_WIDTH_CM = 7000.0
RAISE_CM = 450.0
SIDEWAYS_CM = -1400.0       # north: away from the camera's side of the street
DRAG_FRAMES = 40
GLIDE_FRAMES = 12
REST_FRAMES = 12


def select_street_actor():
    unreal.get_editor_subsystem(unreal.EditorActorSubsystem).set_selected_level_actors(S["scene"].actors[:1])


def setup_camera():
    rotation = unreal.Rotator(roll=0.0, pitch=SETUP_PITCH, yaw=SETUP_YAW)
    forward = rotation.get_forward_vector()
    distance = cameras._distance(SETUP_VIEW_WIDTH_CM)
    x, y, z = SETUP_VIEW_CENTRE
    return unreal.Vector(x - forward.x * distance, y - forward.y * distance, z - forward.z * distance), rotation


def _splitter(rn):
    x, y, w, h = rn.ed.tab_rect(landscape_scenes.LANDSCAPE_TAB)
    return x + w + SPLITTER_RIGHT_OF_PANEL_PX, y + h / 2.0


def widen_panel(rn):
    """The panel's splitter to PANEL_WIDER_PX right of where it stood before the Details panel was widened (that drag
    may have taken some of the panel's width, by an amount that varies)."""
    sx, sy = _splitter(rn)
    yield from r.drag((sx, sy), (PANEL["right"] + PANEL_WIDER_PX, sy), frames=12)(rn)
    for _ in range(landscape_scenes.SETTLE_FRAMES // 3):
        yield
    unreal.log(f"[docs_capture] landscape: panel splitter {sx:.0f} -> {_splitter(rn)[0]:.0f}")


def narrow_panel(rn):
    sx, sy = _splitter(rn)
    yield from r.drag((sx, sy), (PANEL["right"], sy), frames=12)(rn)
    for _ in range(landscape_scenes.SETTLE_FRAMES // 3):
        yield


def _details_splitter(rn):
    x, y, w, h = rn.ed.tab_rect(DETAILS_TAB)
    return x - SPLITTER_LEFT_OF_DETAILS_PX, y + h / 2.0


def widen_details(rn):
    PANEL["right"] = _splitter(rn)[0]
    sx, sy = _details_splitter(rn)
    DETAILS["left"] = sx
    yield from r.drag((sx, sy), (sx - DETAILS_WIDER_PX, sy), frames=12)(rn)
    for _ in range(landscape_scenes.SETTLE_FRAMES // 3):
        yield
    unreal.log(f"[docs_capture] landscape: details splitter {sx:.0f} -> {_details_splitter(rn)[0]:.0f}")


def narrow_details(rn):
    sx, sy = _details_splitter(rn)
    yield from r.drag((sx, sy), (DETAILS["left"], sy), frames=12)(rn)
    for _ in range(landscape_scenes.SETTLE_FRAMES // 3):
        yield


def fold(groups):
    return [step for group in groups for step in (r.click(r.Text(group, tab=DETAILS_TAB)), r.wait(5))]


class _MiddlePoint:
    """mr.GizmoDrag's scene for the street's middle point: its 'end' is that point, wherever it stands."""

    def end_location(self, road, high_s):
        return landscape_scenes.middle_point(S["scene"])


MIDDLE = {"scene": _MiddlePoint()}


def _offset_middle(dz=0.0, dy=0.0):
    def target(scene):
        p = landscape_scenes.middle_point(S["scene"])
        return unreal.Vector(p.x, p.y + dy, p.z + dz)
    return target


up = mr.GizmoDrag(MIDDLE, ROAD, True, "z", _offset_middle(dz=RAISE_CM))
aside = mr.GizmoDrag(MIDDLE, ROAD, True, "y", _offset_middle(dy=SIDEWAYS_CM))


def middle_at(rn):
    return r.World(landscape_scenes.middle_point(S["scene"]))


def middle_selected():
    addresses = mr.selection()
    ok = len(addresses) == 1 and "/P#" in addresses[0]
    if not ok:
        unreal.log_warning(f"[docs_capture] selection is {addresses}")
    return ok


def drag(gizmo):
    return [r.move(gizmo.grab, frames=GLIDE_FRAMES), r.press(), r.wait(3),
            r.move(gizmo.at(1.0), frames=DRAG_FRAMES), r.release(), r.wait(REST_FRAMES)]


r.run([
    r.window(),
    *landscape_scenes.landscape_scene_steps(S, landscape_scenes.curved_street),
    # The Details panel on the street's actor, locked, then the Landscape mode with its Edit Layers list.
    r.call(select_street_actor),
    r.open_tab("LevelEditorSelectionDetails"),
    r.wait(10),
    r.click(landscape_scenes.details_lock_button),
    r.wait(5),
    r.mode(LANDSCAPE_MODE, settle=landscape_scenes.SETTLE_FRAMES),
    r.close_tabs("Content Browser", "Output Log", "Outliner", "World Partition", "Message Log"),
    *fold(FOLDED_GROUPS),
    # The Details panel first: a drag of its splitter shares the width it takes among the panels left of it. The
    # Landscape panel's drag is the last move over the viewport, from its left edge, so the brush stays at the corner.
    widen_details,
    widen_panel,
    r.check(r.text_visible("Fit Mode", DETAILS_TAB), "the Details panel does not show the street's Landscape group"),
    r.check(r.text_visible(landscape_scenes.ROAD_SPLINES_LAYER), "the Edit Layers list does not show RoadSplines"),
    r.camera(setup_camera, settle=20),
    r.move(BRUSH_CORNER, frames=6),
    r.move(POINTER_REST, frames=6),          # off every control: no tooltip
    r.wait(landscape_scenes.SETTLE_FRAMES),
    r.still("setup"),
    co.mark("setup",
            co.Callout(r.Text(landscape_scenes.ROAD_SPLINES_LAYER), side="right"),
            co.Callout(r.Text("Landscape", tab=DETAILS_TAB, index=1)),
            co.Callout(r.Text("Fit Mode", tab=DETAILS_TAB)),
            co.Callout(co.Around(r.Text("Landscape Layer", tab=DETAILS_TAB), r.Text("Rebuild", tab=DETAILS_TAB)),
                       box=True)),
    # The panels put back as they were: the Landscape panel's width, the groups open, the lock off.
    narrow_details,
    narrow_panel,
    *fold(FOLDED_GROUPS),
    r.click(landscape_scenes.details_lock_button),
    r.leave_mode(LANDSCAPE_MODE),

    # The paint still: the paint layers, Gravel on the street's verge, the Preview; then the meadow again for the video.
    *landscape_scenes.paint_layer_steps(),
    *mr.enter(),
    r.call(lambda: landscape_scenes.paint_on(S["scene"])),
    r.wait(landscape_scenes.LANDSCAPE_UPDATE_FRAMES),
    r.call(lambda: landscape_scenes.log_verge_weights(S["scene"])),
    r.check(lambda: landscape_scenes.verge_weight(S["scene"]) >= landscape_scenes.MIN_VERGE_WEIGHT,
            "the street's verge carries no Gravel paint"),
    r.camera(*cameras.three_quarter(VIDEO_CENTRE, VIDEO_WIDTH_CM), settle=20),
    *mr.result_view(S),
    r.move(POINTER_REST, frames=6),
    r.wait(landscape_scenes.SETTLE_FRAMES),
    r.still("paint"),
    r.selection_outline(True),
    *mr.view(mr.VIEW_SCHEMATIC),
    r.call(lambda: landscape_scenes.paint_off(S["scene"])),
    r.wait(landscape_scenes.LANDSCAPE_UPDATE_FRAMES),

    # The video: the middle point dragged up, then sideways.
    r.camera(*cameras.three_quarter(VIDEO_CENTRE, VIDEO_WIDTH_CM), settle=20),
    *mr.select_road(S, ROAD),
    *mr.open_spline_mode(),
    r.click(middle_at),
    r.wait(mr.SELECT_FRAMES),
    r.check(middle_selected, "the click did not select the street's middle point"),
    *mr.view(mr.VIEW_PREVIEW),
    r.record("follow-road", "window"),
    r.wait(5),
    *drag(up),
    *drag(aside),
    r.stop(),
], out_dir=OUT_DIR, name=NAME, deliver=[
    r.picture("setup", "img/integrations/landscape-setup.png", crop="window"),
    r.video("follow-road", "img/integrations/landscape-follow-road.mp4", crop="viewport"),
    r.picture("paint", "img/integrations/landscape-paint.png", crop="viewport"),
])
