"""Steps of the Meta Road editor mode for storyboards: the mode and its layout, a road and its end point selected the
way a person selects them, and an end dragged with the move gizmo.

    from docs_capture import metaroad as mr
    steps = mr.enter() + mr.select_end(scene_ref, "A", high_s=True) + [...]

A scene reference is a dict the storyboard fills with the Scene when its build step runs ({"scene": Scene}): steps
are made before the scene exists, and resolve positions from it when they start.
"""

import math

import unreal

from . import runner as r
from .ue import CaptureError

MODE_ID = "EM_MetaRoadEditorMode"
PANEL_TAB = "Meta Road"
# Tabs closed for the captures: the docked ones, so the viewport takes the window beside the mode panel, and the Message
# Log the editor floats in a window of its own when the project has load errors.
CLOSED_TABS = ("Content Browser", "Output Log", "Outliner", "Details", "World Partition", "Message Log")
EDIT_PALETTE = "Edit"
SPLINE_TILE = "Spline"
JUNCTION_TILE = "Junction"
ACCEPT_BUTTON = "Accept"
VIEW_SCHEMATIC = "Schematic"
VIEW_PREVIEW = "Preview"
# Frames a change of view gets before a capture: the Preview builds the road meshes it shows.
VIEW_FRAMES = 30
# Where an axis of the move gizmo is grabbed: this many Slate units out from its pivot along the arrow (the gizmo is drawn
# at a constant size on screen, its arrows about 90 units long at scale 1).
GIZMO_GRAB_UNITS = 60.0
# A world step along an axis that gives the axis' direction on screen (cm).
AXIS_PROBE_CM = 100.0
SELECT_FRAMES = 6
VISIBILITY_SETTINGS = "/Script/MetaRoadEditor.MetaRoadVisibilitySettings"
DRAW_BOUNDARIES = "bDrawBoundaries"
TILES_VISIBILITY = "bTilesVisibility"
ROAD_ALWAYS_VISIBLE = "bRoadAlwaysVisible"


def selection():
    return list(unreal.MetaRoadBlueprintLibrary.get_selection_addresses())


def junction_count(scene_ref):
    return sum(len(actor.get_editor_property("junctions")) for actor in scene_ref["scene"].actors)


def _visibility_switch(name, shown):
    """A switch of the Visibility panel (Misc > Visibility) set as the panel sets it; the host's own setting is put back
    when the storyboard ends."""
    def step(rn):
        settings = unreal.get_default_object(unreal.load_class(None, VISIBILITY_SETTINGS))
        before = settings.get_editor_property(name)
        rn.restore_at_end(name, lambda: settings.set_editor_property(name, before))
        settings.set_editor_property(name, shown)
        for _ in range(SELECT_FRAMES):
            yield
    return step


def draw_boundaries(shown):
    """The Visibility panel's Draw Boundaries: the thin blue contours the Preview draws over each previewed road's
    meshes. Off is its shipped default and enter() sets it so."""
    return _visibility_switch(DRAW_BOUNDARIES, shown)


def tiles_visibility(shown):
    """The Visibility panel's Tiles Visibility: the map tiles a level's tile window draws under its roads."""
    return _visibility_switch(TILES_VISIBILITY, shown)


def road_always_visible(shown):
    """The Visibility panel's Road Always Visible: outside the mode, every road drawn, not only the selected ones."""
    return _visibility_switch(ROAD_ALWAYS_VISIBLE, shown)


def enter():
    """The mode on as a user first meets it (Draw Boundaries off), the other panels and windows closed."""
    return [
        r.mode(MODE_ID, settle=20),
        draw_boundaries(False),
        r.close_tabs(*CLOSED_TABS),
        r.only_main_window(),
    ]


def _road_middle(scene_ref, road):
    def at(rn):
        spline = scene_ref["scene"].road(road)
        length = spline.get_spline_length()
        return r.World(spline.get_location_at_distance_along_spline(length / 2.0, unreal.SplineCoordinateSpace.WORLD))
    return at


def _road_end(scene_ref, road, high_s):
    def at(rn):
        return r.World(scene_ref["scene"].end_location(road, high_s))
    return at


def _check_selected(scene_ref, road, point):
    def predicate():
        addresses = selection()
        ok = len(addresses) == 1 and ("/P#" in addresses[0]) == point
        if not ok:
            unreal.log_warning(f"[docs_capture] selection is {addresses}")
        return ok
    what = f"the end point of road {road}" if point else f"road {road}"
    return r.check(predicate, f"the click did not select {what} alone")


def select_road(scene_ref, road):
    """Clicks the middle of a road, as a person selects it."""
    return [r.click(_road_middle(scene_ref, road)), r.wait(SELECT_FRAMES), _check_selected(scene_ref, road, False)]


def open_tile(palette, tile):
    """A palette of the mode panel (Create, Edit, I/O, Misc), then one of its tiles by its label: the tile's sub-panel
    opens under them."""
    return [
        r.click(r.Text(palette, tab=PANEL_TAB)),
        r.wait(SELECT_FRAMES),
        r.click(r.Text(tile, tab=PANEL_TAB)),
        r.wait(SELECT_FRAMES),
    ]


def open_spline_mode():
    """Edit > Spline in the mode panel."""
    return open_tile(EDIT_PALETTE, SPLINE_TILE)


def view(name):
    """Schematic or Preview in the panel's View row; the Preview gets frames to build what it shows."""
    if name not in (VIEW_SCHEMATIC, VIEW_PREVIEW):
        raise CaptureError(f"no view {name!r}: {VIEW_SCHEMATIC!r} or {VIEW_PREVIEW!r}")
    return [r.click(r.Text(name, tab=PANEL_TAB)), r.wait(VIEW_FRAMES)]


def select_actors(scene_ref):
    """Every actor of the scene selected, as Ctrl+A in the Outliner selects them (a still shows no pointer)."""
    def select():
        unreal.get_editor_subsystem(unreal.EditorActorSubsystem).set_selected_level_actors(scene_ref["scene"].actors)
    return [r.call(select), r.wait(SELECT_FRAMES)]


def result_view(scene_ref):
    """A picture of a result: the scene's actors selected so the Preview builds their meshes, the Preview view, and
    no selection outline (r.selection_outline: Game View); r.selection_outline(True) after the still."""
    return select_actors(scene_ref) + view(VIEW_PREVIEW) + [r.selection_outline(False)]


def click_end(scene_ref, road, high_s=True):
    """Clicks a road's end point so it alone is selected (the Spline sub-mode on, the road selected)."""
    return [r.click(_road_end(scene_ref, road, high_s)), r.wait(SELECT_FRAMES), _check_selected(scene_ref, road, True)]


def select_end(scene_ref, road, high_s=True):
    return select_road(scene_ref, road) + open_spline_mode() + click_end(scene_ref, road, high_s)


class GizmoDrag:
    """An end point dragged by one arrow of the move gizmo from where it stands to a world location.

    The arrow is grabbed GIZMO_GRAB_UNITS out from the pivot; the pointer then moves by the screen offset between the
    end and the target, so the gizmo carries the end there along its axis. Everything is measured when grab() resolves
    (the camera does not move during the drag)."""

    def __init__(self, scene_ref, road, high_s, axis, target):
        self.scene_ref, self.road, self.high_s, self.axis = scene_ref, road, high_s, axis
        self.target = target   # a world location (cm), or a function of the Scene returning one
        self.grab_pixel = None
        self.offset = None

    def _measure(self, rn):
        if not rn.ed.gizmo_visible():
            raise CaptureError("the transform gizmo is hidden: there is no arrow to grab")
        start =self.scene_ref["scene"].end_location(self.road, self.high_s)
        target = self.target(self.scene_ref["scene"]) if callable(self.target) else self.target
        step = unreal.Vector(*[AXIS_PROBE_CM if a == self.axis else 0.0 for a in "xyz"])
        pivot = rn.ed.world_to_window(start)
        tip = rn.ed.world_to_window(start + step)
        goal = rn.ed.world_to_window(_vector(target))
        if None in (pivot, tip, goal):
            raise CaptureError("the dragged end or its target is behind the camera")
        dx, dy = tip[0] - pivot[0], tip[1] - pivot[1]
        length = math.hypot(dx, dy)
        if length < 1.0:
            raise CaptureError(f"the gizmo's {self.axis} axis points at the camera: no arrow to grab")
        reach = GIZMO_GRAB_UNITS * rn.ed.dpi_scale()
        self.grab_pixel = (pivot[0] + dx / length * reach, pivot[1] + dy / length * reach)
        self.offset = (goal[0] - pivot[0], goal[1] - pivot[1])

    def grab(self, rn):
        self._measure(rn)
        return self.grab_pixel

    def at(self, fraction):
        """The pointer position that carries the end `fraction` of the way to the target."""
        def position(rn):
            if self.grab_pixel is None:
                raise CaptureError("GizmoDrag.at() before grab()")
            return (self.grab_pixel[0] + self.offset[0] * fraction, self.grab_pixel[1] + self.offset[1] * fraction)
        return position


def _vector(value):
    return value if isinstance(value, unreal.Vector) else unreal.Vector(*value)
