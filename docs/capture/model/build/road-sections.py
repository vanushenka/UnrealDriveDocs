"""road-sections.mrn: one straight road east, 80 m; a second section from s = 35 where a driving lane is born on the right side
between lane 1 and the sidewalk, 0 -> 3.5 m over 20 m."""
from draft import start, write

OUT = start(__file__)
from metaroad_eyes import document  # noqa: E402
from metaroad_eyes.tests.draft_district import DRIVING, SIDEWALK, lane, level_types, smooth  # noqa: E402

ROAD_M = 80
BOUNDARY_M = 35
LANE_M = 3.5
SIDEWALK_M = 2.0
TAPER_M = 20

doc = document.new(level_types(('RoadZoneDriving', 'RoadZoneSidewalk')), derived='all')
document.add_road(doc, 'Street', smooth([(0, 0), (ROAD_M, 0)]), [
    {'s': 0, 'left': [{'lanes': [lane(DRIVING, LANE_M), lane(SIDEWALK, SIDEWALK_M)]}],
     'right': [{'lanes': [lane(DRIVING, LANE_M), lane(SIDEWALK, SIDEWALK_M)]}]},
    {'s': BOUNDARY_M, 'left': [{'lanes': [lane(DRIVING, LANE_M), lane(SIDEWALK, SIDEWALK_M)]}],
     'right': [{'lanes': [lane(DRIVING, LANE_M),
                          lane(DRIVING, {'keys': [{'s': 0, 'value': 0, 'interp': 'linear'}, {'s': TAPER_M, 'value': LANE_M}]}),
                          lane(SIDEWALK, SIDEWALK_M)]}]}])
write(doc, OUT)
