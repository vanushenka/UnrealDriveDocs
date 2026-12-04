"""The pictures of attributes/ActorTemplateAttribute.md (shot list: docs/capture/shots/attributes/ActorTemplateAttribute.json).

A straight road of two driving lanes and a sidewalk each side; a Spline Actor profile spawning a lamp (a pole of the
engine's cylinder and a sphere on top, with their own material, every 10 m) on the right sidewalk, one key. Preview,
three-quarter camera. The plugin's sample lamp is a cube with a debug material, so the profile and the lamp are
Blueprints made in memory (never saved).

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

NAME = "ActorTemplateAttribute"
OUT_DIR = r.default_out_dir(os.path.join(CAPTURE_ROOT, "out", NAME))
S = {"scene": None}

# A Spline Actor profile spawning a lamp of the engine's cylinder and sphere, a Blueprint made in memory (the plugin's
# sample lamp is a cube drawn with a debug material).
LAMPS = attribute_scenes.LAMPS
CM = 100.0
# A low look along the right sidewalk from over the right lanes, turned a little toward it: the lamps stand one behind
# another along it, the nearest ones large, the road filling the rest of the frame.
FOCUS_CM = (-500.0, (2.0 * attribute_scenes.LANE_WIDTH_M + attribute_scenes.SIDEWALK_WIDTH_M / 2.0) * CM,
            attribute_scenes.POLE_HEIGHT_CM / 2.0)
SUBJECT_WIDTH_CM = 1600.0
ALONG_SIDEWALK_YAW = 20.0
ROAD_LENGTH_M = 60.0


def build():
    scenes.new_stage()
    S["scene"] = attribute_scenes.straight_road(OUT_DIR, "lamps.mrn", [
        section([driving(), driving(), sidewalk()], [driving(), driving(), sidewalk(**{LAMPS: attribute(key(0))})])],
        length=ROAD_LENGTH_M, extra_types=[attribute_scenes.shape_profile_type(LAMPS)], profile_marks=True)


r.run([
    r.window(),
    r.call(build),
    *attribute_scenes.preview_still(S, "lamps", attribute_scenes.low_view(FOCUS_CM, SUBJECT_WIDTH_CM, yaw=ALONG_SIDEWALK_YAW),
                                    checks=[r.call(attribute_scenes.check_shapes_placed, LAMPS, attribute_scenes.CYLINDER_MESH)]),
], out_dir=OUT_DIR, name=NAME, deliver=[
    r.picture("lamps", "img/attributes/spline-actor-lamps.png", crop="viewport"),
])
