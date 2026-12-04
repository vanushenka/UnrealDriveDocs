"""The picture of introduction/About.md (shot list: docs/capture/shots/intro/About.json).

  img/intro/about-interchange.png   a built junction of a shipped sample level in the Preview, three-quarter view

The scene is a sample level the plugin ships, opened as it is and only looked at: nothing is saved. Its roads are
rebuilt in memory as the out-of-date notice's Rebuild does (the viewport then shows no notice), the map-tile windows
the sample keeps over its ground are hidden for the picture, and every road actor is selected, because the Preview
builds the meshes of the selected actors only (mr.result_view: no selection drawing over them).

Several cameras are taken: the whole level, and each of its largest junction actors from two sides; the board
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
# The largest junction actors of a sample taken, each from two sides.
JUNCTIONS_TAKEN = 3
# Three-quarter views: the library's pitch, and the two sides each junction is seen from (yaw, degrees).
PITCH_DEG = cameras.THREE_QUARTER_PITCH
YAWS_DEG = (cameras.THREE_QUARTER_YAW, cameras.THREE_QUARTER_YAW + 180.0)
# The subject's width over the junction actor's extent: the junction fills about 60-70 % of the frame.
JUNCTION_MARGIN = 1.0
# An actor wider than this holds long roads besides its junctions: not framed as a junction.
MAX_JUNCTION_WIDTH_CM = 15000.0
LEVEL_MARGIN = 0.85
PREVIEW_FRAMES = 120          # The Preview's meshes of every road of the sample.
CAMERA_SETTLE = 20
# The still delivered: chosen by looking at a run's candidates.
PICK = "roundabout_level_a"

S = {}                        # sample -> {"scene": Scene, "junctions": [(centre, width)], "level": (centre, width)}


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
        up_to_date, asked, refusal, cancelled, left = unreal.MetaRoadBlueprintLibrary.rebuild_road_actors(roads, False)
        unreal.log(f"[docs_capture] {key}: rebuild {up_to_date} of {asked} up to date; refusal {refusal!r}, "
                   f"cancelled {cancelled}, left {list(left)}")
        if up_to_date != asked or refusal or cancelled:
            raise CaptureError(f"rebuild of {key}'s roads: {up_to_date} of {asked} up to date; {refusal} {list(left)}")
        classes = {}
        for actor in _actors().get_all_level_actors():
            name = actor.get_class().get_name()
            classes[name] = classes.get(name, 0) + 1
            if name == TILE_WINDOW_CLASS:
                actor.set_is_temporarily_hidden_in_editor(True)
        unreal.log(f"[docs_capture] {key}: actors by class {classes}")
        junctions = []
        for actor in roads:
            count = len(actor.get_editor_property("junctions"))
            centre, width = _extent([actor])
            unreal.log(f"[docs_capture] {key}: {actor.get_actor_label()} junctions {count}, "
                       f"roads {len(actor.get_components_by_class(unreal.RoadSplineComponent))}, "
                       f"centre ({centre.x / 100:.0f}, {centre.y / 100:.0f}, {centre.z / 100:.0f}) m, width {width / 100:.0f} m")
            if count and width <= MAX_JUNCTION_WIDTH_CM:
                junctions.append((width, centre, actor.get_actor_label()))
        junctions.sort(key=lambda j: -j[0])
        S[key] = {
            "scene": scenes.Scene(roads, {}),
            "junctions": [(centre, width * JUNCTION_MARGIN, label) for width, centre, label in junctions],
            "level": _extent(roads),
        }
        _actors().set_selected_level_actors([])
        unreal.SystemLibrary.execute_console_command(world, f"r.BackbufferQuantizationDitheringOverride {scenes.DITHER_BITS}")
    return r.call(step)


def three_quarter(centre, width, yaw):
    """The library's three-quarter camera, seen from another side."""
    rotation = unreal.Rotator(roll=0.0, pitch=PITCH_DEG, yaw=yaw)
    forward = rotation.get_forward_vector()
    distance = width / (cameras.SUBJECT_FILL * 2.0 * math.tan(math.radians(cameras.FOV_DEG) / 2.0))
    return (unreal.Vector(centre.x - forward.x * distance, centre.y - forward.y * distance,
                          centre.z - forward.z * distance), rotation)


def at_junction(key, index, yaw):
    def framing():
        junctions = S[key]["junctions"]
        if index >= len(junctions):
            raise CaptureError(f"{key} has {len(junctions)} junction actors, asked for #{index}")
        centre, width, label = junctions[index]
        unreal.log(f"[docs_capture] {key} j{index}: {label}, width {width / 100:.0f} m, yaw {yaw}")
        return three_quarter(centre, width, yaw)
    return framing


def at_level(key, yaw):
    def framing():
        centre, width = S[key]["level"]
        return three_quarter(centre, width * LEVEL_MARGIN, yaw)
    return framing


def takes(key):
    ref = {}

    def scene():
        ref["scene"] = S[key]["scene"]
    steps = [open_sample(key), *mr.enter(), r.call(scene), *mr.result_view(ref), r.wait(PREVIEW_FRAMES), r.compiled()]
    for side, yaw in zip("ab", YAWS_DEG):
        steps += [r.camera(at_level(key, yaw), settle=CAMERA_SETTLE), r.still(f"{key}_level_{side}")]
    for index in range(JUNCTIONS_TAKEN):
        for side, yaw in zip("ab", YAWS_DEG):
            steps += [r.when(lambda k=key, i=index: i < len(S[k]["junctions"]),
                             r.camera(at_junction(key, index, yaw), settle=CAMERA_SETTLE)),
                      r.when(lambda k=key, i=index: i < len(S[k]["junctions"]), r.still(f"{key}_j{index}_{side}"))]
    steps.append(r.selection_outline(True))
    return steps


r.run([
    r.window(),
    *takes("roundabout"),
    *takes("komenda"),
], out_dir=OUT_DIR, name=NAME, deliver=[
    r.picture(PICK, "img/intro/about-interchange.png", crop="viewport"),
])
