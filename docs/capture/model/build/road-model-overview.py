"""road-model-overview.mrn: one straight road east, 80 m, two driving lanes each way (lanes -2, -1, 1, 2); a full section
boundary at s = 40, after which a third right lane (3) is born outside lane 2, 0 -> 3.5 m over 20 m."""
from draft import start, write

OUT = start(__file__)
from metaroad_eyes import document  # noqa: E402
from metaroad_eyes.tests.draft_district import DRIVING, lane, level_types, smooth  # noqa: E402

ROAD_M = 80
BOUNDARY_M = 40
LANE_M = 3.5
TAPER_M = 20

two_lanes = [lane(DRIVING, LANE_M), lane(DRIVING, LANE_M)]
born = lane(DRIVING, {'keys': [{'s': 0, 'value': 0, 'interp': 'linear'}, {'s': TAPER_M, 'value': LANE_M}]})
doc = document.new(level_types(('RoadZoneDriving',)), derived='all')
document.add_road(doc, 'Street', smooth([(0, 0), (ROAD_M, 0)]), [
    {'s': 0, 'left': [{'lanes': two_lanes}], 'right': [{'lanes': two_lanes}]},
    {'s': BOUNDARY_M, 'left': [{'lanes': two_lanes}], 'right': [{'lanes': two_lanes + [born]}]}])
write(doc, OUT)
