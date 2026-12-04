"""The pictures of integrations/TileWindow.md (shot list: docs/capture/shots/io/TileWindow.json).

  img/io/tile-window-under-road.png      a Tile Map Window (source OSM, Zoom 18, Window Size 6 x 6) under a road laid
                                         along a street of its map, from above in Schematic
  img/io/tile-window-world-space.mp4     a window with Use World Coordinate Space on (Zoom 18, 4 x 4) dragged sideways
                                         with the move gizmo: it shows the next part of the map under its new place
  img/io/tile-window-world-space.png     the video's poster: the window after the drag

The tiles are the OpenStreetMap street map, the first source of the plugin's list, fetched by the editor as for a user.
Run through capture.py (docs/capture/README.md); output: DOCS_CAPTURE_OUT, else docs/capture/out/<name>.
"""

import importlib, os, sys

CAPTURE_ROOT = os.environ.get("DOCS_CAPTURE_ROOT") or os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(CAPTURE_ROOT, "py"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import docs_capture.ue, docs_capture.runner, docs_capture.scenes, docs_capture.cameras, docs_capture.metaroad
for module in (docs_capture.ue, docs_capture.runner, docs_capture.scenes, docs_capture.cameras, docs_capture.metaroad):
    importlib.reload(module)   # Several boards run in one editor: each reloads the library.
import tile_window_scenes as tw
importlib.reload(tw)
import unreal
from docs_capture import cameras, scenes
from docs_capture import metaroad as mr
from docs_capture import runner as r

NAME = "TileWindow"
OUT_DIR = r.default_out_dir(os.path.join(CAPTURE_ROOT, "out", NAME))
S = {"window": None}

# Frames for the window's tiles to arrive (fetched, or read from the host's disk) and be drawn.
TILE_FRAMES = 300
REST = r.ViewportFrac(0.98, 0.97)

# The still: a 6 x 6 window; the view as wide as the viewport's pixels at the tiles' own resolution (a 256 px tile
# 93 m across at zoom 18 and this latitude), so the tiles are sharp and the road's lanes read.
UNDER_SIZE = 6
VIEWPORT_PX = 1144
TILE_M = 93.0
UNDER_VIEW_M = VIEWPORT_PX * TILE_M / 256

# The video: a 4 x 4 window in world space dragged this far east (cm), about one and a half tiles; the view holds the
# window before and after, the strip it moves into the only bare ground.
WORLD_SIZE = 4
DRAG_CM = 14000.0
WORLD_VIEW_MARGIN = 1.04
WARM_FRAMES = 200
GLIDE_FRAMES = 12
DRAG_FRAMES = 50
REST_FRAMES = 45


def build_under_road():
    scenes.new_stage()
    S["window"] = tw.place_tile_window(tw.PLACE_LAT, tw.PLACE_LON, tw.PLACE_ZOOM, UNDER_SIZE)


def under_road_camera():
    origin, extent = tw.window_bounds(S["window"])
    return cameras.top(unreal.Vector(origin.x, origin.y, 0.0), UNDER_VIEW_M * 100.0 * cameras.SUBJECT_FILL)


def build_world_space():
    scenes.new_stage()
    S["window"] = tw.place_tile_window(tw.PLACE_LAT, tw.PLACE_LON, tw.PLACE_ZOOM, WORLD_SIZE, world_space=True)


def world_space_camera():
    origin, extent = tw.window_bounds(S["window"])
    width = (2.0 * extent.x + DRAG_CM) * WORLD_VIEW_MARGIN
    return cameras.top(unreal.Vector(origin.x + DRAG_CM / 2.0, origin.y, 0.0), width * cameras.SUBJECT_FILL)


def move_window(x_cm):
    S["window"].set_actor_location(unreal.Vector(x_cm, 0.0, tw.TILE_WINDOW_Z_CM), False, False)


def select_window():
    unreal.get_editor_subsystem(unreal.EditorActorSubsystem).set_selected_level_actors([S["window"]])


class _WindowPivot:
    """mr.GizmoDrag's scene: its 'end' is the tile window's pivot, where the move gizmo stands."""

    def end_location(self, road, high_s):
        return S["window"].get_actor_location()


drag = mr.GizmoDrag({"scene": _WindowPivot()}, "window", True, "x",
                    lambda scene: scene.end_location("window", True) + unreal.Vector(DRAG_CM, 0.0, 0.0))


r.run([
    r.window(),
    # The still: the window under a road laid along the boulevard's northern carriageway.
    r.call(build_under_road),
    *mr.enter(),
    mr.tiles_visibility(True),
    *mr.view(mr.VIEW_SCHEMATIC),
    r.camera(under_road_camera, settle=10),
    r.wait(TILE_FRAMES),
    r.call(tw.lay_street_road),
    r.wait(30),
    r.jump(REST),
    r.wait(10),
    r.still("under_road"),
    # The video: a window in world space dragged east.
    r.call(build_world_space),
    *mr.enter(),
    mr.tiles_visibility(True),
    *mr.view(mr.VIEW_SCHEMATIC),
    r.camera(world_space_camera, settle=10),
    r.wait(TILE_FRAMES),
    # Not recorded: the tiles of the window's new place fetched once, so they show as the drag ends.
    r.call(move_window, DRAG_CM),
    r.wait(WARM_FRAMES),
    r.call(move_window, 0.0),
    r.wait(WARM_FRAMES),
    r.call(select_window),
    r.gizmo(True),
    r.wait(10),
    r.jump(r.ViewportFrac(0.5, 0.9)),
    r.record("world_space", "window"),
    r.wait(15),
    r.move(drag.grab, frames=GLIDE_FRAMES),
    r.press(),
    r.wait(3),
    r.move(drag.at(1.0), frames=DRAG_FRAMES),
    r.release(),
    r.wait(REST_FRAMES),
    r.stop(),
    r.still("after"),
], out_dir=OUT_DIR, name=NAME, deliver=[
    r.picture("under_road", "img/io/tile-window-under-road.png", crop="viewport"),
    r.video("world_space", "img/io/tile-window-world-space.mp4", crop="viewport"),
    r.picture("after", "img/io/tile-window-world-space.png", crop="viewport"),
])
