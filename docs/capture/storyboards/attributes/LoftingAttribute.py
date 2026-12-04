"""The pictures of attributes/LoftingAttribute.md (shot list: docs/capture/shots/attributes/LoftingAttribute.json).

Three short straight roads side by side, each with one of the plugin's sample Lofting profiles on its centre
line: TunnelSample1, BridgeSample1, BridgeSample2; the roads raised 6 m so the decks clear the ground. Preview,
three-quarter camera.
The Lofting Descriptor Editor screenshot waits for windows of their own (the dialog crop).

Run through capture.py (or in the editor: py "<this file>"); output: DOCS_CAPTURE_OUT, else docs/capture/out/<name>.
"""

import importlib
import os
import sys

CAPTURE_ROOT = os.environ.get("DOCS_CAPTURE_ROOT") or os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(CAPTURE_ROOT, "py"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import docs_capture.ue
import docs_capture.runner
import docs_capture.scenes
import docs_capture.cameras
import docs_capture.metaroad
for module in (docs_capture.ue, docs_capture.runner, docs_capture.scenes, docs_capture.cameras, docs_capture.metaroad):
    importlib.reload(module)   # Several boards run in one editor: each reloads the library.
import attribute_scenes
importlib.reload(attribute_scenes)
from attribute_scenes import attribute, driving, key, section, sidewalk
from docs_capture import cameras, scenes
from docs_capture import runner as r

NAME = "LoftingAttribute"
OUT_DIR = r.default_out_dir(os.path.join(CAPTURE_ROOT, "out", NAME))
S = {"scene": None}

LOFTING = attribute_scenes.PROFILES + "Lofting/"
SAMPLES = ("TunnelSample1", "BridgeSample1", "BridgeSample2")
TYPES = [(name, ("RoadLaneAttributeLoftingValue", attribute_scenes.blueprint_class(LOFTING, name), "step")) for name in SAMPLES]
ROAD_LENGTH_M = 30.0
ROAD_SPACING_M = 22.0
# The roads stand this high above the ground, so a bridge deck's underside is not buried in it.
ROAD_HEIGHT_M = 6.0
CM = 100.0
FRAME_WIDTH_CM = 4800.0


def build():
    scenes.new_stage()
    roads = []
    for index, name in enumerate(SAMPLES):
        y = (1 - index) * ROAD_SPACING_M      # The first to the north, the last to the south.
        points = scenes.straight((-ROAD_LENGTH_M / 2.0, y), (ROAD_LENGTH_M / 2.0, y))
        for point in points:
            point["p"][2] = ROAD_HEIGHT_M
        roads.append((name, attribute_scenes.ROADS_ACTOR + name, points,
                      [section([driving()], [driving()], centre={name: attribute(key(0))})]))
    S["scene"] = attribute_scenes.import_roads(roads, os.path.join(OUT_DIR, "lofting.mrn"), TYPES)


r.run([
    r.window(),
    r.call(build),
    *attribute_scenes.preview_still(S, "samples", lambda: cameras.three_quarter((0.0, 0.0, ROAD_HEIGHT_M * CM), FRAME_WIDTH_CM)),
], out_dir=OUT_DIR, name=NAME, deliver=[
    r.picture("samples", "img/attributes/lofting-samples.png", crop="viewport"),
])
