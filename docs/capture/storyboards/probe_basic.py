"""Probe of the capture tooling on any level, nothing of MetaRoad needed.

Sets the window size, captures the window and the viewport, sweeps the pointer across the viewport, clicks a cube
it spawns, drags it along X with the move gizmo while recording, and checks that the cube moved. The cube is
destroyed at the end; the level is left modified (unsaved).

Run in the editor: py "<repo>/docs/capture/storyboards/probe_basic.py"
Output: DOCS_CAPTURE_OUT, else docs/capture/out/probe_basic/.
"""

import importlib
import math
import os
import sys

import unreal

CAPTURE_ROOT = os.environ.get("DOCS_CAPTURE_ROOT") or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(CAPTURE_ROOT, "py"))

import docs_capture.ue
import docs_capture.runner
importlib.reload(docs_capture.ue)      # Re-running in the same editor picks up edits.
importlib.reload(docs_capture.runner)
from docs_capture import runner as r

NAME = "probe_basic"
WINDOW_SIZE = (1600, 900)
CUBE_LABEL = "DocsCaptureProbeCube"
CUBE_MESH = "/Engine/BasicShapes/Cube"
CUBE_LOCATION = unreal.Vector(0.0, 0.0, 50.0)
CAMERA_LOCATION = unreal.Vector(-450.0, -350.0, 300.0)
# The move gizmo's X arrow is grabbed this far from the pivot along its screen direction, in Slate units
# (multiplied by the window's DPI scale); the arrow is drawn at a constant screen size.
GIZMO_GRAB_DISTANCE = 60.0
# How far the drag carries the X arrow on screen, in Slate units.
GIZMO_DRAG_DISTANCE = 220.0
# A world step along X that gives the arrow's direction on screen.
AXIS_PROBE_LENGTH = 100.0
# The cube must move at least this far along X for the probe to pass (centimetres).
MIN_MOVE = 10.0
RECORD_TAIL_FRAMES = 30

OUT_DIR = r.default_out_dir(os.path.join(CAPTURE_ROOT, "out", NAME))
actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
state = {}


def find_cube():
    return next((a for a in actors.get_all_level_actors() if a.get_actor_label() == CUBE_LABEL), None)


def spawn_cube():
    old = find_cube()
    if old is not None:
        actors.destroy_actor(old)
    cube = actors.spawn_actor_from_class(unreal.StaticMeshActor, CUBE_LOCATION)
    cube.set_actor_label(CUBE_LABEL)
    cube.static_mesh_component.set_static_mesh(unreal.load_asset(CUBE_MESH))
    actors.set_selected_level_actors([])
    state["start"] = cube.get_actor_location()


def destroy_cube():
    cube = find_cube()
    if cube is not None:
        actors.destroy_actor(cube)


def cube_moved():
    cube = find_cube()
    moved = cube.get_actor_location().x - state["start"].x
    unreal.log(f"[docs_capture] probe_basic: the gizmo drag moved the cube {moved:.1f} cm along X")
    return abs(moved) >= MIN_MOVE


def cube_selected():
    return any(a.get_actor_label() == CUBE_LABEL for a in actors.get_selected_level_actors())


def x_axis_on_screen(rn):
    """(pivot pixel, unit direction of +X on screen)."""
    pivot = rn.ed.world_to_window(CUBE_LOCATION)
    tip = rn.ed.world_to_window(CUBE_LOCATION + unreal.Vector(AXIS_PROBE_LENGTH, 0.0, 0.0))
    if pivot is None or tip is None:
        raise r.CaptureError("the cube is behind the camera")
    dx, dy = tip[0] - pivot[0], tip[1] - pivot[1]
    length = math.hypot(dx, dy)
    return pivot, (dx / length, dy / length)


def gizmo_grab(rn):
    pivot, direction = x_axis_on_screen(rn)
    reach = GIZMO_GRAB_DISTANCE * rn.ed.dpi_scale()
    return (pivot[0] + direction[0] * reach, pivot[1] + direction[1] * reach)


def gizmo_target(rn):
    pivot, direction = x_axis_on_screen(rn)
    reach = (GIZMO_GRAB_DISTANCE + GIZMO_DRAG_DISTANCE) * rn.ed.dpi_scale()
    return (pivot[0] + direction[0] * reach, pivot[1] + direction[1] * reach)


camera_rotation = unreal.MathLibrary.find_look_at_rotation(CAMERA_LOCATION, CUBE_LOCATION)

r.run([
    r.window(*WINDOW_SIZE),
    r.call(spawn_cube),
    r.camera(CAMERA_LOCATION, camera_rotation, settle=5),
    r.still("window", target="window"),
    r.still("viewport", target="viewport"),
    r.describe(r.ViewportFrac(0.5, 0.5)),
    r.record("pointer_and_gizmo", target="viewport"),
    r.jump(r.ViewportFrac(0.1, 0.5)),
    r.move(r.ViewportFrac(0.9, 0.5), frames=30),
    r.click(r.World(CUBE_LOCATION)),
    r.wait(5),
    r.check(cube_selected, "the click did not select the cube"),
    r.tap("W"),                      # Translate mode, as a person presses W.
    r.drag(gizmo_grab, gizmo_target, frames=30),
    r.wait(RECORD_TAIL_FRAMES),
    r.stop(),
    r.still("after_drag", target="window"),
    r.check(cube_moved, "the gizmo drag did not move the cube"),
], out_dir=OUT_DIR, name=NAME, on_finish=[destroy_cube])
