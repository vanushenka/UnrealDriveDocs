"""crossing.mrn: four two-way roads, 40 m each, ending at the origin from the west, east, south and north; one junction
MetaRoad builds over their ends (Make Junction: the ends set back, the inside laid -- turns, ways through, stubs), default
corners (At the Kerb), Traffic Control: Signal, MetaRoad's own movement table."""
import os
import sys

import unreal

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import editor_scene as ed  # noqa: E402  (the shared helpers beside this script)

ARM_M = 40.0

world = ed.new_level()
roads = ed.actor('Roads')
arms = [ed.road(roads, [(x * ARM_M, y * ARM_M), (0, 0)]) for x, y in ((-1, 0), (1, 0), (0, -1), (0, 1))]
junction = ed.make_junction(world, [ed.end(a) for a in arms], 'crossing')
ed.done(ed.LIB.set_control(world, junction, unreal.RoadJunctionControl.SIGNAL), 'signal')
ed.write_document(world, 'crossing')
