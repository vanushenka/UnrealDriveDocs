"""The picture of introduction/About.md (shot list: docs/capture/shots/intro/About.json).

  img/intro/about-interchange.png   the BigRoundabout sample's ring and arms in the Preview, three-quarter view

The scene is a sample level the plugin ships, opened as it is and only looked at: nothing is saved. Its roads are
rebuilt in memory as the out-of-date notice's Rebuild does (the viewport then shows no notice), the map-tile windows
the sample keeps over its ground are hidden for the picture, and every road actor is selected, because the Preview
builds the meshes of the selected actors only (mr.result_view: no selection drawing over them).

The camera looks at the ring from the side of its east arm, the one whose lanes carry the sample's painted marks (lane
lines, arrows, hatched islands), so they stand in the foreground. Komenda's large crossing was the other candidate: it
carries no marks in the Preview.

Run through capture.py (docs/capture/README.md); output: DOCS_CAPTURE_OUT, else docs/capture/out/<name>.
"""

import importlib
import math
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
for module in (docs_capture.ue, docs_capture.runner, docs_capture.scenes, docs_capture.cameras, docs_capture.metaroad):
    importlib.reload(module)   # Several boards run in one editor: each reloads the library.
from docs_capture import cameras, scenes
from docs_capture import metaroad as mr
from docs_capture import runner as r
from docs_capture.ue import CaptureError

NAME = "About"
OUT_DIR = r.default_out_dir(os.path.join(CAPTURE_ROOT, "out", NAME))
SAMPLE = "/MetaRoad/MetaRoad/Samples/BigRoundabout"
# The map-tile windows a sample keeps over its ground (satellite pictures, "NO DATA" squares): hidden for the picture.
TILE_WINDOW_CLASS = "TileMapWindow"
# The actor framed: the ring and its arms (the sample's other actor is a lone road east of it).
RING_ACTOR = "RoadActor"
# The ring's width over its actor's extent: the ring fills about 70 % of the frame, its arms run out of it.
RING_MARGIN = 0.7
# The library's three-quarter view turned so the marked east arm comes to the front left (degrees).
YAW_DEG = cameras.THREE_QUARTER_YAW - 90.0
PREVIEW_FRAMES = 120          # The Preview's meshes of every road of the sample.
CAMERA_SETTLE = 20

S = {"scene": None, "ring": None}


def _actors():
    return unreal.get_editor_subsystem(unreal.EditorActorSubsystem)


def _road_actors():
    return [a for a in _actors().get_all_level_actors() if isinstance(a, unreal.MetaRoad)]


def _extent(actors):
    """(centre, width) of the actors' bounds: width is the larger of the extents along x and y (cm)."""
    lo = [math.inf] * 3
    hi = [-math.inf] * 3
    for actor in actors:
        origin, extent = actor.get_actor_bounds(False)
        for i, (o, e) in enumerate(((origin.x, extent.x), (origin.y, extent.y), (origin.z, extent.z))):
            lo[i] = min(lo[i], o - e)
            hi[i] = max(hi[i], o + e)
    centre = unreal.Vector((lo[0] + hi[0]) / 2.0, (lo[1] + hi[1]) / 2.0, (lo[2] + hi[2]) / 2.0)
    return centre, max(hi[0] - lo[0], hi[1] - lo[1])


def open_sample():
    world = unreal.EditorLoadingAndSavingUtils.load_map(SAMPLE)
    if world is None:
        raise CaptureError(f"the sample level {SAMPLE} did not open")
    roads = _road_actors()
    rings = [actor for actor in roads if actor.get_actor_label() == RING_ACTOR]
    if len(rings) != 1:
        raise CaptureError(f"the sample level {SAMPLE} holds {len(rings)} actors labelled {RING_ACTOR!r}; its road "
                           f"actors: {sorted(actor.get_actor_label() for actor in roads)}")
    # As the out-of-date notice's Rebuild does: the viewport then shows no notice (nothing is saved).
    up_to_date, asked, refusal, cancelled, left = unreal.MetaRoadBlueprintLibrary.rebuild_road_actors(roads, False)
    if up_to_date != asked or refusal or cancelled:
        raise CaptureError(f"rebuild of the sample's roads: {up_to_date} of {asked} up to date; {refusal} {list(left)}")
    for actor in _actors().get_all_level_actors():
        if actor.get_class().get_name() == TILE_WINDOW_CLASS:
            actor.set_is_temporarily_hidden_in_editor(True)
    S["scene"] = scenes.Scene(roads, {})
    S["ring"] = _extent(rings)
    _actors().set_selected_level_actors([])
    # As the boards' own stage does: no dithering noise over the 8-bit output.
    unreal.SystemLibrary.execute_console_command(world, f"r.BackbufferQuantizationDitheringOverride {scenes.DITHER_BITS}")


def ring_view():
    """The library's three-quarter camera (cameras.three_quarter) at the ring, turned by YAW_DEG."""
    centre, width = S["ring"]
    rotation = unreal.Rotator(roll=0.0, pitch=cameras.THREE_QUARTER_PITCH, yaw=YAW_DEG)
    forward = rotation.get_forward_vector()
    distance = width * RING_MARGIN / (cameras.SUBJECT_FILL * 2.0 * math.tan(math.radians(cameras.FOV_DEG) / 2.0))
    return (unreal.Vector(centre.x - forward.x * distance, centre.y - forward.y * distance,
                          centre.z - forward.z * distance), rotation)


r.run([
    r.window(),
    r.call(open_sample),
    *mr.enter(),
    *mr.result_view(S),                                 # every road actor selected, the Preview, no outline
    r.wait(PREVIEW_FRAMES),
    r.camera(ring_view, settle=CAMERA_SETTLE),
    r.still("roundabout"),
    r.selection_outline(True),
], out_dir=OUT_DIR, name=NAME, deliver=[
    r.picture("roundabout", "img/intro/about-interchange.png", crop="viewport"),
])
