"""The picture of introduction/About.md (shot list: docs/capture/shots/intro/About.json).

  img/intro/about-interchange.png   a built junction of a shipped sample level in the Preview, three-quarter view

The scene is a sample level the plugin ships, opened as it is and only looked at: nothing is saved. Its roads are
rebuilt in memory as the out-of-date notice's Rebuild does (the viewport then shows no notice), the map-tile windows
the sample keeps over its ground are hidden for the picture, and every road actor is selected, because the Preview
builds the meshes of the selected actors only (mr.result_view: no selection drawing over them).

VIEWS lists the cameras taken, each at a road actor of the sample (a junction's actor) or at the whole level; the board
delivers the one chosen (PICK).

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
SAMPLES = {
    "komenda": "/MetaRoad/MetaRoad/Samples/Komenda",
    "roundabout": "/MetaRoad/MetaRoad/Samples/BigRoundabout",
}
# The map-tile windows a sample keeps over its ground (satellite pictures, "NO DATA" squares): hidden for the picture.
TILE_WINDOW_CLASS = "TileMapWindow"
LEVEL = None                  # A view of the whole level rather than of one actor.
# Komenda's largest crossing: a dual carriageway crossed by a street, with slip roads.
KOMENDA_CROSSING = "RoadActor30"
# BigRoundabout's ring and its arms.
ROUNDABOUT = "RoadActor"
# (still, sample, the actor framed or LEVEL, the subject's width over the actor's extent, camera yaw in degrees). The
# pitch is the library's three-quarter one.
VIEWS = (
    ("roundabout_a", "roundabout", ROUNDABOUT, 0.75, cameras.THREE_QUARTER_YAW),
    ("roundabout_b", "roundabout", ROUNDABOUT, 0.75, cameras.THREE_QUARTER_YAW + 180.0),
    ("roundabout_c", "roundabout", ROUNDABOUT, 0.75, cameras.THREE_QUARTER_YAW + 90.0),
    ("komenda_a", "komenda", KOMENDA_CROSSING, 1.3, cameras.THREE_QUARTER_YAW + 180.0),
    ("komenda_b", "komenda", KOMENDA_CROSSING, 1.6, cameras.THREE_QUARTER_YAW + 180.0),
    ("komenda_c", "komenda", KOMENDA_CROSSING, 1.4, cameras.THREE_QUARTER_YAW + 150.0),
    ("komenda_d", "komenda", KOMENDA_CROSSING, 1.4, cameras.THREE_QUARTER_YAW + 210.0),
)
PREVIEW_FRAMES = 120          # The Preview's meshes of every road of the sample.
CAMERA_SETTLE = 20
# The still delivered: chosen by looking at a run's candidates.
PICK = "komenda_b"

S = {}                        # sample -> {"scene": Scene, "extents": {actor label: (centre, width)}, "level": ...}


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


def open_sample(key):
    def step():
        world = unreal.EditorLoadingAndSavingUtils.load_map(SAMPLES[key])
        if world is None:
            raise CaptureError(f"the sample level {SAMPLES[key]} did not open")
        roads = _road_actors()
        if not roads:
            raise CaptureError(f"the sample level {SAMPLES[key]} holds no MetaRoad actor")
        # As the out-of-date notice's Rebuild does: the viewport then shows no notice (nothing is saved).
        up_to_date, asked, refusal, cancelled, left = unreal.MetaRoadBlueprintLibrary.rebuild_road_actors(roads, False)
        if up_to_date != asked or refusal or cancelled:
            raise CaptureError(f"rebuild of {key}'s roads: {up_to_date} of {asked} up to date; {refusal} {list(left)}")
        for actor in _actors().get_all_level_actors():
            if actor.get_class().get_name() == TILE_WINDOW_CLASS:
                actor.set_is_temporarily_hidden_in_editor(True)
        S[key] = {
            "scene": scenes.Scene(roads, {}),
            "extents": {actor.get_actor_label(): _extent([actor]) for actor in roads},
            "level": _extent(roads),
        }
        _actors().set_selected_level_actors([])
        # As the boards' own stage does: no dithering noise over the 8-bit output.
        unreal.SystemLibrary.execute_console_command(world, f"r.BackbufferQuantizationDitheringOverride {scenes.DITHER_BITS}")
    return r.call(step)


def three_quarter(centre, width, yaw):
    """The library's three-quarter camera (cameras.three_quarter), seen from another side."""
    rotation = unreal.Rotator(roll=0.0, pitch=cameras.THREE_QUARTER_PITCH, yaw=yaw)
    forward = rotation.get_forward_vector()
    distance = width / (cameras.SUBJECT_FILL * 2.0 * math.tan(math.radians(cameras.FOV_DEG) / 2.0))
    return (unreal.Vector(centre.x - forward.x * distance, centre.y - forward.y * distance,
                          centre.z - forward.z * distance), rotation)


def framing(key, actor, margin, yaw):
    def at():
        if actor is LEVEL:
            centre, width = S[key]["level"]
        elif actor in S[key]["extents"]:
            centre, width = S[key]["extents"][actor]
        else:
            raise CaptureError(f"no road actor {actor!r} in {key}: {sorted(S[key]['extents'])}")
        return three_quarter(centre, width * margin, yaw)
    return at


def takes(key):
    ref = {}

    def scene():
        ref["scene"] = S[key]["scene"]
    steps = [open_sample(key), *mr.enter(), r.call(scene), *mr.result_view(ref), r.wait(PREVIEW_FRAMES)]
    for still, sample, actor, margin, yaw in VIEWS:
        if sample == key:
            steps += [r.camera(framing(key, actor, margin, yaw), settle=CAMERA_SETTLE), r.still(still)]
    steps.append(r.selection_outline(True))
    return steps


r.run([
    r.window(),
    *[step for key in SAMPLES if any(view[1] == key for view in VIEWS) for step in takes(key)],
], out_dir=OUT_DIR, name=NAME, deliver=[
    r.picture(PICK, "img/intro/about-interchange.png", crop="viewport"),
])
