import importlib, os, sys

CAPTURE_ROOT = os.environ.get("DOCS_CAPTURE_ROOT") or os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(CAPTURE_ROOT, "py"))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "integrations"))
import docs_capture.ue, docs_capture.runner, docs_capture.scenes, docs_capture.cameras, docs_capture.metaroad
for module in (docs_capture.ue, docs_capture.runner, docs_capture.scenes, docs_capture.cameras, docs_capture.metaroad):
    importlib.reload(module)   # Several boards run in one editor: each reloads the library.
import landscape_scenes
importlib.reload(landscape_scenes)
import unreal
from docs_capture import cameras, scenes
from docs_capture import metaroad as mr
from docs_capture import runner as r

# The picture of attributes/LandscapeAttribute: the street of the Landscape page's scene (landscape_scenes) over the
# hills, a Landscape attribute on its centre line with three keys, the middle one with Side Offset 800 and Side Falloff
# 2500. The keys are written before the Landscape is set on the actor, so the terrain is drawn once with them. The
# middle key stands where the street crosses the flank of a hill: the flattened band and its slope widen there.

NAME = "LandscapeAttribute"
OUT_DIR = r.default_out_dir(os.path.join(CAPTURE_ROOT, "out", NAME))
S = {"scene": None}
KIND = "Landscape"
CENTRE_LINE = 0
FIRST_SPAN = 0
KEYS = [  # (station m from the street's start, fields)
    (20.0, "(LayerFactor=1,SideFalloff=1000,SideOffset=0,HeightOffset=50)"),
    (55.0, "(LayerFactor=1,SideFalloff=2500,SideOffset=800,HeightOffset=50)"),
    (90.0, "(LayerFactor=1,SideFalloff=1000,SideOffset=0,HeightOffset=50)"),
]
VIEW_CENTRE = (0.0, 0.0, 250.0)
VIEW_WIDTH_CM = 8000.0


def street_with_keys():
    scene = landscape_scenes.street()
    road = scene.road(landscape_scenes.ROAD)
    for station, fields in KEYS:
        scenes._done(unreal.MetaRoadNetworkLibrary.set_attribute_key(road, FIRST_SPAN, CENTRE_LINE, KIND,
                                                                     station * scenes.CM, fields),
                     f"the Landscape key at {station} m")
    return scene


r.run([
    r.window(),
    *landscape_scenes.landscape_scene_steps(S, street_with_keys),
    *mr.enter(),
    r.camera(*cameras.three_quarter(VIEW_CENTRE, VIEW_WIDTH_CM), settle=20),
    *mr.result_view(S),
    r.wait(landscape_scenes.SETTLE_FRAMES),
    r.still("band"),
    r.selection_outline(True),
], out_dir=OUT_DIR, name=NAME, deliver=[
    r.picture("band", "img/attributes/landscape-band.png", crop="viewport"),
])
