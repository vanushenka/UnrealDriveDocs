"""junction-shapes.mrn: five small networks in a row, each on an actor of its own, centres at x = -116, -58, 0, 58, 116, two-way
roads with 2 m sidewalks, arms 22 m: a joint (two road ends joined, the second road turning 15 degrees); a slip road (a one-way
road of one lane from the south-west at 20 degrees, landed on the main road's near side); a one-sided T (a road from the south
landed on the near side only); a T-junction (a road from the south landed at the full width, its inside built); a crossing
(two roads crossed, their inside built)."""
import math
import os
import sys

import unreal

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import editor_scene as ed  # noqa: E402  (the shared helpers beside this script)

ARM_M = 22.0
CENTRES_X = (-116.0, -58.0, 0.0, 58.0, 116.0)
JOINT_TURN_DEG = 15.0
SLIP_ANGLE_DEG = 20.0
SLIP_END_X_M = 4.0          # the slip road's end, east of the centre, on the near lane of the main road
NEAR_LANE_Y = -1.75         # the middle of the main road's near (south) driving lane
PAST_LINE_M = 2.0           # a T's end stands just past the main road's reference line


def main_road(cx, label):
    owner = ed.actor(label)
    return owner, ed.road(owner, [(cx - ARM_M, 0), (cx + ARM_M, 0)])


world = ed.new_level()

cx = CENTRES_X[0]
owner = ed.actor('Joint')
first = ed.road(owner, [(cx - ARM_M, 0), (cx, 0)])
turn = math.radians(JOINT_TURN_DEG)
second = ed.road(owner, [(cx, 0), (cx + ARM_M * math.cos(turn), ARM_M * math.sin(turn))])
ed.done(ed.LIB.create_link(world, ed.end(first, True), ed.end(second, False)), 'joint')

cx = CENTRES_X[1]
owner, main = main_road(cx, 'SlipRoad')
tip = (cx + SLIP_END_X_M, NEAR_LANE_Y)
angle = math.radians(SLIP_ANGLE_DEG)
slip = ed.road(owner, [(tip[0] - ARM_M * math.cos(angle), tip[1] - ARM_M * math.sin(angle)), tip], left=[], right=[ed.LANE])
ed.done(ed.LIB.land_end(ed.end(slip), main, unreal.BodyCut.ONE_SIDE), 'slip road')

cx = CENTRES_X[2]
owner, main = main_road(cx, 'OneSidedT')
side = ed.road(owner, [(cx, -ARM_M), (cx, NEAR_LANE_Y)])
ed.done(ed.LIB.land_end(ed.end(side), main, unreal.BodyCut.ONE_SIDE), 'one-sided T')

cx = CENTRES_X[3]
owner, main = main_road(cx, 'TJunction')
side = ed.road(owner, [(cx, -ARM_M), (cx, PAST_LINE_M)])
ed.done(ed.LIB.land_end(ed.end(side), main, unreal.BodyCut.FULL_WIDTH), 'T-junction')

cx = CENTRES_X[4]
owner, main = main_road(cx, 'Crossing')
across = ed.road(owner, [(cx, -ARM_M), (cx, ARM_M)])
ed.done(ed.LIB.cross_roads(main, across), 'crossing')

ed.write_document(world, 'junction-shapes')
