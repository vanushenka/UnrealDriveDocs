"""crossing-states.mrn: the crossing of crossing.mrn three times, centres at x = -70, 0 and 70, arms 28 m: the first built by
MetaRoad; the second the same, then made one record of its own seams (Merge Junctions) -- its inside assembled, kept as it
stands; the third built, then every road of its inside let out and removed -- its seams where the build cut them, nothing
inside: not built."""
import os
import sys

import unreal

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import editor_scene as ed  # noqa: E402  (the shared helpers beside this script)

ARM_M = 28.0
CENTRES_X = (-70.0, 0.0, 70.0)


def crossing(world, cx, label):
    roads = ed.actor(label)
    arms = [ed.road(roads, [(cx + x * ARM_M, y * ARM_M), (cx, 0)]) for x, y in ((-1, 0), (1, 0), (0, -1), (0, 1))]
    return arms, ed.make_junction(world, [ed.end(a) for a in arms], label)


world = ed.new_level()
crossing(world, CENTRES_X[0], 'Built')

arms, junction = crossing(world, CENTRES_X[1], 'Assembled')
ed.done(ed.LIB.merge_junctions(world, [junction], [ed.end(a) for a in arms], []), 'assembled')

arms, junction = crossing(world, CENTRES_X[2], 'NotBuilt')
inside = ed.interior_road_ids(junction)
for road_id in inside:
    ed.done(ed.LIB.release_from_interior_by_id(world, junction, road_id), 'let out of the inside')
for road_id in inside:
    ed.done(ed.LIB.remove_road(ed.road_by_id(road_id)), 'inside road removed')

ed.write_document(world, 'crossing-states')
