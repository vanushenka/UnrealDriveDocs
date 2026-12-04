"""The pictures of attributes/SidewalkHeightAttribute.md (shot list: docs/capture/shots/attributes/SidewalkHeightAttribute.json).

A straight road of one driving lane and one sidewalk each side; the right sidewalk carries Sidewalk Height keys at
15 m (15 cm) and 25 m (0 cm): it steps down to road level. Preview, three-quarter camera on the step.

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

NAME = "SidewalkHeightAttribute"
OUT_DIR = r.default_out_dir(os.path.join(CAPTURE_ROOT, "out", NAME))
S = {"scene": None}

CM = 100.0
# The camera looks at the right sidewalk between the two keys (15 m and 25 m along: 5 m either side of the middle).
FOCUS_CM = (0.0, (attribute_scenes.LANE_WIDTH_M + attribute_scenes.SIDEWALK_WIDTH_M / 2.0) * CM, 0.0)
SUBJECT_WIDTH_CM = 1200.0
# Sidewalk Height adds no vertices to the mesh: it is read at the vertices the sidewalk's edges already have, and an
# edge breaks where a lane inside it has a width key. Width keys of the same width on the right driving lane at the two
# height keys give the kerb line vertices there, so the ramp runs between the keys.
HEIGHT_KEYS_M = (15, 25)
# A second still, not published: the curb's face square on from across the road, nearly level, so the ramp's slope
# reads as a line falling from 15 cm to the road.
SIDE_STILL = "ramp-side"
SIDE_PITCH = -3.0
SIDE_YAW = 90.0
# The kerb line between the keys, a little above the road; the subject as wide as the ramp, so the camera stands on the
# far lane of the road.
SIDE_FOCUS_CM = (0.0, attribute_scenes.LANE_WIDTH_M * CM, 10.0)
SIDE_WIDTH_CM = 900.0


def build():
    scenes.new_stage()
    height = attribute(key(HEIGHT_KEYS_M[0], height=15), key(HEIGHT_KEYS_M[1], height=0))
    width = {"keys": [{"s": s, "value": attribute_scenes.LANE_WIDTH_M} for s in (0,) + HEIGHT_KEYS_M]}
    S["scene"] = attribute_scenes.straight_road(OUT_DIR, "sidewalk-height.mrn", [
        section([driving(), sidewalk()], [driving(width), sidewalk(SidewalkHeight=height)])])


r.run([
    r.window(),
    r.call(build),
    *attribute_scenes.preview_still(S, "ramp", attribute_scenes.low_view(FOCUS_CM, SUBJECT_WIDTH_CM)),
    *attribute_scenes.preview_still(S, SIDE_STILL, attribute_scenes.low_view(SIDE_FOCUS_CM, SIDE_WIDTH_CM, pitch=SIDE_PITCH,
                                                                             yaw=SIDE_YAW)),
],out_dir=OUT_DIR, name=NAME, deliver=[
    r.picture("ramp", "img/attributes/sidewalk-height-attribute-ramp.png", crop="viewport"),
])
