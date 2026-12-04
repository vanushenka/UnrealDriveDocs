"""t-junction-sections.mrn: a main road west to east, 100 m, one driving lane each way to x = -25 and two each way from that
section boundary on, 2 m sidewalks throughout; a two-way side road from the south, its end landed on the main road: a
T-junction MetaRoad builds (Land End, full width), then Cut Through Roads: the main road cut at the junction's seams,
so the junction stands on road ends and its inside holds the ways through as well as the turns."""
import os
import sys

import unreal

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import editor_scene as ed  # noqa: E402  (the shared helpers beside this script)

BOUNDARY_X = -25.0
MAIN_HALF_M = 50.0
SIDE_FROM_Y = -40.0
SIDE_PAST_LINE_M = 2.0      # the side road's end stands just past the main road's reference line, heading into it

world = ed.new_level()
roads = ed.actor('Roads')
narrow = [ed.LANE, ed.WALK]
wide = [ed.LANE, ed.LANE, ed.WALK]
main = ed.road(roads, [(-MAIN_HALF_M, 0), (MAIN_HALF_M, 0)],
               sections=[(0.0, narrow, narrow), (BOUNDARY_X + MAIN_HALF_M, wide, wide)])
side = ed.road(roads, [(0, SIDE_FROM_Y), (0, SIDE_PAST_LINE_M)])
junction = ed.done(ed.LIB.land_end(ed.end(side), main, unreal.BodyCut.FULL_WIDTH), 'T-junction').get_editor_property('junction_id')
ed.done(ed.LIB.cut_the_through_roads(world, junction), 'cut through roads')
ed.write_document(world, 't-junction-sections')
