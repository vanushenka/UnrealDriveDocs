"""The pictures of attributes/ComponentTemplateAttribute.md (shot list: docs/capture/shots/attributes/ComponentTemplateAttribute.json).

A straight road of one lane each side; a Spline Component profile placing the engine's cone (with its own material,
every 3 m) on the right lane, one key lifting it onto the lane. Preview, three-quarter camera. The plugin's sample cone
draws with a debug material, so the profile is a Blueprint made in memory (never saved) of the engine's basic shape.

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

NAME = "ComponentTemplateAttribute"
OUT_DIR = r.default_out_dir(os.path.join(CAPTURE_ROOT, "out", NAME))
S = {"scene": None}

# A Spline Component profile of the engine's cone, a Blueprint made in memory (the plugin's sample draws with a debug
# material).
CONES = attribute_scenes.CONES
ROAD_LENGTH_M = 40.0
CM = 100.0
# A low look along the right lane from just past the road's start, turned a little toward the lane: the cone at 3 m
# stands whole near the frame's foot, the row runs away along the lane, the road fills the frame's width.
FOCUS_CM = ((-ROAD_LENGTH_M / 2.0 + 5.3) * CM, attribute_scenes.LANE_WIDTH_M / 2.0 * CM, 0.0)
SUBJECT_WIDTH_CM = 800.0
ALONG_LANE_YAW = -25.0


def build():
    scenes.new_stage()
    S["scene"] = attribute_scenes.straight_road(OUT_DIR, "cones.mrn", [
        section([driving()], [driving(**{CONES: attribute(key(0, offset=[0.0, attribute_scenes.CONE_LIFT_CM]))})])], length=ROAD_LENGTH_M,
        extra_types=[attribute_scenes.shape_profile_type(CONES)], profile_marks=True)


r.run([
    r.window(),
    r.call(build),
    *attribute_scenes.preview_still(S, "cones", attribute_scenes.low_view(FOCUS_CM, SUBJECT_WIDTH_CM, yaw=ALONG_LANE_YAW),
                                    checks=[r.call(attribute_scenes.check_shapes_placed, CONES, attribute_scenes.CONE_MESH)]),
], out_dir=OUT_DIR, name=NAME, deliver=[
    r.picture("cones", "img/attributes/spline-component-cones.png", crop="viewport"),
])
