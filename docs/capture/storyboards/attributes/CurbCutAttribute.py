"""The pictures of attributes/CurbCutAttribute.md (shot list: docs/capture/shots/attributes/CurbCutAttribute.json).

A straight road of one driving lane and one sidewalk each side; the right sidewalk carries a Curb Cut key at 20 m,
default values. Preview, a low camera on the road looking square at the cut, so its two ramps and its flat bottom
fill the frame.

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

NAME = "CurbCutAttribute"
OUT_DIR = r.default_out_dir(os.path.join(CAPTURE_ROOT, "out", NAME))
S = {"scene": None}

CM = 100.0
# The camera looks at the right sidewalk at the key (the road's middle is at 20 m), from the road, square to it: the
# cut's two ramps and its flat bottom across the frame.
# Close, and steeper than the low view, so the sidewalk and the lane under it fill the frame with little ground beyond.
FOCUS_CM = (0.0, (attribute_scenes.LANE_WIDTH_M + 0.8) * CM, 0.0)
SUBJECT_WIDTH_CM = 520.0
CURB_PITCH = -55.0
FROM_ROAD_SQUARE_YAW = 90.0


def build():
    scenes.new_stage()
    S["scene"] = attribute_scenes.straight_road(OUT_DIR, "curb-cut.mrn", [
        section([driving(), sidewalk()], [driving(), sidewalk(CurbCut=attribute(key(20)))])])


r.run([
    r.window(),
    r.call(build),
    *attribute_scenes.preview_still(S, "ramp", attribute_scenes.low_view(FOCUS_CM, SUBJECT_WIDTH_CM, pitch=CURB_PITCH,
                                                                         yaw=FROM_ROAD_SQUARE_YAW)),
], out_dir=OUT_DIR, name=NAME, deliver=[
    r.picture("ramp", "img/attributes/curb-cut-attribute-ramp.png", crop="viewport"),
])
