"""The scene of the docs' first picture (introduction/About.md): a small town network MetaRoad built.

A crossing of an avenue (two lanes each way) and a street (one lane each way), both with sidewalks, at the origin; a side
street landed on the avenue east of it (a T); north of the crossing the street meets a roundabout, a one-way ring of two
lanes with three more arms. Each road stands on a MetaRoad actor of its own, the junctions are made through the network's
library (Make Junction, Land End) as the editor's tools make them. Crosswalks across the crossing's arms and turn arrows on
the lanes that enter it are added as the Crosswalk tool and the Attribute sub-mode add them.

Coordinates are metres: x east, y north. Nothing is saved.
"""

import math
import os
import sys

import unreal

CAPTURE_ROOT = os.environ.get("DOCS_CAPTURE_ROOT") or os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(CAPTURE_ROOT, "storyboards", "bake"))

import bake_scenes  # noqa: E402  (a crosswalk added as the Crosswalk tool adds it)
from docs_capture import scenes  # noqa: E402
from docs_capture.ue import CaptureError  # noqa: E402

LIB = unreal.MetaRoadNetworkLibrary
CM = scenes.CM
LANE_M = scenes.LANE_M
LANE = scenes.DRIVING_LANE

# The crossing at the origin: the avenue's arms run out west and east, the street's south and north.
AVENUE_LANES = 2
STREET_LANES = 1
# Roads that lead away from the camera run on past the far edge of the frame, so no road end shows.
AVENUE_ARM_M = 500.0
SOUTH_ARM_M = 100.0
# The T: a side street from the south landed on the avenue's east arm, its end just past the avenue's reference line.
T_AT_M = 38.0
T_SIDE_M = 100.0
SIDE_PAST_LINE_M = 2.0
# The roundabout north of the crossing: a one-way ring of two lanes running anticlockwise (traffic on the right), its
# reference line on the island's edge and its lanes outside it.
RING_CENTRE_M = (0.0, 65.0)
RING_INNER_M = 16.0
RING_LANES = 2
RING_POINTS = 8
RING_FIRST_POINT_DEG = 45.0          # the loop begins between two arms, where no landing cuts it
# A road landed on the ring ends on its inner lane, heading into it.
RING_LANDING_M = RING_INNER_M + 1.5
RING_ARM_M = 500.0
# Where each arm of the ring is looked for once built: this far out from the ring's centre, past its outer edge.
RING_ARM_SEARCH_M = RING_INNER_M + RING_LANES * scenes.LANE_M + 4.0
# The island inside the ring: a closed outline of no lanes filled with a raised zone (kerbed), just inside the ring's
# inner edge, its Override Material a lawn: a tint of the engine's basic shape material, made in memory (never saved).
ISLAND_INSET_M = 0.3
ISLAND_POINTS = 16
ISLAND_ZONE = "Sidewalk"
LAWN_FOLDER = "/Game/DocsCaptureTemp"
LAWN_NAME = "MI_DocsCaptureLawn"
LAWN_PARENT = "/Engine/BasicShapes/BasicShapeMaterial"
LAWN_COLOR = unreal.LinearColor(0.08, 0.14, 0.05, 1.0)
# The marks of the ring's lanes, taken from the shipped road profile of two lanes each way: its right side's lanes (the
# dashed line between them, the solid border outside); the ring's inner edge takes the border's line.
RING_MARKS_PROFILE = "4_Lanes+Borders"
# Crosswalks: across the driving lanes, this far back from where the arm meets the junction.
CROSSWALK_BACK_M = 2.5
# Turn arrows on the lanes that enter the crossing, this far before the arm's end; the arrow of each lane counted from the
# reference line out.
ARROW_BACK_M = 8.0
ARROWS = "/MetaRoad/MetaRoad/Profiles/Arrows/"
AVENUE_ARROWS = ("ForwardTurnLeft_Slow", "ForwardTurnRight_Slow")
STREET_ARROWS = ("ForwardTurnLeftRight_Slow",)
POLYGON = "Polygon"
ARM_SPAN = 0                         # every street is laid with one cross section


def _actors():
    return unreal.get_editor_subsystem(unreal.EditorActorSubsystem)


def _world():
    return unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()


def metaroads():
    return [a for a in _actors().get_all_level_actors() if isinstance(a, unreal.MetaRoad)]


def _actor(label):
    made = _actors().spawn_actor_from_class(unreal.MetaRoad, unreal.Vector(0.0, 0.0, 0.0))
    made.set_actor_label(label)
    return made


def street(label, points, lanes_each_way):
    """A two-way street with sidewalks on an actor of its own, its markings the shipped profile's (scenes.lay_road)."""
    return scenes.lay_road(_actor(label), points, scenes.street(lanes_each_way))


def _circle(centre, radius, count, first_deg):
    return [(centre[0] + radius * math.cos(math.radians(first_deg + 360.0 * k / count)),
             centre[1] + radius * math.sin(math.radians(first_deg + 360.0 * k / count))) for k in range(count)]


def _closed_curve(owner, points, what):
    result, made = LIB.add_road_spline(owner, [scenes.world_point(p) for p in points], unreal.RoadSplinePointType.CURVE)
    scenes._done(result, what)
    scenes._done(LIB.set_closed_loop(made, True), f"{what} closed")
    return made


def ring():
    """The roundabout's ring: a closed one-way road of two lanes, anticlockwise, its lanes outside its reference line."""
    from metaroad_mcp import convert
    made = _closed_curve(_actor("Roundabout"), _circle(RING_CENTRE_M, RING_INNER_M, RING_POINTS, RING_FIRST_POINT_DEG),
                         "the roundabout's ring")
    right = [LANE] * RING_LANES
    scenes._done(LIB.replace_layout(made, [convert.section({"s_cm": 0.0, "left": [], "right": right}, made, 0)]),
                 "the ring's lanes")
    profile = unreal.load_asset(scenes.ROAD_PROFILES_DIR + "/" + RING_MARKS_PROFILE)
    if profile is None:
        raise CaptureError(f"no road profile {RING_MARKS_PROFILE}")
    marks = scenes._profile_marks(profile)
    for lane_index, source in ((0, RING_LANES), *((k, k) for k in range(1, RING_LANES + 1))):
        for kind, fields in marks[source]:
            scenes._done(LIB.set_attribute_key(made, 0, lane_index, kind, 0.0, fields),
                         f"the ring's {kind} on lane {lane_index}")
    made.set_visibility(False)
    made.set_visibility(True)
    return made


def lawn():
    """The lawn material's object path: an instance of the engine's basic shape material tinted green, made in memory
    in a folder of the project that is never saved (the one there when a board made it before)."""
    path = f"{LAWN_FOLDER}/{LAWN_NAME}.{LAWN_NAME}"
    material = unreal.find_object(None, path)
    if material is None:
        material = unreal.AssetToolsHelpers.get_asset_tools().create_asset(
            LAWN_NAME, LAWN_FOLDER, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
        if material is None:
            raise CaptureError(f"no material instance {LAWN_NAME} made in {LAWN_FOLDER}")
        unreal.MaterialEditingLibrary.set_material_instance_parent(material, unreal.load_asset(LAWN_PARENT))
        unreal.MaterialEditingLibrary.set_material_instance_vector_parameter_value(material, "Color", LAWN_COLOR)
        unreal.MaterialEditingLibrary.update_material_instance(material)
    return path


def island():
    """The roundabout's island: a closed outline of no lanes, filled with a raised zone of lawn."""
    from metaroad_mcp import convert
    made = _closed_curve(_actor("Roundabout island"),
                         _circle(RING_CENTRE_M, RING_INNER_M - ISLAND_INSET_M, ISLAND_POINTS, 0.0),
                         "the roundabout's island")
    scenes._done(LIB.set_loop_fill(made, convert.zone(f"{ISLAND_ZONE}@{lawn()}"), unreal.RoadSurfaceMode.SURFACE),
                 "the island filled")
    return made


def lay_streets():
    """The streets, each on an actor of its own; their names -> road splines."""
    cx, cy = RING_CENTRE_M
    return {
        "west": street("Avenue west", [(-AVENUE_ARM_M, 0.0), (0.0, 0.0)], AVENUE_LANES),
        "east": street("Avenue east", [(AVENUE_ARM_M, 0.0), (0.0, 0.0)], AVENUE_LANES),
        "south": street("Street south", [(0.0, -SOUTH_ARM_M), (0.0, 0.0)], STREET_LANES),
        "north": street("Street north", [(0.0, cy - RING_LANDING_M), (0.0, 0.0)], STREET_LANES),
        "t_side": street("Side street", [(T_AT_M, -T_SIDE_M), (T_AT_M, SIDE_PAST_LINE_M)], STREET_LANES),
        "ring_west": street("Roundabout west", [(cx - RING_ARM_M, cy), (cx - RING_LANDING_M, cy)], STREET_LANES),
        "ring_north": street("Roundabout north", [(cx, cy + RING_ARM_M), (cx, cy + RING_LANDING_M)], STREET_LANES),
        "ring_east": street("Roundabout east", [(cx + RING_ARM_M, cy), (cx + RING_LANDING_M, cy)], STREET_LANES),
    }


def make_crossing(roads):
    scenes.make_junction(roads, _world(), [(name, True) for name in ("west", "east", "south", "north")])


def make_t(roads):
    scenes.land_end(roads, _world(), "t_side", True, "east")


def make_roundabout(roads):
    roads["ring"] = ring()
    for name, high_s in (("north", False), ("ring_west", True), ("ring_north", True), ("ring_east", True)):
        scenes._done(LIB.land_end(LIB.road_end(roads[name], high_s), roads["ring"], unreal.BodyCut.FULL_WIDTH),
                     f"{name} landed on the ring")
    roads["island"] = island()


def rebuild():
    scenes._rebuild(metaroads())


def build():
    """The whole scene in the stage's level, built, nothing selected. The crossing's crosswalks and arrows go on before the
    T cuts the avenue's east arm: a key or a crosswalk is placed from where the arm ends at the crossing."""
    roads = lay_streets()
    make_crossing(roads)
    crossing_crosswalks()
    arrows()
    make_t(roads)
    make_roundabout(roads)
    far_crosswalks()
    rebuild()
    _actors().set_selected_level_actors([])
    unreal.log(f"[docs_capture] about: road actors {sorted(a.get_actor_label() for a in metaroads())}")


# -- what the crossing's arms carry ---------------------------------------------------------------------------------------

def _interior_ids():
    ids = set()
    for actor in metaroads():
        for record in actor.get_editor_property("junctions"):
            ids.update(unreal.GuidLibrary.conv_guid_to_string(g) for g in record.get_editor_property("interior_road_ids"))
    return ids


def arm_end(near_m):
    """The road end nearest a scene point, among the roads no junction's inside holds: (road, high_s). A junction's
    build may cut a road and move a part into an actor of its own, so the arm is found where it now ends."""
    inside = _interior_ids()
    target = scenes.world_point(near_m)
    best = None
    for actor in metaroads():
        for road in actor.get_components_by_class(unreal.RoadSplineComponent):
            if unreal.GuidLibrary.conv_guid_to_string(road.get_editor_property("road_id")) in inside:
                continue
            last = road.get_number_of_spline_points() - 1
            for high_s, index in ((False, 0), (True, last)):
                where = road.get_location_at_spline_point(index, unreal.SplineCoordinateSpace.WORLD)
                distance = (where - target).length()
                if best is None or distance < best[0]:
                    best = (distance, road, high_s)
    if best is None:
        raise CaptureError(f"no road end near {near_m}")
    return best[1], best[2]


def _station_back(road, high_s, back_m):
    """The station back_m metres in from a road's end (cm)."""
    return road.get_spline_length() - back_m * CM if high_s else back_m * CM


def _scene_point(location):
    return (location.x / CM, -location.y / CM)


# Where each arm of the crossing is looked for, and how many driving lanes enter on it.
CROSSING_ARMS = {
    "west": ((-8.0, 0.0), AVENUE_LANES, AVENUE_ARROWS),
    "east": ((8.0, 0.0), AVENUE_LANES, AVENUE_ARROWS),
    "south": ((0.0, -10.0), STREET_LANES, STREET_ARROWS),
    "north": ((0.0, 10.0), STREET_LANES, STREET_ARROWS),
}


def _ring_arms():
    """Where each arm of the roundabout is looked for once built (scene points), and its driving lanes each way."""
    cx, cy = RING_CENTRE_M
    reach = RING_ARM_SEARCH_M
    return {"ring_" + name: ((cx + dx * reach, cy + dy * reach), STREET_LANES)
            for name, (dx, dy) in {"south": (0, -1), "west": (-1, 0), "north": (0, 1), "east": (1, 0)}.items()}


def crosswalks(arms):
    """A crosswalk across the driving lanes of each arm {name: (where it is looked for, lanes each way)}, just back from
    its junction."""
    made = []
    for name, (near, lanes) in arms.items():
        road, high_s = arm_end(near)
        s = _station_back(road, high_s, CROSSWALK_BACK_M)
        space = unreal.SplineCoordinateSpace.WORLD
        middle = road.get_location_at_distance_along_spline(s, space)
        right = road.get_right_vector_at_distance_along_spline(s, space)
        half = right * (lanes * LANE_M * CM)
        made.append(bake_scenes.crosswalk(road.get_owner(), _scene_point(middle - half), _scene_point(middle + half),
                                          unreal.RoadSurfaceMode.OVERLAY))
    return made


def crossing_crosswalks():
    return crosswalks({name: (near, lanes) for name, (near, lanes, _) in CROSSING_ARMS.items()})


# Where the T's side street is looked for once built: just south of the avenue's south kerb.
T_SIDE_SEARCH_M = (T_AT_M, -(AVENUE_LANES * scenes.LANE_M + scenes.SIDEWALK_M + 4.0))


def far_crosswalks():
    """Crosswalks across the roundabout's arms and the T's side street."""
    return crosswalks({**_ring_arms(), "t_side": (T_SIDE_SEARCH_M, STREET_LANES)})


def arrows():
    """A turn arrow on each lane entering the crossing (a Polygon key with a shipped arrow profile)."""
    for name, (near, lanes, kinds) in CROSSING_ARMS.items():
        road, high_s = arm_end(near)
        sign = 1 if high_s else -1          # the lanes that run towards the end: right ones at the high end
        s = _station_back(road, high_s, ARROW_BACK_M)
        for k, kind in enumerate(kinds):
            fields = f'(Profile="{ARROWS}{kind}.{kind}")'
            scenes._done(LIB.set_attribute_key(road, ARM_SPAN, sign * (k + 1), POLYGON, s, fields),
                         f"the {kind} arrow on {name}'s lane {sign * (k + 1)}")
