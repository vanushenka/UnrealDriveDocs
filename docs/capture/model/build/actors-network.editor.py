"""actors-network.mrn: which MetaRoad actor holds what. A four-arm junction at the origin built over four road ends (arms 50 m):
the west and east roads on one actor, the north and south roads on another, the inside in an actor of its own (as Make
Junction puts it). The east road runs on, through a joint, into a small interchange about x = 120..220 on an actor of its own:
a through road, an overpass crossing it 7 m higher, and two one-way ramps between them landed as slip roads, the four
landings made one junction whose inside is the two ramps (Merge Junctions: assembled)."""
import os
import sys

import unreal

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import editor_scene as ed  # noqa: E402  (the shared helpers beside this script)

ARM_M = 50.0
THROUGH_FROM_X, THROUGH_TO_X = 120.0, 220.0
OVERPASS_X, OVERPASS_HALF_M, OVERPASS_Z = 170.0, 50.0, 7.0
NEAR_LANE = 1.75            # the middle of a driving lane from the reference line
RAMP = dict(left=[], right=[ed.LANE])
# Ramp points (east, north, up): the exit leaves the through road's eastbound lane west of the overpass and climbs onto its
# southbound lane; the entry leaves the overpass's northbound lane and comes down onto the through road east of it.
EXIT = [(130.0, -NEAR_LANE, 0.0), (150.0, -9.0, 3.0), (163.0, -21.0, 6.0), (OVERPASS_X - NEAR_LANE, -30.0, OVERPASS_Z)]
ENTRY = [(OVERPASS_X + NEAR_LANE, -34.0, OVERPASS_Z), (176.0, -22.0, 6.0), (190.0, -8.0, 3.0), (210.0, -NEAR_LANE, 0.0)]

world = ed.new_level()

west_east = ed.actor('Roads West-East')
north_south = ed.actor('Roads North-South')
west = ed.road(west_east, [(-ARM_M, 0), (0, 0)])
east = ed.road(west_east, [(0, 0), (THROUGH_FROM_X, 0)])
south = ed.road(north_south, [(0, -ARM_M), (0, 0)])
north = ed.road(north_south, [(0, ARM_M), (0, 0)])
ed.make_junction(world, [ed.end(west), ed.end(east, False), ed.end(south), ed.end(north)], 'four-arm junction')

interchange = ed.actor('Interchange')
through = ed.road(interchange, [(THROUGH_FROM_X, 0), (THROUGH_TO_X, 0)])
ed.done(ed.LIB.create_link(world, ed.end(east), ed.end(through, False)), 'east road into the interchange')
overpass = ed.road(interchange, [(OVERPASS_X, -OVERPASS_HALF_M, OVERPASS_Z), (OVERPASS_X, OVERPASS_HALF_M, OVERPASS_Z)])
exit_ramp = ed.road(interchange, EXIT, **RAMP)
entry_ramp = ed.road(interchange, ENTRY, **RAMP)

RIGHT, LEFT = unreal.RoadSide.RIGHT, unreal.RoadSide.LEFT
landings = [
    (through, ed.end(exit_ramp, False), (EXIT[0][0] - THROUGH_FROM_X), RIGHT),
    (overpass, ed.end(exit_ramp), (EXIT[-1][1] + OVERPASS_HALF_M), LEFT),
    (overpass, ed.end(entry_ramp, False), (ENTRY[0][1] + OVERPASS_HALF_M), RIGHT),
    (through, ed.end(entry_ramp), (ENTRY[-1][0] - THROUGH_FROM_X), RIGHT),
]
records = [ed.done(ed.LIB.land_on_one_side(host, place, s_m * ed.CM, side), 'ramp landed').get_editor_property('junction_id')
           for host, place, s_m, side in landings]
ramps = {ed.road_key(exit_ramp), ed.road_key(entry_ramp)}
seams = [a.get_editor_property('end') for j in records for a in ed.record(j).get_editor_property('approaches')
         if ed.road_key(a.get_editor_property('end')) not in ramps]
ed.done(ed.LIB.merge_junctions(world, records, seams, [exit_ramp, entry_ramp]), 'interchange made one junction')

ed.write_document(world, 'actors-network')
