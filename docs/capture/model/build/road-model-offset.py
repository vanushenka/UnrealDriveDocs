"""road-model-offset.mrn: one straight road east, 80 m, a driving lane each way; the offset has two keys, R = 0 at s = 25 and
R = 350 cm at s = 50, so every lane shifts 3.5 m to the right between them (the document's offset is to the left of the
spline: R = 350 cm is -3.5 m)."""
from draft import start, write

OUT = start(__file__)
from metaroad_eyes import document  # noqa: E402
from metaroad_eyes.tests.draft_district import DRIVING, lane, level_types, smooth  # noqa: E402

ROAD_M = 80
LANE_M = 3.5
FIRST_KEY_M = 25
SECOND_KEY_M = 50
SHIFT_RIGHT_M = 3.5

one_lane = [lane(DRIVING, LANE_M)]
offset = {'keys': [{'s': FIRST_KEY_M, 'value': 0}, {'s': SECOND_KEY_M, 'value': -SHIFT_RIGHT_M}]}
doc = document.new(level_types(('RoadZoneDriving',)), derived='all')
document.add_road(doc, 'Street', smooth([(0, 0), (ROAD_M, 0)]),
                  [{'s': 0, 'left': [{'lanes': one_lane}], 'right': [{'lanes': one_lane}]}], layout={'offset': offset})
write(doc, OUT)
