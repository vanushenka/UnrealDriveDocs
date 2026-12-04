"""The import's result on integrations/OpenStreetMap.md (shot list: docs/capture/shots/io/OpenStreetMap.json).

  img/io/openstreetmap-result.png            the editor after Import: the imported roads and junctions drawn on the
                                             level's Tile Map Window from above, the Outliner with the import's folder
                                             (three callouts)
  img/io/openstreetmap-result-junction.png   one built junction of the same import, closer and oblique, in the Preview

The import is the product's own: the window of the page's other pictures (osm_window.py), the same area drawn at the
Gate, the window's default options, Import pressed. The area's roads come from the first Overpass server that answers,
or, when DOCS_CAPTURE_OSM names an .osm file of the place (the public servers are often busy), from that file through
the window's Part of a File tab, cut at the same area; nothing imported is edited. The import's notice is not in the picture: it stands in a notification window of its own,
which the window capture leaves out.
The Preview draws the road meshes on the tiles' own plane, where the map covers them: the junction is taken with the
Visibility panel's Tiles Visibility off.
Run through capture.py (docs/capture/README.md); output: DOCS_CAPTURE_OUT, else docs/capture/out/<name>.
"""

import importlib, os, sys, time

CAPTURE_ROOT = os.environ.get("DOCS_CAPTURE_ROOT") or os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(CAPTURE_ROOT, "py"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import docs_capture.ue, docs_capture.runner, docs_capture.scenes, docs_capture.cameras, docs_capture.metaroad
import docs_capture.callouts
for module in (docs_capture.ue, docs_capture.runner, docs_capture.scenes, docs_capture.cameras, docs_capture.metaroad,
               docs_capture.callouts):
    importlib.reload(module)   # Several boards run in one editor: each reloads the library.
import tile_window_scenes, osm_window
for module in (tile_window_scenes, osm_window):
    importlib.reload(module)
import unreal
from docs_capture import cameras
from docs_capture import callouts as co
from docs_capture import metaroad as mr
from docs_capture import runner as r
from docs_capture.ue import CaptureError
import osm_window as ow

NAME = "OpenStreetMapResult"
OUT_DIR = r.default_out_dir(os.path.join(CAPTURE_ROOT, "out", NAME))
S = {"window": None}

# The import asks the servers in turn and builds the area: a busy public server may take minutes.
IMPORT_LIMIT_S = 600.0
# Frames with the window open and no progress dialog, after which the window is taken to have refused the import.
REFUSED_FRAMES = 300
OUTLINER = "Outliner"
OUTLINER_TAB_ID = "LevelEditorSceneOutliner"
# The import's folder: the Outliner's second row (under the world), one level deep. Window pixels from the Outliner
# tab's top-left corner: the row's top, its label's left end, the label's width and the row's height.
FOLDER_ROW_TOP_PX = 83.0
FOLDER_LABEL_LEFT_PX = 78.0
FOLDER_LABEL_W_PX = 160.0
OUTLINER_ROW_PX = 20.0
# The overview from above: the area's 500 m fill the viewport's height beside the mode panel and the Outliner.
OVERVIEW_VISIBLE_M = 620.0
# Places of the import, metres east and south of the middle of the window's tiles, read off the overview: a carriageway
# of Strasse des 17. Juni, and the junction where it meets Ebertstrasse (Platz des 18. Maerz).
ROAD_M = (-136.0, 104.0)
JUNCTION_M = (-34.0, 93.0)
JUNCTION_VIEW_M = 45.0
SETTLE_FRAMES = 120
# The .osm file of the place the import reads instead of a server, when set: a box round the area, every highway way.
OSM_FILE_ENV = "DOCS_CAPTURE_OSM"
FILE_HINT = "An .osm or .osm.pbf file"
FILE_FRAMES = 30


def _actors():
    return unreal.get_editor_subsystem(unreal.EditorActorSubsystem)


def imported():
    return [a for a in _actors().get_all_level_actors() if isinstance(a, unreal.MetaRoad)]


def build():
    S["window"] = ow.build(ow.GATE_LAT, ow.GATE_LON)


def from_file():
    """The window's Part of a File tab and the file DOCS_CAPTURE_OSM names, typed into its file box; none when unset."""
    path = os.environ.get(OSM_FILE_ENV)
    if not path:
        return []
    if not os.path.isfile(path):
        raise CaptureError(f"{OSM_FILE_ENV} names no file: {path}")
    return [
        r.click(r.Text("Part of a File")),
        r.wait(10),
        r.click(r.Text(FILE_HINT)),
        r.wait(5),
        r.type_text(os.path.abspath(path)),
        r.tap("Enter"),
        r.wait(FILE_FRAMES),
    ]


def wait_import(rn):
    """Import pressed: waits until the window closes (imported) or stands with no progress dialog (refused)."""
    start = time.monotonic()
    idle = 0
    while ow.is_open(rn):
        if time.monotonic() - start > IMPORT_LIMIT_S:
            raise CaptureError(f"the import still runs after {IMPORT_LIMIT_S} s")
        idle = 0 if rn.ed.modal_window() else idle + 1
        if idle > REFUSED_FRAMES:
            rn.save_still("refused", r.Window(ow.TITLE))
            raise CaptureError("the import window stays open: the import was refused (refused.png)")
        yield
    actors = imported()
    unreal.log(f"[docs_capture] OSM import: {len(actors)} MetaRoad actors after {time.monotonic() - start:.0f} s; "
               f"folder {actors[0].get_folder_path() if actors else None}")
    if not actors:
        raise CaptureError("the window closed with nothing imported")


def place(east_south_m):
    """A world point of the import, metres east and south of the middle of the window's tiles."""
    origin, _ = tile_window_scenes.window_bounds(S["window"])
    east, south = east_south_m
    return unreal.Vector(origin.x + east * 100.0, origin.y + south * 100.0, 0.0)


def on_screen(east_south_m):
    return lambda rn: r.World(place(east_south_m))


def overview():
    return cameras.top(place((0.0, 0.0)), OVERVIEW_VISIBLE_M * 100.0 * cameras.SUBJECT_FILL)


def junction_camera():
    return cameras.three_quarter(place(JUNCTION_M), JUNCTION_VIEW_M * 100.0)


def folder_row(rn):
    x, y, _, _ = rn.ed.tab_rect(OUTLINER)
    return co.Rect(x + FOLDER_LABEL_LEFT_PX, y + FOLDER_ROW_TOP_PX, FOLDER_LABEL_W_PX, OUTLINER_ROW_PX)


def mark_result(rn):
    """The shot list's three callouts: a road, a junction, the import's folder in the Outliner."""
    result = co.mark(
        "result",
        co.Callout(on_screen(ROAD_M), side="above"),
        co.Callout(on_screen(JUNCTION_M), side="right"),
        co.Callout(folder_row(rn), box=True, side="right"),
    )(rn)
    if result is not None:
        yield from result


def select_imported():
    _actors().set_selected_level_actors(imported())


r.run([
    r.window(),
    r.call(build),
    *mr.enter(),
    r.wait(30),
    *ow.open_window(),
    r.wait(10),
    *from_file(),
    *ow.draw_gate_area(),
    r.click(r.Text("Import"), opens_window=True),
    wait_import,
    # The overview: the roads as the mode draws them on the map, the Outliner opened on the import's folder.
    r.camera(overview, settle=10),
    r.open_tab(OUTLINER_TAB_ID),
    r.jump(r.ViewportFrac(0.98, 0.97)),
    r.wait(60),
    r.still("result"),
    mark_result,
    # The junction: the imported actors in the Preview, without their selection outline and the tiles; the Outliner
    # closed, so the viewport has the docs' width and the oblique camera sees no horizon.
    r.close_tabs(OUTLINER),
    r.call(select_imported),
    *mr.view(mr.VIEW_PREVIEW),
    r.selection_outline(False),
    mr.tiles_visibility(False),
    r.camera(junction_camera, settle=10),
    r.wait(SETTLE_FRAMES),
    r.still("junction", "viewport"),
    r.selection_outline(True),
], out_dir=OUT_DIR, name=NAME, deliver=[
    r.picture("result", "img/io/openstreetmap-result.png", crop="window"),
    r.picture("junction", "img/io/openstreetmap-result-junction.png", crop="viewport"),
])
