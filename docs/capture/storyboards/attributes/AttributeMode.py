"""The pictures of editing/AttributeMode.md (shot list: docs/capture/shots/attributes/AttributeMode.json).

The panel screenshot: a straight two-lane road whose right outer lane carries Speed keys at 0 m and 20 m; in Attribute
mode, Speed clicked in the tree and the key at 20 m selected, so the tree, the pin, the key, its overlay and the
Selection panel all show. Top camera, Schematic, the mode panel and the viewport, five numbered callouts.

The video: the same road without attributes; Speed clicked in the tree, the right outer lane clicked and Speed pinned
(a key at the lane's start), a right-click on the lane at 20 m > Add Key, and the new key carried by the move gizmo to
30 m, the overlay's S following. The gizmo is shown only while the key is moved.

Run through capture.py (or in the editor: py "<this file>"); output: DOCS_CAPTURE_OUT, else docs/capture/out/<name>.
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
for module in (docs_capture.ue, docs_capture.runner, docs_capture.scenes, docs_capture.cameras, docs_capture.metaroad,
               docs_capture.callouts):
    importlib.reload(module)   # Several boards run in one editor: each reloads the library.
import attribute_scenes
importlib.reload(attribute_scenes)
from docs_capture import callouts as co
from docs_capture import cameras, scenes
from docs_capture import metaroad as mr
from docs_capture import runner as r

NAME = "AttributeMode"
OUT_DIR = r.default_out_dir(os.path.join(CAPTURE_ROOT, "out", NAME))
S = {"scene": None}

P = mr.PANEL_TAB
CM = 100.0
KEY_AT_CM = 2000.0
# The right outer lane's middle: one lane and a half right of the reference line.
KEY_RIGHT_CM = 1.5 * attribute_scenes.LANE_WIDTH_M * CM
# The road a little larger than in the Speed page's picture: room for the callouts, and less of the gridded ground.
TOP_MARGIN = 0.7
# The tree's search box stands this far (window pixels) above the middle of the column header.
SEARCH_ABOVE_HEADER_PX = 30.0


def selected_key(rn):
    import unreal
    spline = S["scene"].road("road")
    space = unreal.SplineCoordinateSpace.WORLD
    at = spline.get_location_at_distance_along_spline(KEY_AT_CM, space)
    right = spline.get_right_vector_at_distance_along_spline(KEY_AT_CM, space)
    return r.World(at + right * KEY_RIGHT_CM)


speed_pin = attribute_scenes.pin(attribute_scenes.SPEED)


def tree_top_left(rn):
    """The search box's top left: the tree's box takes in the search box and the pin column."""
    return (speed_pin(rn)[0] - attribute_scenes.PIN_COLUMN_PX / 2.0,
            r.Text("Type", tab=P).resolve(rn)[1] - SEARCH_ABOVE_HEADER_PX)


# -- the video: Speed pinned, a key added by right-click and moved ------------------------------------------------------

CLICK_LANE_AT_CM = 1000.0
ADD_KEY_AT_CM = 2000.0
MOVE_KEY_TO_CM = 3000.0
ADD_KEY = "Add Key"
GLIDE_FRAMES = 10
MENU_FRAMES = 8
MENU_HOVER_FRAMES = 4
DRAG_FRAMES = 36
END_FRAMES = 6
new_key = attribute_scenes.key_drag(S, "road", ADD_KEY_AT_CM, MOVE_KEY_TO_CM, KEY_RIGHT_CM)
# The lane's right-click menu opens upward from the click and is taller than the room above the road in the middle of
# the frame: the video's camera stands this far north of the still's (viewport pixels), so the road sits lower and the
# whole menu shows under the viewport's top edge.
MENU_ROOM_PX = 80.0
VIEWPORT_WIDTH_PX = 1146.0   # the level viewport beside the mode panel


def video_camera():
    import unreal
    location, rotation = cameras.top_of(S, margin=TOP_MARGIN)()
    # Straight down with a 90 degree field of view, the viewport spans twice the camera's height; the top view's up
    # is north, the level's -y.
    cm_per_px = 2.0 * location.z / VIEWPORT_WIDTH_PX
    return (unreal.Vector(location.x, location.y - MENU_ROOM_PX * cm_per_px, location.z), rotation)


def plain_road():
    scenes.new_stage()
    lanes = lambda: [attribute_scenes.driving(), attribute_scenes.driving()]
    S["scene"] = attribute_scenes.straight_road(OUT_DIR, "plain-road.mrn", [attribute_scenes.section(lanes(), lanes())])


add_keys = [
    r.call(plain_road),
    *mr.enter(),
    r.camera(video_camera, settle=10),
    *mr.select_road(S, "road"),
    *mr.open_tile(mr.EDIT_PALETTE, attribute_scenes.ATTRIBUTE_TILE),
    *mr.view(mr.VIEW_SCHEMATIC),
    r.click(r.Text(attribute_scenes.SPEED, tab=P)),
    r.wait(mr.SELECT_FRAMES),
    r.gizmo(False),
    r.move(r.ViewportFrac(*attribute_scenes.POINTER_REST), frames=6),
    r.wait(10),
    r.record("add-keys", "window"),
    r.wait(3),
    r.click(attribute_scenes.on_lane(S, "road", CLICK_LANE_AT_CM, KEY_RIGHT_CM), frames=GLIDE_FRAMES),
    r.wait(mr.SELECT_FRAMES),
    r.check(attribute_scenes.lanes_selected(S, "road", "R2"), "the click did not select the right outer lane"),
    r.click(speed_pin, frames=GLIDE_FRAMES + 4),
    r.wait(8),
    r.click(attribute_scenes.on_lane(S, "road", ADD_KEY_AT_CM, KEY_RIGHT_CM), button="right", frames=GLIDE_FRAMES + 4),
    r.wait(MENU_FRAMES),
    r.check(r.text_visible(ADD_KEY), "the lane's right-click menu has no " + ADD_KEY),
    r.move(r.Text(ADD_KEY), frames=GLIDE_FRAMES),
    r.wait(MENU_HOVER_FRAMES),           # the pointer rests on the entry before the click
    r.click(r.Text(ADD_KEY)),
    r.wait(8),
    r.check(attribute_scenes.key_selected_near(attribute_scenes.SPEED, ADD_KEY_AT_CM / CM),
            "Add Key did not select a Speed key at 20 m"),
    r.gizmo(True),
    r.move(new_key.grab, frames=GLIDE_FRAMES),
    r.press(),
    r.wait(3),
    r.move(new_key.at(1.0), frames=DRAG_FRAMES),
    r.wait(3),
    r.release(),
    r.gizmo(False),
    r.wait(END_FRAMES),
    r.stop(),
    r.check(attribute_scenes.key_selected_near(attribute_scenes.SPEED, MOVE_KEY_TO_CM / CM),
            "the dragged Speed key does not stand at 30 m"),
]


r.run([
    r.window(),
    *attribute_scenes.selected_speed_key(S, OUT_DIR, "panel", margin=TOP_MARGIN),
    co.mark("panel",
            co.Callout(co.Around(tree_top_left, r.Text("Type", tab=P), r.Text("Cross Section", tab=P), r.Text("Sample", tab=P)),
                       box=True, side="right"),
            co.Callout(speed_pin, side="below"),
            co.Callout(selected_key, side="above"),
            co.Callout(r.Text("Speed Key"), side="left"),
            co.Callout(co.Around(r.Text("SOffset", tab=P), r.Text("Max Speed", tab=P)), box=True, side="right")),
    *add_keys,
], out_dir=OUT_DIR, name=NAME, deliver=[
    r.picture("panel", "img/attributes/attribute-mode-panel.png", crop="panel+viewport"),
    r.video("add-keys", "img/attributes/attribute-mode-add-keys.mp4", crop="panel+viewport"),
])
