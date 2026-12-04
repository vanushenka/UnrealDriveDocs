"""generate-lane.mrn: one straight one-way road east, 60 m, one driving lane of 3.5 m on the right of its reference line --
the lane the Generate attribute figures place their pieces and anchors on (the figure specs say where: by lane and S)."""
from draft import start, write

OUT = start(__file__)
from metaroad_eyes import document  # noqa: E402
from metaroad_eyes.tests.draft_district import DRIVING, lane, level_types, smooth  # noqa: E402

ROAD_M = 60
LANE_M = 3.5

doc = document.new(level_types(('RoadZoneDriving',)), derived='all')
document.add_road(doc, 'Street', smooth([(0, 0), (ROAD_M, 0)]),
                  [{'s': 0, 'left': [{'lanes': []}], 'right': [{'lanes': [lane(DRIVING, LANE_M)]}]}])
write(doc, OUT)
