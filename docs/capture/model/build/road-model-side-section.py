"""road-model-side-section.mrn: one straight road east, 80 m, a driving lane and a sidewalk each way; the right side cut by a
side section at s = 40, after which a right-turn lane is born between the driving lane and the sidewalk, 0 -> 3 m over
15 m; the left side runs on uncut."""
from draft import start, write

OUT = start(__file__)
from metaroad_eyes import document  # noqa: E402
from metaroad_eyes.tests.draft_district import DRIVING, SIDEWALK, lane, level_types, smooth  # noqa: E402

ROAD_M = 80
SIDE_SECTION_M = 40
LANE_M = 3.5
TURN_LANE_M = 3.0
SIDEWALK_M = 2.0
TAPER_M = 15

side = [lane(DRIVING, LANE_M), lane(SIDEWALK, SIDEWALK_M)]
turn = lane(DRIVING, {'keys': [{'s': 0, 'value': 0, 'interp': 'linear'}, {'s': TAPER_M, 'value': TURN_LANE_M}]})
doc = document.new(level_types(('RoadZoneDriving', 'RoadZoneSidewalk')), derived='all')
document.add_road(doc, 'Street', smooth([(0, 0), (ROAD_M, 0)]), [
    {'s': 0, 'left': [{'lanes': side}],
     'right': [{'lanes': side}, {'s': SIDE_SECTION_M, 'lanes': [side[0], turn, side[1]]}]}])
write(doc, OUT)
