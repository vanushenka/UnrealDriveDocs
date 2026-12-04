"""The pictures of attributes/SignalAttribute.md (shot list: docs/capture/shots/attributes/SignalAttribute.json).

The crossing of model/crossing.mrn with a Signal key on the right lane of each of its four approaches, 2 m before the
junction, and a Meta Traffic Controller on the approaches' actor linking all four (its first phase: east-west green,
north-south red). In Attribute mode, Signal clicked in the tree and the west approach's signal selected: the other
approaches, roads of the same actor, keep their signals drawn. Top camera, Schematic, the viewport.

The video: the crossing with no signals, each approach on an actor of its own (so the roads not selected keep their
zones' colours) and the controller on the west approach's actor, one phase. Signal clicked in the tree, the west
approach's right lane clicked and Signal pinned (a key at the lane's start), the key clicked and carried by the move
gizmo to 2 m before the junction, then right-click > Traffic Signal > Link to Crossing: the head turns red. The gizmo is
shown only while the key is moved (it would stand over the key the right-click needs).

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
for module in (docs_capture.ue, docs_capture.runner, docs_capture.scenes, docs_capture.cameras, docs_capture.metaroad):
    importlib.reload(module)   # Several boards run in one editor: each reloads the library.
import attribute_scenes
importlib.reload(attribute_scenes)
from docs_capture import cameras, scenes
from docs_capture import metaroad as mr
from docs_capture import runner as r

import json

NAME = "SignalAttribute"
OUT_DIR = r.default_out_dir(os.path.join(CAPTURE_ROOT, "out", NAME))
S = {"scene": None}

SIGNAL = "Signal"
SIGNAL_TYPE = {"struct": "RoadLaneAttributeValueSignal", "interpolation": "step", "fields": {},
               "extensions": {"METAROAD": {"class": "/Script/MetaRoad.RoadLaneAttributeSignalDescriptor"}}}
CONTROLLER = "MetaTrafficController"
CONTROLLER_TYPE = {"kind": "component", "fields": {},
                   "extensions": {"METAROAD": {"class": "/Script/MetaRoad.MetaTrafficController"}}}
CONTROLLER_PHASE_S = 20
# The approaches of model/crossing.mrn (their high ends at the junction), by the side they come from.
APPROACHES = {"west": "b07c46794c7306e4327b398a3e9f48ea", "east": "ad1f9e544b0984b1d8b42f9736a2db82",
              "north": "a2518de24c84a2d59179bdbf2e0ba92b", "south": "f8061afe49805b320a551b96be9e1df5"}
EAST_WEST = ("west", "east")
APPROACH_LENGTH_M = 27.0
BEFORE_JUNCTION_M = 2.0
SIGNAL_AT_M = APPROACH_LENGTH_M - BEFORE_JUNCTION_M
SELECTED = "west"
FRAME_WIDTH_CM = 3800.0


def signal_id(side):
    return attribute_scenes.stable_id("signal", side)


def own_actors(tree, by_id):
    """Each approach of the crossing moved onto an actor of its own (the selected road's other roads on its actor would
    draw as hidden lanes); returns the selected approach's actor, which holds the controller."""
    shared = by_id[APPROACHES[SELECTED]]["actor"]
    tree["actors"] = [actor for actor in tree["actors"] if actor["id"] != shared]
    for side, road_id in APPROACHES.items():
        actor = "Approach" + side.capitalize()
        by_id[road_id]["actor"] = actor
        tree["actors"].append({"id": actor, "derived": {"label": actor}})
    return by_id[APPROACHES[SELECTED]]["actor"]


def build():
    scenes.new_stage()
    with open(os.path.join(scenes.MODEL_DIR, "crossing.mrn"), encoding="utf-8") as handle:
        tree = json.load(handle)
    tree["types"][SIGNAL] = SIGNAL_TYPE
    tree["types"][CONTROLLER] = CONTROLLER_TYPE
    by_id = {road["id"]: road for road in tree["roads"]}
    links = []
    # The approaches stay on their one actor: the mode draws the signals of the selected road's actor only.
    actor = by_id[APPROACHES[SELECTED]]["actor"]
    for side, road_id in APPROACHES.items():
        road = by_id[road_id]
        lane = road["layout"]["sections"][0]["right"][0]["lanes"][0]   # R1: towards the junction
        lane["attributes"] = {SIGNAL: {"keys": [{"s": SIGNAL_AT_M, "value": {"signalId": signal_id(side)}}]}}
        links.append({"signalId": signal_id(side), "spline": {"road": road_id}})
    go = ["green" if side in EAST_WEST else "red" for side in APPROACHES]
    stop = ["red" if side in EAST_WEST else "green" for side in APPROACHES]
    tree["components"] = [{"id": attribute_scenes.stable_id("controller"), "actor": actor, "type": CONTROLLER,
                           "displayName": "Crossing", "signals": links,
                           "phases": [{"name": "East-West", "duration": CONTROLLER_PHASE_S, "signalStates": go},
                                      {"name": "North-South", "duration": CONTROLLER_PHASE_S, "signalStates": stop}]}]
    os.makedirs(OUT_DIR, exist_ok=True)
    path = os.path.join(OUT_DIR, "crossing-signals.mrn")
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(tree, handle, indent=1)
    S["scene"] = scenes.read_document(path, APPROACHES)


def selected_key():
    road = APPROACHES[SELECTED]
    with open(os.path.join(scenes.MODEL_DIR, "crossing.mrn"), encoding="utf-8") as handle:
        section_id = next(r for r in json.load(handle)["roads"] if r["id"] == road)["layout"]["sections"][0]["id"]
    return f"r:{road}/#{section_id}/R1/{SIGNAL}@{SIGNAL_AT_M:g}"


# -- the video: a signal placed and linked ---------------------------------------------------------------------------

CM = 100.0
# The west approach's right lane (R1, towards the junction): half a lane right of the reference line.
LANE_RIGHT_CM = 175.0
CLICK_LANE_AT_CM = 1000.0
SIGNAL_AT_CM = SIGNAL_AT_M * CM
# The west approach and the junction: the camera's centre and the width that fills 60 % of the frame. The centre stands
# north of the road (the level's -y), so the road sits low in the frame and the key's right-click menu, which opens
# upward from the click, shows whole under the viewport's top edge.
PLACE_CENTER_CM = (-1300.0, -1150.0, 0.0)
PLACE_WIDTH_CM = 3600.0
LINK_TO = "Link to Crossing"
GLIDE_FRAMES = 8
CLICK_SETTLE_FRAMES = 4
MENU_FRAMES = 12
DRAG_FRAMES = 32
END_FRAMES = 6
PLACE = {"scene": None}
signal_drag = attribute_scenes.key_drag(PLACE, SELECTED, 0.0, SIGNAL_AT_CM, LANE_RIGHT_CM)


def build_place():
    """The crossing with no signal, each approach on an actor of its own (own_actors), the controller (one phase, no link)
    on the west approach's actor."""
    scenes.new_stage()
    with open(os.path.join(scenes.MODEL_DIR, "crossing.mrn"), encoding="utf-8") as handle:
        tree = json.load(handle)
    tree["types"][SIGNAL] = SIGNAL_TYPE
    tree["types"][CONTROLLER] = CONTROLLER_TYPE
    by_id = {road["id"]: road for road in tree["roads"]}
    tree["components"] = [{"id": attribute_scenes.stable_id("controller"), "actor": own_actors(tree, by_id),
                           "type": CONTROLLER, "displayName": "Crossing", "signals": [],
                           "phases": [{"name": "East-West", "duration": CONTROLLER_PHASE_S, "signalStates": []}]}]
    os.makedirs(OUT_DIR, exist_ok=True)
    path = os.path.join(OUT_DIR, "crossing-controller.mrn")
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(tree, handle, indent=1)
    PLACE["scene"] = scenes.read_document(path, APPROACHES)


def west_lane(station_cm):
    return attribute_scenes.on_lane(PLACE, SELECTED, station_cm, LANE_RIGHT_CM)


place = [
    r.call(build_place),
    *mr.enter(),
    r.camera(lambda: cameras.top(PLACE_CENTER_CM, PLACE_WIDTH_CM), settle=10),
    *mr.select_road(PLACE, SELECTED),
    *mr.open_tile(mr.EDIT_PALETTE, attribute_scenes.ATTRIBUTE_TILE),
    *mr.view(mr.VIEW_SCHEMATIC),
    r.click(r.Text(SIGNAL, tab=mr.PANEL_TAB)),
    r.wait(mr.SELECT_FRAMES),
    r.gizmo(False),
    r.move(r.ViewportFrac(*attribute_scenes.POINTER_REST), frames=6),
    r.wait(10),
    r.record("place", "window"),
    r.wait(4),
    r.click(west_lane(CLICK_LANE_AT_CM), frames=GLIDE_FRAMES),
    r.wait(CLICK_SETTLE_FRAMES),
    r.check(attribute_scenes.lanes_selected(PLACE, SELECTED, "R1"), "the click did not select the west approach's right lane"),
    r.click(attribute_scenes.pin(SIGNAL), frames=GLIDE_FRAMES + 4),
    r.wait(CLICK_SETTLE_FRAMES + 2),
    r.click(west_lane(0.0), frames=GLIDE_FRAMES + 4),
    r.wait(CLICK_SETTLE_FRAMES),
    r.check(attribute_scenes.key_selected_near(SIGNAL, 0.0), "the click did not select the pinned Signal key"),
    r.gizmo(True),
    r.move(signal_drag.grab, frames=GLIDE_FRAMES),
    r.press(),
    r.wait(3),
    r.move(signal_drag.at(1.0), frames=DRAG_FRAMES),
    r.wait(3),
    r.release(),
    r.gizmo(False),
    r.click(west_lane(SIGNAL_AT_CM), button="right", frames=GLIDE_FRAMES),
    r.wait(MENU_FRAMES),
    r.check(r.text_visible(LINK_TO), "the key's right-click menu has no " + LINK_TO),
    r.move(r.Text(LINK_TO), frames=GLIDE_FRAMES + 4),
    r.wait(CLICK_SETTLE_FRAMES + 2),     # the pointer rests on the entry, as a reader's eye does, before the click
    r.click(r.Text(LINK_TO)),
    r.wait(END_FRAMES),
    r.stop(),
    r.check(attribute_scenes.key_selected_near(SIGNAL, SIGNAL_AT_M), "the Signal key does not stand 2 m before the junction"),
]


r.run([
    r.window(),
    r.call(build),
    *mr.enter(),
    r.camera(lambda: cameras.top((0.0, 0.0, 0.0), FRAME_WIDTH_CM), settle=10),
    *mr.select_road(S, SELECTED),
    *mr.open_tile(mr.EDIT_PALETTE, attribute_scenes.ATTRIBUTE_TILE),
    *mr.view(mr.VIEW_SCHEMATIC),
    r.click(r.Text(SIGNAL, tab=mr.PANEL_TAB)),
    r.wait(mr.SELECT_FRAMES),
    r.call(lambda: attribute_scenes.focus(selected_key())),
    r.wait(mr.SELECT_FRAMES),
    r.camera(lambda: cameras.top((0.0, 0.0, 0.0), FRAME_WIDTH_CM), settle=10),   # Focus framed the key: back to the crossing.
    r.move(r.ViewportFrac(*attribute_scenes.POINTER_REST), frames=6),
    r.wait(20),
    r.still("approaches"),
    *place,
], out_dir=OUT_DIR, name=NAME, deliver=[
    r.picture("approaches", "img/attributes/signal-attribute-approaches.png", crop="viewport"),
    r.video("place", "img/attributes/signal-attribute-place.mp4", crop="panel+viewport"),
])
