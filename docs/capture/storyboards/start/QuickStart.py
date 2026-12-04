"""The pictures of getting-started/QuickStart.md (shot list: docs/capture/shots/start/QuickStart.json).

The page's own sequence on one road: the level editor's mode list open, Create > Spline and four clicks (recorded), the
road before Create New Actor, the road in the Preview view, a lane added by its right-click menu (recorded), the Bake
panel, and the baked road with the mode off. Top camera while drawing and editing, three-quarter for the mesh.

Run through capture.py (docs/capture/README.md); output: DOCS_CAPTURE_OUT, else docs/capture/out/<name>.
"""

import importlib
import os
import sys

import unreal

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
import quick_start_scenes
for module in (docs_capture.ue, docs_capture.runner, docs_capture.scenes, docs_capture.cameras, docs_capture.metaroad,
               docs_capture.callouts, quick_start_scenes):
    importlib.reload(module)   # Several boards run in one editor: each reloads the library.
from docs_capture import callouts as co
from docs_capture import metaroad as mr
from docs_capture import runner as r
from docs_capture.ue import CaptureError
import quick_start_scenes as qs

NAME = "QuickStart"
OUT_DIR = r.default_out_dir(os.path.join(CAPTURE_ROOT, "out", NAME))
ROAD = "road 1"
P = mr.PANEL_TAB
# The three-quarter camera on the one road, for the Preview and the baked result: turned further across the road than
# the standard camera and aimed past the road's middle towards its near end, so that the road spans most of the
# viewport's width with its near end in, in the panel's viewport and in the wider one with the mode off alike. Worked
# out for road 1's 72 m and its 17 m with the borders: its corners stand within 81 % of the viewport's half-width from
# the centre sideways, and within 43 % of it up and down.
ROAD_CAMERA_PITCH_DEG = -35.0
ROAD_CAMERA_YAW_DEG = -50.0
ROAD_CAMERA_AIM_M = (-16.0, 6.0)
ROAD_CAMERA_DISTANCE_M = 32.0
CM = 100.0
# The result is a viewport picture of the size of the others, the viewport beside the mode's panel; with the mode off
# the panel is gone and the viewport takes its place. For the result the main window is narrowed by the panel's width,
# so the viewport has the size it had beside the panel (and the same camera the same view), then given back its size.
PANEL_VIEWPORT = {"size": None}
# The Bake panel's Generation Mode that saves nothing: the baked meshes stay unsaved assets.
NO_AUTOSAVE = "Auto Generate But Do Not Autosave"
# The level editor's mode list: the toolbar's drop-down (its label names the active mode), the mode's entry in it, and
# an entry that only the open list shows.
MODE_LIST = "Meta Road Mode"
MODE_ITEM = "Meta Road"
MODE_ITEM_HINT = "Landscape"
MENU_FRAMES = 8
# A document tab the host may keep open behind the level's from another board (the window picture shows that row): a
# tab behind another is not visible, so it is brought to the front by its id, then closed by its label.
PROJECT_SETTINGS_ID = "ProjectSettings"
PROJECT_SETTINGS = "Project Settings"
# A point on the driving lane right of the road's line (the road runs along x; its first driving lane is 3.75 m wide).
LANE_AT = r.World(unreal.Vector(0.0, 187.5, 0.0))
ADD_LANE_TO_RIGHT = "Add Lane to Right"

B = qs.Board()


def road_camera():
    """The camera of ROAD_CAMERA_*: (location, rotation) for r.camera."""
    rotation = unreal.Rotator(roll=0.0, pitch=ROAD_CAMERA_PITCH_DEG, yaw=ROAD_CAMERA_YAW_DEG)
    forward = rotation.get_forward_vector()
    aim = unreal.Vector(ROAD_CAMERA_AIM_M[0] * CM, ROAD_CAMERA_AIM_M[1] * CM, 0.0)
    distance = ROAD_CAMERA_DISTANCE_M * CM
    return (unreal.Vector(aim.x - forward.x * distance, aim.y - forward.y * distance, aim.z - forward.z * distance),
            rotation)


def note_panel_viewport(rn):
    """The size of the viewport beside the mode's panel, kept for the result's cut."""
    _, _, width, height = rn.ed.viewport_rect()
    PANEL_VIEWPORT["size"] = (width, height)
    return
    yield


def narrow_window(rn):
    """With the mode off: the main window narrowed until the viewport is as wide as it was beside the mode's panel."""
    if PANEL_VIEWPORT["size"] is None:
        raise CaptureError("the viewport beside the mode's panel was not measured before the result")
    _, _, width, _ = rn.ed.viewport_rect()
    window_width, window_height = rn.ed.window_size()
    yield from r.window(int(round(window_width - (width - PANEL_VIEWPORT["size"][0]))), window_height)(rn)
    _, _, width, height = rn.ed.viewport_rect()
    unreal.log(f"[docs_capture] QuickStart result: viewport {width:.0f} x {height:.0f}, beside the panel "
               f"{PANEL_VIEWPORT['size'][0]:.0f} x {PANEL_VIEWPORT['size'][1]:.0f}")
    if abs(width - PANEL_VIEWPORT["size"][0]) > 1:
        raise CaptureError(f"the narrowed window's viewport is {width:.0f} wide, not {PANEL_VIEWPORT['size'][0]:.0f}")


def baked():
    return any(a.get_actor_label().endswith("_Gen") for a in
               unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors())


r.run([
    r.window(),
    B.stage(),
    *mr.enter(),
    *mr.view(mr.VIEW_SCHEMATIC),
    B.top(qs.TOP_ROAD_1),
    r.click(r.Text(qs.CREATE_PALETTE, tab=P)),
    r.wait(mr.SELECT_FRAMES),
    # Step 1: the level editor's mode list open over the mode's panel, the pointer on Meta Road.
    r.open_tab(PROJECT_SETTINGS_ID),
    r.close_tabs(PROJECT_SETTINGS),
    r.wait(MENU_FRAMES),
    r.click(r.Text(MODE_LIST)),
    r.wait(MENU_FRAMES),
    r.check(r.text_visible(MODE_ITEM_HINT), "the mode list did not open"),
    r.move(r.Text(MODE_ITEM), frames=10),
    r.wait(MENU_FRAMES),
    r.still("mode-list"),
    co.mark("mode-list",
            co.Callout(r.Text(MODE_LIST), side="right", box=True),
            co.Callout(r.Text(MODE_ITEM), side="right", box=True),
            # The open list covers the palette's name and most of its tiles: its first tile stands for it.
            co.Callout(r.Text(qs.SPLINE_TILE, tab=P), side="below", box=True)),
    r.tap("Escape"),
    r.wait(MENU_FRAMES),
    r.click(qs.parking_spot),
    r.wait(MENU_FRAMES),
    r.check(lambda: not r.text_visible(MODE_ITEM_HINT)(), "the mode list stayed open"),
    qs.park(),
    # Steps 2-3: Create > Spline and four clicks; nothing selected as the recording starts. (The gizmo the video shows for a
    # moment as the tool opens is the tool's own construction plane, at the world's origin, not a selection.)
    *B.deselect(),
    r.record("draw", "window"),
    r.wait(10),
    *B.begin_road(),
    *B.points(qs.ROAD_1),
    r.wait(20),
    r.stop(),
    # Step 4: the road drawn, the bar with Create New Actor at the bottom of the viewport.
    r.still("accept"),
    co.mark("accept", co.Callout(r.Text(qs.CREATE_NEW_ACTOR), side="above", box=True)),
    *B.create_actor(ROAD),
    # Step 5: the Preview view of the road, still selected (its outline off: the picture shows the mesh); its editing
    # ended first, so the key hint beside an edited road is not in the picture.
    *B.fresh(),
    *B.let_go(qs.ROAD_1_LANE, qs.GROUND_ROAD_1),
    r.camera(road_camera, settle=10),
    *B.result_view(),
    qs.park(),
    qs.wait_seconds(qs.TOAST_SECONDS),
    r.still("preview"),
    note_panel_viewport,
    co.mark("preview", co.Callout(co.Around(r.Text(mr.VIEW_SCHEMATIC, tab=P), r.Text(mr.VIEW_PREVIEW, tab=P)),
                                  side="left", box=True)),
    r.selection_outline(True),
    *mr.view(mr.VIEW_SCHEMATIC),
    # Steps 6-7: Edit > Section; a driving lane clicked, then right-click > Add Lane to Right (recorded).
    *mr.open_tile(qs.EDIT_PALETTE, qs.SECTION_TILE),
    B.top(qs.TOP_ROAD_1),
    qs.park(),
    B.count_lanes(ROAD),
    # Nothing is moved in this gesture: the selected actor's move gizmo stays out of the recording.
    r.gizmo(False),
    r.record("add-lane", "window"),
    r.wait(10),
    r.click(LANE_AT),
    r.wait(qs.CLICK_FRAMES * 3),
    r.click(LANE_AT, button="right", frames=4),
    r.wait(MENU_FRAMES),
    r.check(r.text_visible(ADD_LANE_TO_RIGHT), "the lane's right-click menu has no " + ADD_LANE_TO_RIGHT),
    r.click(r.Text(ADD_LANE_TO_RIGHT), frames=16),
    r.wait(30),
    r.stop(),
    r.gizmo(True),
    r.check(B.lane_added(ROAD), "Add Lane to Right added no lane"),
    *B.fresh(),
    # Step 8: Create > Bake with the road selected, then Bake Selected.
    *mr.open_tile(qs.CREATE_PALETTE, qs.BAKE_TILE),
    qs.park(),
    qs.wait_seconds(qs.TOAST_SECONDS),
    r.still("bake"),
    co.mark("bake", co.Callout(r.Text(qs.BAKE_SELECTED, tab=P), side="above", box=True)),
    r.check(r.text_visible(NO_AUTOSAVE, P), "Bake would save its assets: Generation Mode is not " + NO_AUTOSAVE),
    r.click(r.Text(qs.BAKE_SELECTED, tab=P)),
    r.wait(qs.SETTLE_FRAMES),
    r.check(baked, "Bake Selected made no _Gen actor"),
    # The result: the mode off, the baked road.
    *B.deselect(),
    *B.leave_mode(),
    *B.deselect(),
    narrow_window,
    r.camera(road_camera, settle=10),
    qs.wait_seconds(qs.TOAST_SECONDS),
    r.still("result"),
    r.window(),
], out_dir=OUT_DIR, name=NAME, deliver=[
    r.picture("mode-list", "img/start/quick-start-mode-list.png", crop="window"),
    r.video("draw", "img/start/quick-start-draw.mp4"),
    r.picture("accept", "img/start/quick-start-accept.png"),
    r.picture("preview", "img/start/quick-start-preview.png"),
    r.video("add-lane", "img/start/quick-start-add-lane.mp4"),
    r.picture("bake", "img/start/quick-start-bake.png", crop="panel"),
    r.picture("result", "img/start/quick-start-result.png", crop="viewport"),
])
