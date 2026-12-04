"""The pictures of attributes/CrossSectionAttribute.md (shot list: docs/capture/shots/attributes/CrossSectionAttribute.json).

A straight road of two driving lanes and a sidewalk each side, raised 1 m above the stage's ground; the centre line
carries Cross Section with one key at its defaults (Depth 30, Falloff Width 150, Exponent 2); the actor's build settings
turn Edge Profile on, Surface Density Mode Refined (Delaunay), Triangle Size 50. Edge Profile sinks everything outside
the driving surface by the full depth, the sidewalks too: on a road at the ground's height they would sink under it, so
the road stands raised. Preview, a low camera looking along the road at its start, so the cut end shows the driving
surface curving down into a gutter at both curbs.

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

NAME = "CrossSectionAttribute"
OUT_DIR = r.default_out_dir(os.path.join(CAPTURE_ROOT, "out", NAME))
S = {"scene": None}

TRIANGLE_SIZE_CM = 50
CM = 100.0
# Edge Profile sinks the gutter and the sidewalks below the road's own height: the road stands this high above the
# stage's ground so they stay above it.
ROAD_HEIGHT_M = 1.0
ROAD_LENGTH_M = 40.0
# A little way into the road from its start, the road running on away from the camera: the cut end shows the whole
# cross section, a gutter at each curb, and stands below the frame's middle with the road's first metres above it.
FOCUS_INTO_ROAD_M = 6.0
FOCUS_CM = ((-ROAD_LENGTH_M / 2.0 + FOCUS_INTO_ROAD_M) * CM, 0.0, ROAD_HEIGHT_M * CM)
# The cross section from sidewalk to sidewalk.
SUBJECT_WIDTH_CM = 1300.0
# Looking straight along the road, so the cut end faces the camera.
ALONG_ROAD_YAW = 0.0


def build():
    scenes.new_stage()
    settings = attribute_scenes.build_settings(edgeProfile=True, surfaceDensityMode="refined", triangleSize=TRIANGLE_SIZE_CM)
    S["scene"] = attribute_scenes.straight_road(OUT_DIR, "cross-section.mrn", [
        section([driving(), driving(), sidewalk()], [driving(), driving(), sidewalk()],
                centre={"CrossSection": attribute(key(0))})], length=ROAD_LENGTH_M,
        actor_fields=settings, height=ROAD_HEIGHT_M)


r.run([
    r.window(),
    r.call(build),
    *attribute_scenes.preview_still(S, "gutter", attribute_scenes.low_view(FOCUS_CM, SUBJECT_WIDTH_CM, yaw=ALONG_ROAD_YAW)),
], out_dir=OUT_DIR, name=NAME, deliver=[
    r.picture("gutter", "img/attributes/cross-section-attribute-gutter.png", crop="viewport"),
])
