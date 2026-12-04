"""The pictures of attributes/RoadZoneAttribute.md (shot list: docs/capture/shots/attributes/RoadZoneAttribute.json).

A straight two-lane road whose right outer lane carries Road Zone keys at 15 m (Override Material, a shipped
surface material) and 25 m (nothing overridden), in Preview at the three-quarter camera.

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

NAME = "RoadZoneAttribute"
OUT_DIR = r.default_out_dir(os.path.join(CAPTURE_ROOT, "out", NAME))
S = {"scene": None}

# A shipped surface material of another colour than the asphalt.
PAVING = attribute_scenes.asset(attribute_scenes.MATERIALS, "MI_Bus")

CM = 100.0
# The camera looks at the right outer lane around the stretch (15 m to 25 m: the road's middle).
FOCUS_CM = (0.0, 1.5 * attribute_scenes.LANE_WIDTH_M * CM, 0.0)
SUBJECT_WIDTH_CM = 1100.0
# A low look along the road, turned a little toward the right lanes: the road runs across the whole frame.
ALONG_ROAD_YAW = -20.0


def build():
    scenes.new_stage()
    zone = attribute(key(15, roadZone={"bOverrideMaterial": True, "extensions": {"METAROAD": {"overrideMaterial": PAVING}}}),
                     key(25))
    S["scene"] = attribute_scenes.straight_road(OUT_DIR, "road-zone.mrn", [
        section([driving(), driving()], [driving(), driving(Zone=zone)])], profile_marks=True)


r.run([
    r.window(),
    r.call(build),
    *attribute_scenes.preview_still(S, "stretch", attribute_scenes.low_view(FOCUS_CM, SUBJECT_WIDTH_CM, yaw=ALONG_ROAD_YAW)),
], out_dir=OUT_DIR, name=NAME, deliver=[
    r.picture("stretch", "img/attributes/road-zone-attribute-stretch.png", crop="viewport"),
])
