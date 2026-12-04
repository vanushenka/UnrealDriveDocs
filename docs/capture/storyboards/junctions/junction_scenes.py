"""Scenes of the junctions pages that the shared scenes do not hold yet.

The crossing of model/crossing.mrn with traffic lights, its controller on the actor of the approach roads (the lights'
own actor): a controller draws every light of its own actor, linked or not, so a light not linked yet can be clicked
and linked. The scene of roads_scenes.crossing_with_signals puts the controller on the junction's actor instead, where
a light not linked is not drawn. Nothing is saved.
"""

import json
import math
import os
import sys

import unreal

CAPTURE_ROOT = os.environ.get("DOCS_CAPTURE_ROOT") or os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(CAPTURE_ROOT, "storyboards", "roads"))

import roads_scenes  # noqa: E402  (the signal and controller types, the ids, the names)
from docs_capture import scenes  # noqa: E402
from docs_capture.ue import CaptureError  # noqa: E402

DOCUMENT = "crossing.mrn"
PHASE_NAMES = ("North-south", "East-west")


def approaches(doc):
    """The approach roads of the document's junction, in the order of their ids."""
    home = doc["junctions"][0]["extensions"]["METAROAD"]["home"]
    return sorted((road for road in doc["roads"] if road["actor"] != home), key=lambda road: road["id"])


def crossing_with_signals(out_dir, unlinked=()):
    """model/crossing.mrn with a vehicle light on the last metre of the first right lane of each approach (the lane that
    enters the junction) and a controller on the approaches' actor linking every light but those of the approaches in
    `unlinked` (indexes in the order of their ids), two phases: north-south green, east-west green. Roads by document
    id; the scene's `controller` is the component, `approaches` the approach ids in that order, `signal_ids` {approach
    id: the light's id}, `signals` {approach id: (base, head)} the world locations (cm) of each light's foot on its lane
    and of its head."""
    with open(os.path.join(scenes.MODEL_DIR, DOCUMENT), encoding="utf-8") as handle:
        doc = json.load(handle)
    doc["types"]["Signal"] = roads_scenes.SIGNAL_TYPE
    doc["types"]["MetaTrafficController"] = roads_scenes.CONTROLLER_TYPE
    arms = approaches(doc)
    owners = {road["actor"] for road in arms}
    if len(owners) != 1:
        raise CaptureError(f"the approaches of {DOCUMENT} stand on {len(owners)} actors, the scene expects one")
    links, headings, lanes, signal_ids = [], [], {}, {}
    for index, road in enumerate(arms):
        points = [point["p"] for point in road["spline"]["points"]]
        length = sum(math.dist(a, b) for a, b in zip(points, points[1:]))
        signal_id = f"{roads_scenes.SIGNAL_ID_PREFIX:06x}{index:026x}"
        lane = road["layout"]["sections"][0]["right"][0]["lanes"][0]
        lane["attributes"] = {"Signal": {"keys": [{"s": round(length - roads_scenes.SIGNAL_BEFORE_END_M, 6),
                                                   "value": {"signalId": signal_id,
                                                             "zOffset": roads_scenes.SIGNAL_HEAD_CM}}]}}
        lanes[road["id"]] = lane["width"]["keys"][0]["value"]
        signal_ids[road["id"]] = signal_id
        if index in unlinked:
            continue
        links.append({"signalId": signal_id, "spline": {"road": road["id"]}})
        headings.append(roads_scenes._arm_heading(road))
    phases = [{"name": PHASE_NAMES[0], "duration": roads_scenes.PHASE_SECONDS,
               "signalStates": ["green" if h == "ns" else "red" for h in headings]},
              {"name": PHASE_NAMES[1], "duration": roads_scenes.PHASE_SECONDS,
               "signalStates": ["green" if h == "ew" else "red" for h in headings]}]
    doc["components"] = [{"id": roads_scenes.CONTROLLER_ID, "actor": owners.pop(), "type": "MetaTrafficController",
                          "displayName": roads_scenes.CONTROLLER_NAME, "signals": links, "phases": phases}]
    path = os.path.join(out_dir, "crossing-signals-on-approaches.mrn")
    os.makedirs(out_dir, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        json.dump(doc, handle, indent=1)
    scene = scenes.read_document(path, {road["id"]: road["id"] for road in arms})
    controllers = [component for actor in scene.actors
                   for component in actor.get_components_by_class(unreal.MetaTrafficController)]
    if len(controllers) != 1:
        raise CaptureError(f"the document made {len(controllers)} traffic controllers")
    scene.controller = controllers[0]
    scene.approaches = [road["id"] for road in arms]
    scene.signal_ids = signal_ids
    scene.signals = {}
    for road_id, lane_width_m in lanes.items():
        spline = scene.road(road_id)
        s = spline.get_spline_length() - roads_scenes.SIGNAL_BEFORE_END_M * roads_scenes.CM
        base = spline.get_location_at_distance_along_spline(s, unreal.SplineCoordinateSpace.WORLD)
        right = spline.get_right_vector_at_distance_along_spline(s, unreal.SplineCoordinateSpace.WORLD)
        base = base + right * (lane_width_m * roads_scenes.CM / 2.0)
        scene.signals[road_id] = (base, base + unreal.Vector(0.0, 0.0, roads_scenes.SIGNAL_HEAD_CM))
    return scene
