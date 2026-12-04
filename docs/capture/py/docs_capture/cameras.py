"""The two cameras of IMAGES.md, as (location, rotation) for runner.camera().

    r.camera(*cameras.top(center, subject_width))
    r.camera(*cameras.three_quarter(center, subject_width))

`center` is a world location in centimetres (unreal.Vector or a tuple), `subject_width` the width in centimetres the
subject spans across the view; the camera stands where the subject fills SUBJECT_FILL of the viewport's width.
"""

import math

import unreal

# The level viewport's horizontal field of view in degrees (the editor's default).
FOV_DEG = 90.0
# The part of the viewport's width the subject fills.
SUBJECT_FILL = 0.6
# top: straight down, +x running to the right, +y down the screen.
TOP_PITCH, TOP_YAW = -90.0, -90.0
# three-quarter: looking down at 35 degrees, a road along +x running away to the right.
THREE_QUARTER_PITCH, THREE_QUARTER_YAW = -35.0, -40.0


def _vector(value):
    return value if isinstance(value, unreal.Vector) else unreal.Vector(*value)


def _distance(subject_width):
    return subject_width / (SUBJECT_FILL * 2.0 * math.tan(math.radians(FOV_DEG) / 2.0))


def top(center, subject_width):
    c = _vector(center)
    return (unreal.Vector(c.x, c.y, c.z + _distance(subject_width)),
            unreal.Rotator(roll=0.0, pitch=TOP_PITCH, yaw=TOP_YAW))


def top_of(scene_ref, margin=1.0, roads=None):
    """A function for runner.camera(): the top camera over a scene's roads when the step starts (scene_ref["scene"]),
    `margin` times their width (or their depth seen at the viewport's aspect, whichever needs more)."""
    def framing():
        centre, width, depth = scene_ref["scene"].bounds(roads)
        return top(centre, max(width, depth * TOP_DEPTH_TO_WIDTH) * margin)
    return framing


# A scene's depth (along y) is framed as this much width: the viewport beside the mode panel is about 1.7 times as wide
# as it is high, and the subject keeps a margin above and below.
TOP_DEPTH_TO_WIDTH = 2.2


def three_quarter(center, subject_width):
    c = _vector(center)
    rotation = unreal.Rotator(roll=0.0, pitch=THREE_QUARTER_PITCH, yaw=THREE_QUARTER_YAW)
    forward = rotation.get_forward_vector()
    d = _distance(subject_width)
    return (unreal.Vector(c.x - forward.x * d, c.y - forward.y * d, c.z - forward.z * d), rotation)


def three_quarter_of(scene_ref, margin=1.0, roads=None):
    """A function for runner.camera(): the three-quarter camera at a scene's roads, sized by the larger of their width
    and depth."""
    def framing():
        centre, width, depth = scene_ref["scene"].bounds(roads)
        return three_quarter(centre, max(width, depth) * margin)
    return framing
