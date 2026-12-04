"""junction-tool-corners.mrn: one crossing three times, centres at x = -70, 0 and 70, each on an actor of its own: four roads of
30 m ending at the centre from the west, east, south and north, every side a driving lane, a parking lane and a wide sidewalk,
built over their ends (Make Junction). Their corners: At the Kerb, Round the Pavement, Own (12 m at the curb)."""
import os
import sys

import unreal

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import editor_scene as ed  # noqa: E402  (the shared helpers beside this script)

ARM_M = 30.0
SIDE = [ed.LANE, 'Parking:250', 'Sidewalk:400']
OWN_CORNER_CM = 1200.0
CORNERS = ((-70.0, 'AtTheKerb', unreal.RoadJunctionCorners.AT_THE_KERB),
           (0.0, 'RoundThePavement', unreal.RoadJunctionCorners.ROUND_THE_PAVEMENT),
           (70.0, 'Own', unreal.RoadJunctionCorners.OWN))

world = ed.new_level()
for cx, label, corners in CORNERS:
    owner = ed.actor(label)
    arms = [ed.road(owner, [(cx + x * ARM_M, y * ARM_M), (cx, 0)], left=SIDE, right=SIDE) for x, y in ((-1, 0), (1, 0), (0, -1), (0, 1))]
    junction = ed.make_junction(world, [ed.end(a) for a in arms], label)
    ed.done(ed.LIB.set_junction_corners(world, junction, corners, OWN_CORNER_CM), label + ' corners')
ed.write_document(world, 'junction-tool-corners')
