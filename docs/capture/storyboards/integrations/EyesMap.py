"""The editor picture of integrations/Eyes.md (shot list: docs/capture/shots/integrations/Eyes.json); the page's other
three pictures are drawn without an editor by Eyes.py.

  img/integrations/eyes-contours-map.png   the eyes' contours view of a small area drawn over map tiles (the source
                                           OSM, grey, at half opacity)

The area: a Tile Map Window at its real place (Unter den Linden, Berlin) and four roads laid along the streets its
tiles show (io/tile_window_scenes.py); nothing is imported. The eyes' door draws it as the console command
`meta.road.Eyes.py view -Style=contours -Underlay="OSM;grey;opacity=0.5"` does, framed on a box of the area; the picture
is the door's own file, copied as it is (its legend band names the source and its credit).
Run through capture.py (docs/capture/README.md); output: DOCS_CAPTURE_OUT, else docs/capture/out/<name>. The host needs
the eyes' Python libraries (`meta.road.Eyes.py install`).
"""

import importlib, os, sys, shutil

CAPTURE_ROOT = os.environ.get("DOCS_CAPTURE_ROOT") or os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(CAPTURE_ROOT, "py"))
sys.path.insert(0, os.path.join(CAPTURE_ROOT, "storyboards", "io"))
import docs_capture.ue, docs_capture.runner, docs_capture.scenes, docs_capture.cameras, docs_capture.metaroad
for module in (docs_capture.ue, docs_capture.runner, docs_capture.scenes, docs_capture.cameras, docs_capture.metaroad):
    importlib.reload(module)   # Several boards run in one editor: each reloads the library.
import tile_window_scenes as tw
importlib.reload(tw)
import unreal
from docs_capture import scenes
from docs_capture import metaroad as mr
from docs_capture import runner as r
from docs_capture.ue import CaptureError

NAME = "EyesMap"
OUT_DIR = r.default_out_dir(os.path.join(CAPTURE_ROOT, "out", NAME))
STYLE = "contours"
UNDERLAY = "OSM;grey;opacity=0.5"
# The area framed, west,south,east,north in metres: the side streets' crossing of the boulevard. Its east edge lies a
# little past the roads' ends: at their very end the drawing came out narrower than the legend band, a white strip
# beside the tiles.
BOX = "-150,-140,250,110"
WINDOW_SIZE = 6
TILE_FRAMES = 120
# The picture as the docs name it, beside the board's other output (encode does not take it: copied by hand on publish,
# as Eyes.py's pictures are).
PICTURE = "eyes-contours-map.png"


def build():
    scenes.new_stage()
    tw.place_tile_window(tw.PLACE_LAT, tw.PLACE_LON, tw.PLACE_ZOOM, WINDOW_SIZE)
    tw.lay_area_roads()


def render():
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    folder = os.path.join(OUT_DIR, "eyes").replace("\\", "/")
    os.makedirs(folder, exist_ok=True)
    written, end_word, lines = unreal.MetaRoadEyesLibrary.look(
        world, ["view", f"-Style={STYLE}", f"-Underlay={UNDERLAY}", f"-Box={BOX}", "-Out=" + folder])
    for line in lines:
        unreal.log(f"[docs_capture] eyes: {line}")
    pictures = [os.path.join(root, name) for root, _, names in os.walk(folder) for name in names
                if name.endswith(f".{STYLE}.png")]
    if not written or len(pictures) != 1:
        raise CaptureError(f"the eyes drew no {STYLE} picture ({end_word}): {pictures}")
    shutil.copyfile(pictures[0], os.path.join(OUT_DIR, PICTURE))
    unreal.log(f"[docs_capture] {PICTURE}: {os.path.getsize(pictures[0]) // 1024} KB")


r.run([
    r.window(),
    r.call(build),
    *mr.enter(),
    r.wait(TILE_FRAMES),
    r.call(render),
], out_dir=OUT_DIR, name=NAME, deliver=[])
