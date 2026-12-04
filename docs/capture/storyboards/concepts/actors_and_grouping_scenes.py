"""Scenes of concepts/ActorsAndGrouping.md, laid through the plugin's network library as the editor's tools lay them
(bake_scenes), the build settings an actor's Details would set written through an MR Network document
(bake_scenes.realize). Nothing is saved.

- A block of streets whose roads close a loop: two east-west and two north-south streets, two driving lanes each way and
  no sidewalk, their four crossings built as the Draw tool and the Junction tool cross two roads (CrossRoads). Drawn
  into one MetaRoad actor, every crossing stays in it; drawn each into an actor of its own, every crossing goes into an
  actor of its own and each road's far half into a new one.
- A two-level crossing: a street on the ground and a street that climbs over it as a bridge, in one actor or two.

Coordinates are metres, x east, y north, z up.
"""

import unreal

from docs_capture import scenes
from docs_capture.ue import CaptureError
import bake_scenes as bs

LANES_EACH_WAY = 2
SIDES = scenes.street(lanes_each_way=LANES_EACH_WAY, sidewalk=False)

# -- the block ------------------------------------------------------------------------------------------------------------
BLOCK_HALF_SPACING_M = 30.0     # the streets' reference lines stand 60 m apart
BLOCK_ROAD_HALF_M = 75.0        # each street 150 m long
BLOCK_ROADS = [
    ("south", [(-BLOCK_ROAD_HALF_M, -BLOCK_HALF_SPACING_M), (BLOCK_ROAD_HALF_M, -BLOCK_HALF_SPACING_M)]),
    ("north", [(-BLOCK_ROAD_HALF_M, BLOCK_HALF_SPACING_M), (BLOCK_ROAD_HALF_M, BLOCK_HALF_SPACING_M)]),
    ("west", [(-BLOCK_HALF_SPACING_M, -BLOCK_ROAD_HALF_M), (-BLOCK_HALF_SPACING_M, BLOCK_ROAD_HALF_M)]),
    ("east", [(BLOCK_HALF_SPACING_M, -BLOCK_ROAD_HALF_M), (BLOCK_HALF_SPACING_M, BLOCK_ROAD_HALF_M)]),
]
# Crossed in this order, round the block: the last one closes the loop.
BLOCK_CROSSINGS = [(-BLOCK_HALF_SPACING_M, -BLOCK_HALF_SPACING_M), (BLOCK_HALF_SPACING_M, -BLOCK_HALF_SPACING_M),
                   (BLOCK_HALF_SPACING_M, BLOCK_HALF_SPACING_M), (-BLOCK_HALF_SPACING_M, BLOCK_HALF_SPACING_M)]
# A road passes through a crossing when its line comes this close to the crossing's point (cm), heading along x or y.
THROUGH_CM = 100.0
HEADING_COS = 0.9
# The Sub Groups of the trial: a junction's inside roads and the streets apart.
JUNCTIONS_GROUP = "Junctions"
STREETS_GROUP = "Streets"


def _road_through(point_m, along_x):
    """The one road whose line passes through the scene point heading along x (or y)."""
    point = bs.world_point(point_m)
    found = []
    for actor in bs.metaroads():
        for spline in actor.get_components_by_class(unreal.RoadSplineComponent):
            at = spline.find_location_closest_to_world_location(point, unreal.SplineCoordinateSpace.WORLD)
            if (at.x - point.x) ** 2 + (at.y - point.y) ** 2 > THROUGH_CM ** 2:
                continue
            heading = spline.find_direction_closest_to_world_location(point, unreal.SplineCoordinateSpace.WORLD)
            if abs(heading.x if along_x else heading.y) > HEADING_COS:
                found.append(spline)
    if len(found) != 1:
        raise CaptureError(f"{len(found)} roads run {'east-west' if along_x else 'north-south'} through {point_m}: "
                           f"{[s.get_name() for s in found]}")
    return found[0]


def cross_block(_roads=None, _world=None):
    """The block's four crossings, each as the Junction tool crosses two roads."""
    lib = unreal.MetaRoadNetworkLibrary
    for point in BLOCK_CROSSINGS:
        east_west, north_south = _road_through(point, True), _road_through(point, False)
        bs.done(lib.cross_roads(east_west, north_south, True, bs.world_point(point)), f"the crossing at {point}")


def _marked(copy):
    """The markings of the shipped road profile a drawn road carries (scenes.mark_as_profile)."""
    for road in copy.roads.values():
        scenes.mark_as_profile(road, [(0.0, SIDES[0], SIDES[1])])
    return copy


def cut_through_roads(actors):
    """Cut Through Roads on every junction of the actors: the streets running through a crossing end at it."""
    lib = unreal.MetaRoadNetworkLibrary
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    ids = [j.get_editor_property("junction_id") for a in actors for j in a.get_editor_property("junctions")]
    for junction_id in ids:
        bs.done(lib.cut_the_through_roads(world, junction_id), f"Cut Through Roads on {_guid_text(junction_id)}")


def block(own_actors, sub_groups=False, cut_through=False):
    """The block with its four crossings built. own_actors: each street drawn into an actor of its own (Create New
    Actor), else all four into one. cut_through (one actor only): Cut Through Roads on each crossing first. sub_groups
    (one actor only): the junctions' inside roads in Sub Group Junctions, the streets in Sub Group Streets. Returns the
    Copy of every MetaRoad actor made, Surface Density Mode Refined (Delaunay) on each."""
    before = {a.get_path_name() for a in bs.metaroads()}
    if own_actors:
        for name, points in BLOCK_ROADS:
            _marked(bs.lay_copy(name.title(), [(name, points, SIDES)]))
        cross_block()
    else:
        _marked(bs.lay_copy("Block", [(name, points, SIDES) for name, points in BLOCK_ROADS]))
        cross_block()
    actors = [a for a in bs.metaroads() if a.get_path_name() not in before]
    junctions = sum(len(a.get_editor_property("junctions")) for a in actors)
    unreal.log(f"[docs_capture] block, own actors {own_actors}: {len(actors)} actors, {junctions} junctions")
    if junctions != len(BLOCK_CROSSINGS):
        raise CaptureError(f"the block holds {junctions} junctions, not {len(BLOCK_CROSSINGS)}")
    if not own_actors and len(actors) != 1:
        raise CaptureError(f"the crossings of one actor's roads made {len(actors)} actors, not one")
    if (sub_groups or cut_through) and own_actors:
        raise CaptureError("the Sub Group trial keeps the block in one actor")
    if cut_through:
        cut_through_roads(actors)
    if sub_groups:
        give_sub_groups(actors)
    copy = bs.Copy("Block", {}, actors)
    bs.set_build(copy, bs.TRIANGULATION, surfaceDensityMode="refined")
    return copy


def _guid_text(guid):
    return unreal.GuidLibrary.conv_guid_to_string(guid).lower()


def give_sub_groups(actors):
    """Every junction's inside roads into Sub Group Junctions, every other road into Sub Group Streets, as a person
    types them into each road's Sub Group."""
    inside = set()
    for actor in actors:
        for junction in actor.get_editor_property("junctions"):
            inside.update(_guid_text(g) for g in junction.get_editor_property("interior_road_ids"))
    if not inside:
        raise CaptureError("the block's junctions name no inside roads")
    counts = {JUNCTIONS_GROUP: 0, STREETS_GROUP: 0}
    lengths = {JUNCTIONS_GROUP: [], STREETS_GROUP: []}
    for actor in actors:
        for spline in actor.get_components_by_class(unreal.RoadSplineComponent):
            group = JUNCTIONS_GROUP if _guid_text(spline.get_editor_property("road_id")) in inside else STREETS_GROUP
            spline.set_editor_property("sub_group", group)
            counts[group] += 1
            lengths[group].append(round(spline.get_spline_length() / bs.CM, 1))
    unreal.log(f"[docs_capture] Sub Groups given: {counts}; road lengths (m) {lengths}")
    if not all(counts.values()):
        raise CaptureError(f"a Sub Group got no road: {counts}")


def sub_groups_of(scene):
    """{Sub Group: roads} of the scene's actors, for the log and the checks."""
    counts = {}
    for actor in scene.actors:
        for spline in actor.get_components_by_class(unreal.RoadSplineComponent):
            group = str(spline.get_editor_property("sub_group"))
            counts[group] = counts.get(group, 0) + 1
    return counts


# -- the two-level crossing ----------------------------------------------------------------------------------------------
# A street on the ground, 120 m east-west, and a street 200 m north-south that climbs 6 m over 70 m, stays up for 60 m
# centred on the crossing and comes down the same way.
BRIDGE_HEIGHT_M = 6.0
LOW_ROAD = [(-60.0, 0.0, 0.0), (60.0, 0.0, 0.0)]
BRIDGE_ROAD = [(0.0, -100.0, 0.0), (0.0, -30.0, BRIDGE_HEIGHT_M), (0.0, 30.0, BRIDGE_HEIGHT_M), (0.0, 100.0, 0.0)]
DECK_GROUP = "Deck"


def two_level(bridge_own_actor):
    """The two-level crossing, no junction between the streets. bridge_own_actor: the bridge on a MetaRoad actor of its
    own (Attach To > Create New Actor), else both streets on one actor and one Sub Group. Both actors take the same
    build settings: Surface Density Mode Refined (Delaunay), Overlap Strategy Use Max Z and Overlap Radius 500 cm, the
    defaults written out. Returns the Copy, its roads `low` and `bridge`."""
    if bridge_own_actor:
        low = bs.lay_copy("Street", [("low", LOW_ROAD, SIDES)])
        bridge = bs.lay_copy("Bridge", [("bridge", BRIDGE_ROAD, SIDES)])
        copy = bs.Copy("Crossing", {**low.roads, **bridge.roads}, low.actors + bridge.actors)
    else:
        copy = bs.lay_copy("Crossing", [("low", LOW_ROAD, SIDES), ("bridge", BRIDGE_ROAD, SIDES)])
    _marked(copy)
    bs.set_build(copy, bs.TRIANGULATION, surfaceDensityMode="refined", overlapStrategy="useMaxZ", overlapRadius=500)
    return copy


def two_level_deck_group():
    """The two-level crossing on one actor, the bridge's Sub Group set to Deck (as typed into its Details). Returns the
    scenes.Scene."""
    copy = bs.lay_copy("Crossing", [("low", LOW_ROAD, SIDES), ("bridge", BRIDGE_ROAD, SIDES)])
    _marked(copy)
    copy.roads["bridge"].set_editor_property("sub_group", DECK_GROUP)
    for road in copy.roads.values():   # its Schematic made again from the lanes (scenes.lay_road)
        road.set_visibility(False)
        road.set_visibility(True)
    unreal.get_editor_subsystem(unreal.EditorActorSubsystem).set_selected_level_actors([])
    return scenes.Scene(copy.actors, copy.roads)
