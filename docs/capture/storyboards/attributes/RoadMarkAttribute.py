"""The pictures of attributes/RoadMarkAttribute.md (shot list: docs/capture/shots/attributes/RoadMarkAttribute.json).

A straight two-lane road whose centre line's Mark is solid from 0 m and broken from 20 m, in Preview at the
three-quarter camera. The video (a Mark Profile dropped from the Content Browser) waits for drag and drop of assets.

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

NAME = "RoadMarkAttribute"
OUT_DIR = r.default_out_dir(os.path.join(CAPTURE_ROOT, "out", NAME))
S = {"scene": None}


# The camera looks at the centre line where it turns broken (20 m along the road: its middle).
FOCUS_CM = (0.0, 0.0, 0.0)
SUBJECT_WIDTH_CM = 1500.0


def build():
    scenes.new_stage()
    mark = attribute(key(0, refs={"profile": attribute_scenes.asset(attribute_scenes.MARKS, "solid_150")}),
                     key(20, refs={"profile": attribute_scenes.asset(attribute_scenes.MARKS, "broked_150_3000_4500")}))
    S["scene"] = attribute_scenes.straight_road(OUT_DIR, "road-mark.mrn", [
        section([driving(), driving()], [driving(), driving()], centre={"Mark": mark})])


r.run([
    r.window(),
    r.call(build),
    *attribute_scenes.preview_still(S, "solid-to-broken", lambda: cameras.three_quarter(FOCUS_CM, SUBJECT_WIDTH_CM)),
], out_dir=OUT_DIR, name=NAME, deliver=[
    r.picture("solid-to-broken", "img/attributes/road-mark-attribute-solid-to-broken.png", crop="viewport"),
])
