"""road-model-s-r.mrn: one road in a gentle S-bend running east, about 60 m, a driving lane each way, no offset."""
from draft import start, write

OUT = start(__file__)
from metaroad_eyes import document  # noqa: E402
from metaroad_eyes.tests.draft_district import DRIVING, lane, level_types, smooth  # noqa: E402

LANE_M = 3.5
S_BEND = [(0, 0), (20, 4), (40, -4), (60, 0)]   # east, north, metres

one_lane = [lane(DRIVING, LANE_M)]
doc = document.new(level_types(('RoadZoneDriving',)), derived='all')
document.add_road(doc, 'Street', smooth(S_BEND), [{'s': 0, 'left': [{'lanes': one_lane}], 'right': [{'lanes': one_lane}]}])
write(doc, OUT)
