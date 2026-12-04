"""The pictures of attributes/PolygonAttribute.md (shot list: docs/capture/shots/attributes/PolygonAttribute.json).

A straight road of one lane each side with its lane lines (solid lines on the centre line and the outer edges); the
right lane carries a Polygon attribute with two keys: a turn arrow and, further along, a give-way line (GiveWay_Slow:
the plugin ships no stop-line profile). Preview, top camera on the road's centre line between the stamps.
The video (a profile dragged from the Content Browser) waits for drag and drop of assets.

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

NAME = "PolygonAttribute"
OUT_DIR = r.default_out_dir(os.path.join(CAPTURE_ROOT, "out", NAME))
S = {"scene": None}

CM = 100.0
ARROWS = attribute_scenes.PROFILES + "Arrows/"
ARROW = attribute_scenes.asset(ARROWS, "TurnRight_Slow")
LINE = attribute_scenes.asset(ARROWS, "GiveWay_Slow")
ARROW_AT_M, LINE_AT_M = 20.0, 33.0
# The camera looks straight down at the road's centre line between the two stamps (the road's middle is at 20 m).
FOCUS_CM = ((ARROW_AT_M + LINE_AT_M) / 2.0 * CM - 20.0 * CM, 0.0, 0.0)
SUBJECT_WIDTH_CM = 1300.0


def build():
    scenes.new_stage()
    polygon = attribute(key(ARROW_AT_M, refs={"profile": ARROW}), key(LINE_AT_M, refs={"profile": LINE}))
    line = attribute_scenes.lane_line
    S["scene"] = attribute_scenes.straight_road(OUT_DIR, "polygon.mrn", [
        section([driving(Mark=line())], [driving(Polygon=polygon, Mark=line())], centre={"Mark": line()})])


r.run([
    r.window(),
    r.call(build),
    *attribute_scenes.preview_still(S, "stamps", lambda: cameras.top(FOCUS_CM, SUBJECT_WIDTH_CM)),
], out_dir=OUT_DIR, name=NAME, deliver=[
    r.picture("stamps", "img/attributes/polygon-stamps.png", crop="viewport"),
])
