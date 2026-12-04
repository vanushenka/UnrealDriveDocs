"""Scenes of the roads pages: roads with driving lanes and sidewalks, laid through the plugin's Blueprint library
(unreal.MetaRoadNetworkLibrary) in the level the storyboard's stage made, then built as the level's Rebuild builds them.

Scene coordinates are metres, x east, y north, as the model documents' editor scripts write them
(model/build/editor_scene.py, whose helpers these scenes reuse). Nothing is saved.
"""

import os
import sys

import unreal

CAPTURE_ROOT = os.environ.get("DOCS_CAPTURE_ROOT") or os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(CAPTURE_ROOT, "model", "build"))

import editor_scene as ed  # noqa: E402  (the model documents' scene helpers)
from docs_capture import scenes  # noqa: E402
from docs_capture.ue import CaptureError  # noqa: E402

LIB = ed.LIB
CM = ed.CM
LANE = ed.LANE
WALK = ed.WALK
LANE_WIDTH_CM = 350.0
ROAD_LENGTH_M = 40.0
TWO_LANES_AND_WALK = [LANE, LANE, WALK]


def world():
    return unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()


def redraw(actors):
    """Every road of these actors drawn as it now stands. A road whose cross section a script replaced (the library's
    ReplaceLayout, SetOffsetKey, SetWidthKey) keeps the picture it was registered with -- no lanes -- until an edit in the
    editor refreshes it; the Schematic view then draws nothing of it. Hiding and showing it again refreshes the picture."""
    for actor in actors:
        for spline in actor.get_components_by_class(unreal.RoadSplineComponent):
            spline.set_visibility(False)
            spline.set_visibility(True)


def road(owner, points_m, left=ed.TWO_WAY, right=ed.TWO_WAY):
    """A road as the model documents' helper lays it (editor_scene.road), with the markings of the shipped road profile a
    person would draw it with (scenes.mark_as_profile); a cross section no shipped profile has stays unmarked."""
    made = ed.road(owner, points_m, left=left, right=right)
    scenes.mark_as_profile(made, [(0.0, left, right)])
    return made


def anything_selected():
    return bool(unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_selected_level_actors())


# Frames between the deselecting key and the check of what it left selected.
DESELECT_FRAMES = 8


def calm_end(empty_ground):
    """The steps that end a video on its result in its zones' colours: Escape selects nothing, as the level editor's
    Select None does; where it leaves something selected, a click on empty ground (`empty_ground`) does it -- a click
    that puts the viewport's orange focus frame round the picture, which Escape does not."""
    from docs_capture import runner as r
    return [
        r.focus_viewport(),
        r.tap("Escape"),
        r.wait(DESELECT_FRAMES),
        r.when(anything_selected, r.click(empty_ground)),
        r.wait(DESELECT_FRAMES),
    ]


def finish(roads):
    """Every MetaRoad actor of the level built as Rebuild builds it and drawn, nothing selected; the Scene of these
    roads."""
    actors = ed._metaroads()
    result = unreal.MetaRoadBlueprintLibrary.rebuild_road_actors(list(actors), False)
    up_to_date, asked, refusal, cancelled, left = result
    if up_to_date != asked or refusal or cancelled:
        raise CaptureError(f"rebuild of the scene's actors: {up_to_date} of {asked} up to date; {refusal} {list(left)}")
    redraw(actors)
    unreal.get_editor_subsystem(unreal.EditorActorSubsystem).set_selected_level_actors([])
    for name, spline in roads.items():
        points = [spline.get_location_at_spline_point(i, unreal.SplineCoordinateSpace.WORLD)
                  for i in range(spline.get_number_of_spline_points())]
        unreal.log(f"[docs_capture] road {name}: length {spline.get_spline_length():.0f} cm, points "
                   + ", ".join(f"({p.x:.0f}, {p.y:.0f}, {p.z:.0f})" for p in points))
    return scenes.Scene(list(actors), roads)


def straight_road(lanes=TWO_LANES_AND_WALK, length_m=ROAD_LENGTH_M):
    """One straight two-way road along x, centred on the origin, `lanes` on each side, on actor Roads; its roads
    {"road": spline}. Not built yet: the caller adds its keys, then finish()."""
    owner = ed.actor("Roads")
    half = length_m / 2.0
    return {"road": road(owner, [(-half, 0.0), (half, 0.0)], left=lanes, right=lanes)}


def two_roads_joined(lanes=TWO_LANES_AND_WALK, length_m=ROAD_LENGTH_M):
    """Road A west of the origin and road B east of it, in line along x, each `length_m` long with `lanes` on each side
    and on an actor of its own (with one selected, the other keeps its zones' colours); A's far end and B's start meet at
    the origin, joined. Not built yet: the caller adds its keys, then finish(). Roads {"A", "B"}."""
    a = road(ed.actor("Road A"), [(-length_m, 0.0), (0.0, 0.0)], left=lanes, right=lanes)
    b = road(ed.actor("Road B"), [(0.0, 0.0), (length_m, 0.0)], left=lanes, right=lanes)
    ed.done(LIB.create_link(world(), ed.end(a, True), ed.end(b, False)), "road A joined to road B")
    return {"A": a, "B": b}


def nearest_point(road_spline, near):
    """The road's point nearest the world location `near`: its index and location."""
    points = [(i, road_spline.get_location_at_spline_point(i, unreal.SplineCoordinateSpace.WORLD))
              for i in range(road_spline.get_number_of_spline_points())]
    return min(points, key=lambda each: (each[1] - near).length())


class PointHandle:
    """mr.GizmoDrag's scene for a point of a road: its 'end' is that point, the one nearest `near` (a world location)
    in the scene `scene_ref` holds, wherever the point stands when the drag measures it."""

    def __init__(self, scene_ref, near):
        self.scene_ref, self.near = scene_ref, near

    def end_location(self, road, high_s):
        return nearest_point(self.scene_ref["scene"].road(road), self.near)[1]


def station(road_spline, s_cm, right_cm=0.0):
    """The world location at station s (cm along the road) and right_cm to its right, on a straight road along x."""
    start = road_spline.get_location_at_spline_point(0, unreal.SplineCoordinateSpace.WORLD)
    # The level's +y runs south: right of a road running east.
    return unreal.Vector(start.x + s_cm, start.y + right_cm, start.z)


def four_ends_round_a_square(arm_m, gap_m):
    """Four two-way roads, one driving lane and a 2 m sidewalk each side, `arm_m` long, from the west, east, south and
    north; their ends stop `gap_m` from the origin round an empty square, each road's end its high end. Roads
    {"west", "east", "south", "north"}, built."""
    owner = ed.actor("Roads")
    far = gap_m + arm_m
    arms = {"west": ((-far, 0.0), (-gap_m, 0.0)), "east": ((far, 0.0), (gap_m, 0.0)),
            "south": ((0.0, -far), (0.0, -gap_m)), "north": ((0.0, far), (0.0, gap_m))}
    return finish({name: road(owner, list(points)) for name, points in arms.items()})


# -- the crossing of model/crossing.mrn with traffic lights -------------------------------------------------------------
# A Signal key on the last metre of every entering lane and a Meta Traffic Controller on the junction's actor that links
# them, written into a copy of the model document: a script cannot set a signal's id or a controller's links, a
# document can.

SIGNAL_TYPE = {"struct": "RoadLaneAttributeValueSignal", "interpolation": "step",
               "fields": {"signalId": "Guid", "kind": "enum:EMetaTrafficSignalKind", "zOffset": "double",
                          "country": "string", "type": "string", "subType": "string"},
               "units": {"zOffset": "cm"},
               "extensions": {"METAROAD": {"class": "/Script/MetaRoad.RoadLaneAttributeSignalDescriptor"}}}
CONTROLLER_TYPE = {"kind": "component",
                   "fields": {"displayName": "string", "delay": "double", "syncReference": "component",
                              "autoAdvance": "bool", "signals": "array<MetaTrafficSignalLink>",
                              "phases": "array<MetaTrafficPhase>", "onPhaseChanged": "FMetaTrafficPhaseChanged"},
                   "units": {"delay": "s", "phases[].duration": "s"},
                   "extensions": {"METAROAD": {"class": "/Script/MetaRoad.MetaTrafficController"}}}
SIGNAL_BEFORE_END_M = 1.0
SIGNAL_HEAD_CM = 450.0
PHASE_SECONDS = 20.0
CONTROLLER_ID = f"{0xc0de:04x}{1:028x}"
SIGNAL_ID_PREFIX = 0x5160a1
CONTROLLER_NAME = "Crossing lights"


def _arm_heading(road):
    """'ns' for an arm along y, 'ew' for one along x."""
    first, last = road["spline"]["points"][0]["p"], road["spline"]["points"][-1]["p"]
    return "ns" if abs(last[1] - first[1]) > abs(last[0] - first[0]) else "ew"


def crossing_with_signals(out_dir, unlinked=()):
    """model/crossing.mrn with a vehicle light on the last metre of the first right lane of each arm (the lane that
    enters the junction) and a controller on the junction's actor linking every light but those of the arms in
    `unlinked` (indexes of the arms in the order of their ids), two phases: north-south green, east-west green. Roads by document id,
    plus "controller": the component."""
    import json
    import math
    with open(os.path.join(scenes.MODEL_DIR, "crossing.mrn"), encoding="utf-8") as handle:
        doc = json.load(handle)
    doc["types"]["Signal"] = SIGNAL_TYPE
    doc["types"]["MetaTrafficController"] = CONTROLLER_TYPE
    home = doc["junctions"][0]["extensions"]["METAROAD"]["home"]
    arms = [road for road in doc["roads"] if road["actor"] != home]
    links, headings = [], []
    for index, road in enumerate(sorted(arms, key=lambda road: road["id"])):
        points = [point["p"] for point in road["spline"]["points"]]
        length = sum(math.dist(a, b) for a, b in zip(points, points[1:]))
        signal_id = f"{SIGNAL_ID_PREFIX:06x}{index:026x}"
        lane = road["layout"]["sections"][0]["right"][0]["lanes"][0]
        lane["attributes"] = {"Signal": {"keys": [{"s": round(length - SIGNAL_BEFORE_END_M, 6),
                                                   "value": {"signalId": signal_id, "zOffset": SIGNAL_HEAD_CM}}]}}
        if index in unlinked:
            continue
        links.append({"signalId": signal_id, "spline": {"road": road["id"]}})
        headings.append(_arm_heading(road))
    phases = [{"name": "North-south", "duration": PHASE_SECONDS,
               "signalStates": ["green" if h == "ns" else "red" for h in headings]},
              {"name": "East-west", "duration": PHASE_SECONDS,
               "signalStates": ["green" if h == "ew" else "red" for h in headings]}]
    doc["components"] = [{"id": CONTROLLER_ID, "actor": home, "type": "MetaTrafficController",
                          "displayName": CONTROLLER_NAME, "signals": links, "phases": phases}]
    path = os.path.join(out_dir, "crossing-signals.mrn")
    os.makedirs(out_dir, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        json.dump(doc, handle, indent=1)
    scene = scenes.read_document(path, {road["id"]: road["id"] for road in arms})
    controllers = [component for actor in scene.actors
                   for component in actor.get_components_by_class(unreal.MetaTrafficController)]
    if len(controllers) != 1:
        raise CaptureError(f"the document made {len(controllers)} traffic controllers")
    scene.controller = controllers[0]
    return scene


# -- closed loops on a road -----------------------------------------------------------------------------------------------

def closed_loop(owner, points_m, zone_spec, mode):
    """A ring of straight sides through points_m on `owner`, no lanes, filled with the zone `zone_spec` (the plugin's
    zone grammar: 'Sidewalk', 'Driving@<material path>') in surface mode `mode`."""
    from metaroad_mcp import convert
    result, ring = LIB.add_road_spline(owner, [ed.world_point(p) for p in points_m], unreal.RoadSplinePointType.LINEAR)
    ed.done(result, "a loop's outline")
    ed.done(LIB.set_closed_loop(ring, True), "the loop closed")
    ed.done(LIB.set_loop_fill(ring, convert.zone(zone_spec), mode), f"the loop filled with {zone_spec}")
    return ring


def road_with_loops(island_m, crossing_m, arrow_m, crossing_zone, arrow_zone):
    """The straight road of straight_road() and three loops on its actor: a refuge island (Sidewalk, Surface) on the
    reference line, a crossing's fill and an arrow (each Inlay, in the zones given). Roads {"road", "island",
    "crossing", "arrow"}, built."""
    roads = straight_road()
    owner = roads["road"].get_owner()
    roads["island"] = closed_loop(owner, island_m, "Sidewalk", unreal.RoadSurfaceMode.SURFACE)
    roads["crossing"] = closed_loop(owner, crossing_m, crossing_zone, unreal.RoadSurfaceMode.INLAY)
    roads["arrow"] = closed_loop(owner, arrow_m, arrow_zone, unreal.RoadSurfaceMode.INLAY)
    return finish(roads)


# -- an interchange: a road on a bridge over another, four ramps between them -------------------------------------------

INTERCHANGE_HALF_M = 40.0
BRIDGE_M = 6.0
RAMP_FAR_M = 22.0          # how far from the crossing point a ramp leaves or meets a through road
RAMP_MID_M = 8.0           # the ramp's middle point, on the quadrant's diagonal
OUTER_LANE_M = 5.25        # the middle of a through road's outer lane (two lanes of 3.5 m each way)
HIGHWAY = [LANE, LANE]


def _turned(point, quarter_turns):
    x, y = point[0], point[1]
    for _ in range(quarter_turns):
        x, y = -y, x
    return (x, y) + tuple(point[2:])


def interchange_open():
    """A through road west to east on the ground and one south to north on a bridge 6 m up, two driving lanes each way,
    and four one-way ramps, one in each quadrant, each a right turn from one through road to the other: each ramp's start
    lands on the road it leaves and its end on the road it joins, as slip roads -- eight junctions joined by roads, not
    yet one junction. Roads {"main", "cross", "ramp0".."ramp3"}."""
    owner = ed.actor("Roads")
    main = road(owner, [(-INTERCHANGE_HALF_M, 0.0, 0.0), (INTERCHANGE_HALF_M, 0.0, 0.0)], left=HIGHWAY, right=HIGHWAY)
    cross = road(owner, [(0.0, -INTERCHANGE_HALF_M, BRIDGE_M), (0.0, INTERCHANGE_HALF_M, BRIDGE_M)],
                    left=HIGHWAY, right=HIGHWAY)
    roads = {"main": main, "cross": cross}
    # Ramp 0, south-west: off the eastbound lanes of the ground road (south of its line), onto the southbound lanes of the
    # bridge (west of its line). The others are it turned a quarter at a time about the crossing point.
    ramp0 = [(-RAMP_FAR_M, -OUTER_LANE_M), (-RAMP_MID_M, -RAMP_MID_M), (-OUTER_LANE_M, -RAMP_FAR_M)]
    for k in range(4):
        start_on_main = k % 2 == 0
        heights = (0.0, BRIDGE_M / 2.0, BRIDGE_M) if start_on_main else (BRIDGE_M, BRIDGE_M / 2.0, 0.0)
        points = [_turned(p, k) + (h,) for p, h in zip(ramp0, heights)]
        ramp = ed.road(owner, points, left=[], right=[LANE])
        leaves, joins = (main, cross) if start_on_main else (cross, main)
        ed.done(LIB.land_end(ed.end(ramp, False), leaves, unreal.BodyCut.ONE_SIDE), f"ramp {k} leaves")
        ed.done(LIB.land_end(ed.end(ramp, True), joins, unreal.BodyCut.ONE_SIDE), f"ramp {k} joins")
        roads[f"ramp{k}"] = ramp
    return finish(roads)


T_MAIN_POINTS_M = [(-30.0, 0.0), (30.0, 0.0)]


def t_junction(side_points_m, main_points_m=T_MAIN_POINTS_M):
    """A main road west to east through `main_points_m` (60 m), one driving lane and a 2 m sidewalk each side; a side
    road through `side_points_m` from the south, its end just past the main road's reference line, landed at the full
    width: a T-junction MetaRoad builds. Each road on an actor of its own: with one selected, the other keeps its zones'
    colours. Roads {"main", "side"}."""
    main = road(ed.actor("Main road"), main_points_m)
    side = road(ed.actor("Side road"), side_points_m)
    ed.done(LIB.land_end(ed.end(side), main, unreal.BodyCut.FULL_WIDTH), "T-junction")
    return finish({"main": main, "side": side})


def slip_road(main_points_m, slip_points_m):
    """A main road west to east through `main_points_m`, two driving lanes each way and no sidewalk; a one-way slip road of
    one lane through `slip_points_m` from the south-west, its end landed on the main road's side as a slip road (one side's
    cut), joining the eastbound lanes. Each road on an actor of its own. Roads {"main", "slip"}."""
    main = road(ed.actor("Main road"), main_points_m, left=HIGHWAY, right=HIGHWAY)
    slip = ed.road(ed.actor("Slip road"), slip_points_m, left=[], right=[LANE])
    ed.done(LIB.land_end(ed.end(slip), main, unreal.BodyCut.ONE_SIDE), "slip road")
    return finish({"main": main, "slip": slip})
