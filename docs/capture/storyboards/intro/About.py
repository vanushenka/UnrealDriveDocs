"""The picture of introduction/About.md (shot list: docs/capture/shots/intro/About.json).

  img/intro/about-interchange.png   a small network MetaRoad built, in the Preview, three-quarter view

The scene is built by script on the docs' stage (about_scene.py): a crossing of an avenue and a street with sidewalks,
crosswalks and turn arrows, a T further along the avenue, and a roundabout with a lawn island at the end of the street.
Every road actor is selected, because the Preview builds the meshes of the selected actors only (mr.result_view: no
selection drawing over them). The camera looks north-east over the crossing, the rest of the network leading away from
it; the roads that lead away run on past the frame.

Run through capture.py (docs/capture/README.md); output: DOCS_CAPTURE_OUT, else docs/capture/out/<name>.
"""

import importlib
import os
import sys

import unreal

CAPTURE_ROOT = os.environ.get("DOCS_CAPTURE_ROOT") or os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(CAPTURE_ROOT, "py"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import docs_capture.ue
import docs_capture.runner
import docs_capture.scenes
import docs_capture.cameras
import docs_capture.metaroad
import about_scene
for module in (docs_capture.ue, docs_capture.runner, docs_capture.scenes, docs_capture.cameras, docs_capture.metaroad,
               about_scene):
    importlib.reload(module)   # Several boards run in one editor: each reloads the library.
from docs_capture import cameras, scenes
from docs_capture import metaroad as mr
from docs_capture import runner as r

NAME = "About"
OUT_DIR = r.default_out_dir(os.path.join(CAPTURE_ROOT, "out", NAME))
PREVIEW_FRAMES = 150          # The Preview's meshes of every road actor of the network.
CAMERA_SETTLE = 20
POINTER_REST = r.ViewportFrac(0.99, 0.99)
# The camera: aimed at a scene point north-east of the crossing (m), so the crossing stands in the lower middle and the
# roundabout and the T lead the eye away; the network this wide across the view (m); turned to look north-east, and a
# little steeper than the library's three-quarter view, so the far edge of the stage's ground stays out of the frame.
# Aimed and sized so the crossing stands whole with its four crosswalks above the bottom edge and the T's mouth well
# inside the right edge, its side road leading out of the frame.
AIM_M = (12.0, 20.0)
WIDTH_M = 115.0
YAW_DEG = -50.0
PITCH_DEG = -38.0


class _LevelRoads:
    """Every road actor of the level: junction builds put insides and cut halves into actors the scene never named."""
    @property
    def actors(self):
        return about_scene.metaroads()


S = {"scene": _LevelRoads()}


def build():
    scenes.new_stage()
    about_scene.build()


def network_view():
    """The three-quarter camera at AIM_M, turned to YAW_DEG, looking PITCH_DEG down, WIDTH_M across."""
    rotation = unreal.Rotator(roll=0.0, pitch=PITCH_DEG, yaw=YAW_DEG)
    forward = rotation.get_forward_vector()
    distance = cameras._distance(WIDTH_M * scenes.CM)
    aim = scenes.world_point(AIM_M)
    return (unreal.Vector(aim.x - forward.x * distance, aim.y - forward.y * distance, aim.z - forward.z * distance),
            rotation)


r.run([
    r.window(),
    r.call(build),
    *mr.enter(),
    r.camera(network_view, settle=CAMERA_SETTLE),
    *mr.result_view(S),                                 # every road actor selected, the Preview, no outline
    r.jump(POINTER_REST),
    r.wait(PREVIEW_FRAMES),
    r.still("network"),
    r.selection_outline(True),
], out_dir=OUT_DIR, name=NAME, deliver=[
    r.picture("network", "img/intro/about-interchange.png", crop="viewport"),
])
