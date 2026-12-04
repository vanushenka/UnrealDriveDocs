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
# hills, a Landscape attribute on its centre line with three keys, the middle one with Side Offset 1200 and Side Falloff
# 3000, the outer two with none and a short falloff. The keys are written before the Landscape is set on the actor, so
# the terrain is drawn once with them. The middle key stands where the street runs along the flank of the hill to its
# north: the flattened band and its slope widen there and narrow again towards the outer keys.
#
# The camera stands south of the street, square to it over the middle key and high, looking north at the hillside, so
# the band's edge runs across the picture from the first key to the last. The sun is lowered further from behind the
# camera: a slope facing it is lit much brighter than the flat band, so the band's edge reads.

NAME = "LandscapeAttribute"
OUT_DIR = r.default_out_dir(os.path.join(CAPTURE_ROOT, "out", NAME))
S = {"scene": None}
KIND = "Landscape"
CENTRE_LINE = 0
FIRST_SPAN = 0
KEYS = [  # (station m from the street's start, fields)
    (20.0, "(LayerFactor=1,SideFalloff=600,SideOffset=0,HeightOffset=50)"),
    (55.0, "(LayerFactor=1,SideFalloff=3000,SideOffset=1200,HeightOffset=50)"),
    (90.0, "(LayerFactor=1,SideFalloff=600,SideOffset=0,HeightOffset=50)"),
]
VIEW_CENTRE = (0.0, -600.0, 250.0)     # a little north of the street: the hillside it runs along
VIEW_WIDTH_CM = 5400.0                 # the three keys (70 m apart) and a margin
VIEW_PITCH, VIEW_YAW = -55.0, -90.0    # high, looking north, square to the street
LOW_SUN = unreal.Rotator(roll=0.0, pitch=-20.0, yaw=landscape_scenes.SUN_ROTATION.yaw)


def view_camera():
    rotation = unreal.Rotator(roll=0.0, pitch=VIEW_PITCH, yaw=VIEW_YAW)
    forward = rotation.get_forward_vector()
    distance = cameras._distance(VIEW_WIDTH_CM)
    x, y, z = VIEW_CENTRE
    return unreal.Vector(x - forward.x * distance, y - forward.y * distance, z - forward.z * distance), rotation


def sun(rotation):
    def turn():
        actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
        for actor in actors.get_all_level_actors():
            if actor.get_actor_label() == landscape_scenes.STAGE_SUN:
                actor.set_actor_rotation(rotation, False)
    return turn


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
    r.camera(view_camera, settle=20),
    *mr.result_view(S),
    r.wait(landscape_scenes.SETTLE_FRAMES),
    r.still("band-stage-sun"),
    r.call(sun(LOW_SUN)),
    r.wait(landscape_scenes.SETTLE_FRAMES),
    r.still("band"),
    r.call(sun(landscape_scenes.SUN_ROTATION)),
    r.selection_outline(True),
], out_dir=OUT_DIR, name=NAME, deliver=[
    r.picture("band", "img/attributes/landscape-band.png", crop="viewport"),
])
