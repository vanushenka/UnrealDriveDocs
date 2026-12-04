"""The scene of the three quick starts (getting-started/QuickStart*.md), made as the pages make it.

Road 1 is drawn with four clicks (Create > Spline, then Create New Actor), road 2 with three clicks starting a few metres
past road 1's end, road 3 with three clicks ending a few metres short of road 1's side. Each road goes into an actor of
its own, as Create New Actor puts it. What a pointer cannot do yet (a menu, a drag of the move gizmo under the top
camera) is done through the plugin's Blueprint library, the way a game does it: the join of two ends, the T, an arrow,
the control, the recipe and the corners of a junction, a lane added.

Positions are world metres seen by the top camera: x to the right, y down the screen. Nothing is saved.
"""

import time

import unreal

from docs_capture import cameras, scenes
from docs_capture import metaroad as mr
from docs_capture import runner as r
from docs_capture.ue import CaptureError

LIB = unreal.MetaRoadNetworkLibrary
CM = 100.0
CREATE_PALETTE = "Create"
EDIT_PALETTE = "Edit"
SPLINE_TILE = "Spline"
SECTION_TILE = "Section"
BAKE_TILE = "Bake"
JUNCTION_TILE = "Junction"
CREATE_NEW_ACTOR = "Create New Actor"
ACCEPT = "Accept"
CHANGE_ARMS = "Change Arms..."
SHAPE_OPTIONS = "Shape Options"
BAKE_SELECTED = "Bake Selected"

# The roads as a person draws them (metres). Road 1 runs along x; road 2 starts this far past its end and bends away up
# the screen; road 3 comes from below the screen towards road 1's middle and ends short of its near edge.
ROAD_1 = [(-36.0, 0.0), (-12.0, 0.0), (12.0, 0.0), (36.0, 0.0)]
ROAD_2_GAP_M = 6.0
ROAD_2 = [(ROAD_1[-1][0] + ROAD_2_GAP_M, 0.0), (58.0, -5.0), (72.0, -15.0)]
ROAD_3_END_Y_M = 13.5      # Road 1's near edge (a lane, a shoulder, a sidewalk) is 8.5 m below its line: 5 m short of it.
ROAD_3 = [(0.0, 42.0), (0.0, 27.0), (0.0, ROAD_3_END_Y_M)]

# Frames a click in the drawing tool gets before the next one; frames a tool, a panel or a build gets to settle.
CLICK_FRAMES = 6
SETTLE_FRAMES = 20
# A toast (a tool's verdict, a build's) stands about 4 s and fades: stills wait it out.
TOAST_SECONDS = 7.0
# The top cameras of the pages: road 1 alone, the three roads, the T. Centre (m) and subject width (m).
TOP_ROAD_1 = ((0.0, 0.0), 70.0)
TOP_THREE_ROADS = ((18.0, 13.0), 112.0)
TOP_T = ((0.0, 6.0), 52.0)
# The T's mouth close, where road 3 meets road 1's near edge: from above (its arm and stub read), and from three-quarter
# view (its corners fill the frame).
TOP_MOUTH = ((0.0, 8.0), 32.0)
THREE_QUARTER_MOUTH = ((0.0, 8.0), 40.0)
# Empty ground under those cameras, clicked to end the editing of a road: well off road 1 (its edges 8.5 m off its line)
# and, under the T's camera, west of road 3.
GROUND_ROAD_1 = (0.0, 20.0)
GROUND_T = (-28.0, 24.0)
# A point inside road 1's first driving lane (half a lane off its line), west of the T: a click there takes the road
# (a click on the line itself may take its end's key, whose handle is drawn over it).
ROAD_1_LANE = (-24.0, 1.75)
# The hint the Spline sub-mode shows beside the road it edits.
LANE_HINT = "Hold to draw a road from a lane"
# The three-quarter cameras frame the roads named with this margin.
THREE_QUARTER_MARGIN = 0.85
# The road is clicked this far along it to select it (its middle may be a junction's inside).
SELECT_AT = 0.25
STUB_LENGTH_CM = 300.0
OWN_CORNER_KERB_CM = 1000.0
# The stage's ground, this many times larger: a three-quarter view's far corner sees past the stage's ground.
GROUND_LABEL = "DocsGround"
GROUND_GROWTH = 5.0


def world():
    return unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()


def _metaroads():
    return [a for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
            if isinstance(a, unreal.MetaRoad)]


def _at(point):
    return unreal.Vector(point[0] * CM, point[1] * CM, 0.0)


def done(result, what):
    """The operation's result where it did what was asked; its verdict in the log either way."""
    verdict = result.get_editor_property("verdict")
    unreal.log(f"[docs_capture] {what}: {verdict}")
    if not result.get_editor_property("done"):
        raise CaptureError(f"{what}: {verdict}")
    return result


class Board:
    """What a board has made so far: the roads by name, their actors, the junction; S for the cameras."""

    def __init__(self):
        self.S = {"scene": None}
        self.roads = {}
        self.actors = {}
        self.junction = None
        self._before = set()
        self._lanes = None

    # -- the stage --

    def stage(self):
        def make():
            scenes.new_stage()
            for actor in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
                if actor.get_actor_label() == GROUND_LABEL:
                    actor.set_actor_scale3d(actor.get_actor_scale3d() * unreal.Vector(GROUND_GROWTH, GROUND_GROWTH, 1.0))
            self.roads.clear()
            self.actors.clear()
            self.junction = None
            self.S["scene"] = None
        return r.call(make)

    def _scene(self):
        self.S["scene"] = scenes.Scene(_metaroads(), dict(self.roads))

    # -- drawing --

    def begin_road(self):
        """Create > Spline: the Draw Spline tool."""
        def remember():
            self._before = {a.get_name() for a in _metaroads()}
        return [r.call(remember), *mr.open_tile(CREATE_PALETTE, SPLINE_TILE)]

    def points(self, points):
        steps = []
        for point in points:
            steps += [r.click(r.World(_at(point))), r.wait(CLICK_FRAMES)]
        return steps

    def create_actor(self, name):
        """Create New Actor in the bar at the bottom of the viewport: the road drawn goes into a new MetaRoad actor."""
        def collect():
            made = [a for a in _metaroads() if a.get_name() not in self._before]
            if len(made) != 1:
                raise CaptureError(f"Create New Actor made {len(made)} MetaRoad actors")
            splines = list(made[0].get_components_by_class(unreal.RoadSplineComponent))
            if len(splines) != 1:
                raise CaptureError(f"the new actor holds {len(splines)} roads")
            self.actors[name] = made[0]
            self.roads[name] = splines[0]
            self._scene()
        return [r.click(r.Text(CREATE_NEW_ACTOR)), r.wait(SETTLE_FRAMES), r.call(collect)]

    def draw(self, name, points):
        return self.begin_road() + self.points(points) + self.create_actor(name)

    # -- selections --

    def select_road(self, name, fraction=SELECT_AT):
        """A click on a road this far along it, checked: that road alone is selected."""
        def at(rn):
            spline = self.roads[name]
            return r.World(spline.get_location_at_distance_along_spline(spline.get_spline_length() * fraction,
                                                                        unreal.SplineCoordinateSpace.WORLD))

        def selected():
            addresses = mr.selection()
            if len(addresses) != 1 or "/P#" in addresses[0]:
                unreal.log_warning(f"[docs_capture] selection is {addresses}")
                return False
            return True
        return [r.click(at), r.wait(mr.SELECT_FRAMES), r.check(selected, f"the click did not select road {name} alone")]

    def result_view(self):
        """mr.result_view over every MetaRoad actor of the level: the scene is read again first, as a junction's build
        may have added an actor. r.selection_outline(True) after the still gives the outline back."""
        return [r.call(self._scene), *mr.result_view(self.S)]

    def deselect(self):
        def clear():
            unreal.get_editor_subsystem(unreal.EditorActorSubsystem).set_selected_level_actors([])
        return [r.call(clear), r.wait(mr.SELECT_FRAMES)]

    def let_go(self, lane, ground):
        """The Spline sub-mode lets go of what it holds, as a person makes it: a click on a road's lane (the road is taken
        in place of a junction the Junction tool left selected, whose cut lines the viewport draws across its seams), then
        a click on empty ground (the editing of the road ends, and with it the key hint beside it), then nothing
        selected. For a result's still: neither the cut lines nor the hint belong to a result. `lane`, `ground`: points
        (m) inside a lane and on empty ground under the current camera."""
        def road_alone():
            addresses = mr.selection()
            if len(addresses) != 1 or "/P#" in addresses[0]:
                unreal.log_warning(f"[docs_capture] selection is {addresses}")
                return False
            return True
        return [
            r.click(r.World(_at(lane))),
            r.wait(mr.SELECT_FRAMES),
            r.check(road_alone, "the click on the lane did not select its road alone"),
            r.click(r.World(_at(ground))),
            r.wait(mr.SELECT_FRAMES),
            *self.deselect(),
            r.check(lambda: not r.text_visible(LANE_HINT)(), "the key hint of an edited road stayed in the viewport"),
        ]

    # -- cameras --

    def top(self, framing):
        (x, y), width = framing
        return r.camera(*cameras.top(_at((x, y)), width * CM), settle=10)

    def three_quarter(self, names=None, margin=THREE_QUARTER_MARGIN):
        return r.camera(cameras.three_quarter_of(self.S, margin=margin, roads=names), settle=10)

    def three_quarter_at(self, framing):
        (x, y), width = framing
        return r.camera(*cameras.three_quarter(_at((x, y)), width * CM), settle=10)

    # -- the library's steps --

    def join_ends(self, moving, moving_high, onto, onto_high):
        """Two road ends joined, the moving one seated on the other: what a drag of the end onto the other end makes."""
        def join():
            a = LIB.road_end(self.roads[moving], moving_high)
            b = LIB.road_end(self.roads[onto], onto_high)
            done(LIB.create_link(world(), a, b), f"join {moving} onto {onto}")
        return [r.call(join), r.wait(SETTLE_FRAMES)]

    def land_t(self, end_road, host):
        """A road's last end landed on another road's side as a T, built: what a drag with Space makes and Accept builds."""
        def land():
            end = LIB.road_end(self.roads[end_road], True)
            result = done(LIB.land_end(end, self.roads[host], unreal.BodyCut.FULL_WIDTH), f"T of {end_road} on {host}")
            self.junction = result.get_editor_property("junction_id")
            home = [a.get_actor_label() for a in _metaroads() if any(
                _same(j.get_editor_property("junction_id"), self.junction) for j in a.get_editor_property("junctions"))]
            unreal.log(f"[docs_capture] the T's record is on {home}; road actors {[a.get_actor_label() for a in _metaroads()]}")
            self._scene()
        return [r.call(land), r.wait(SETTLE_FRAMES)]

    def record(self):
        found = [j for a in _metaroads() for j in a.get_editor_property("junctions")
                 if _same(j.get_editor_property("junction_id"), self.junction)]
        if len(found) != 1:
            raise CaptureError(f"{len(found)} records of the T")
        return found[0]

    def row_label(self):
        """The T's row in the Junction List, as the panel writes it: its arms are its approaches (a T on a road's body
        has five: the four pieces of the host's two cuts and the side road's end)."""
        record = self.record()
        arms = len(record.get_editor_property("approaches"))
        inside = len(record.get_editor_property("interior_road_ids"))
        return f"Junction · {arms} arms · {inside} inside"

    def list_title(self, host):
        """The Junction List's title over the host road's actor's rows."""
        actor = self.actors[host]
        return f"Junctions in {actor.get_actor_label()} ({len(actor.get_editor_property('junctions'))})"

    def select_junction(self, host, before=None):
        """Edit > Junction on the host road, then the T selected by its row in the Junction List, checked by its card;
        `before`: steps played while the list shows, before the row is clicked."""
        def row(rn):
            return r.Text(self.row_label(), tab=mr.PANEL_TAB)

        def has_row():
            listed = r.text_visible(self.row_label(), mr.PANEL_TAB)()
            unreal.log(f"[docs_capture] the T's row '{self.row_label()}' listed: {listed}")
            return listed
        return [
            *self.deselect(),
            *self.select_road(host),
            *mr.open_tile(EDIT_PALETTE, JUNCTION_TILE),
            r.check(has_row, "the T's row is not in the Junction List of the host road's actor"),
            *(before or []),
            r.click(row),
            r.wait(SETTLE_FRAMES),
            r.check(r.text_visible(CHANGE_ARMS, mr.PANEL_TAB), "the T's card did not open (no Change Arms...)"),
        ]

    def open_junction_tool(self):
        """Change Arms... on the card: the Junction tool over the T, its Accept and Cancel bar at the bottom of the viewport."""
        return [
            r.click(r.Text(CHANGE_ARMS, tab=mr.PANEL_TAB)),
            r.wait(SETTLE_FRAMES),
            r.check(r.text_visible(ACCEPT), "the Junction tool did not open with Accept"),
        ]

    def accept(self):
        return [r.click(r.Text(ACCEPT)), r.wait(SETTLE_FRAMES)]

    def authored(self):
        """A predicate: the T's movement table is a person's now (the first arrow set on a lane turns generation off)."""
        mode = self.record().get_editor_property("pairing_mode")
        unreal.log(f"[docs_capture] the T's pairing mode: {mode}")
        return mode != unreal.RoadPairingMode.AUTO

    def control_stop(self):
        def stop():
            done(LIB.set_control(world(), self.junction, unreal.RoadJunctionControl.STOP), "Traffic Control: Stop")
        return [r.call(stop), r.wait(SETTLE_FRAMES)]

    def stub_length(self, cm=STUB_LENGTH_CM):
        def stubs():
            recipe = self.record().get_editor_property("build_recipe")
            done(LIB.set_build_recipe(world(), self.junction, recipe.get_editor_property("forward_splines"),
                                      recipe.get_editor_property("turn_splines"), cm,
                                      recipe.get_editor_property("arm_stub_in_mouth"),
                                      recipe.get_editor_property("arm_stubs")), f"Stub Length {cm:g}")
            done(LIB.rebuild_interior(world(), self.junction), "the T laid again")
        return [r.call(stubs), r.wait(SETTLE_FRAMES)]

    def own_corners(self, cm=OWN_CORNER_KERB_CM):
        def corners():
            done(LIB.set_junction_corners(world(), self.junction, unreal.RoadJunctionCorners.OWN, cm), f"Own corners {cm:g}")
        return [r.call(corners), r.wait(SETTLE_FRAMES)]

    def lanes(self, name):
        """Every lane of the road, over its sections, both sides."""
        count = 0
        for section in self.roads[name].get_editor_property("road_layout").get_editor_property("sections"):
            for side in ("left_side", "right_side"):
                for sub in section.get_editor_property(side).get_editor_property("sub_sections"):
                    count += len(sub.get_editor_property("lanes"))
        return count

    def count_lanes(self, name):
        """Remembers the road's lane count, for lane_added."""
        def count():
            self._lanes = self.lanes(name)
        return r.call(count)

    def lane_added(self, name):
        """A predicate: the road has one lane more than count_lanes found."""
        def added():
            now = self.lanes(name)
            unreal.log(f"[docs_capture] {name}: {self._lanes} lanes before, {now} now")
            return now == self._lanes + 1
        return added

    def fresh(self):
        """Every road actor rebuilt, as the viewport's notice "road actors are out of date" asks: the notice gone from a
        still. Drawing a road and the library's edits leave actors to rebuild."""
        def rebuild():
            actors = _metaroads()
            result = unreal.MetaRoadBlueprintLibrary.rebuild_road_actors(actors, False)
            up_to_date, asked, refusal, cancelled, left = result
            unreal.log(f"[docs_capture] rebuilt {up_to_date} of {asked} road actors; {refusal} {list(left)}")
            if up_to_date != asked or refusal or cancelled:
                raise CaptureError(f"rebuild of the road actors: {up_to_date} of {asked}; {refusal}")
        return [r.call(rebuild), r.wait(SETTLE_FRAMES)]

    # -- the view --

    def leave_mode(self):
        """The Meta Road mode off, checked: no tab reads the mode's name."""
        return [r.leave_mode(mr.MODE_ID, settle=SETTLE_FRAMES),
                r.check(lambda: not r.text_visible(mr.PANEL_TAB)(), "the Meta Road mode is still on")]


class LateText(r.Text):
    """r.Text whose label is known only once the scene exists (a junction's row, the list's title): `label()` is asked
    when the position resolves, so a callout can box it too."""
    def __init__(self, label, tab="", index=0):
        super().__init__("", tab, index)
        self._label = label

    @property
    def text(self):
        return self._label()

    @text.setter
    def text(self, value):
        pass


def wait_seconds(seconds):
    """Waits this long in time, not frames: a toast's life is in seconds."""
    def step(rn):
        end = time.monotonic() + seconds
        while time.monotonic() < end:
            yield
    return step


def parking_spot(rn):
    """The empty lower part of the mode panel: no control there, nothing to hover or to click."""
    x, y, w, h = rn.ed.tab_rect(mr.PANEL_TAB)
    return (x + w * 0.5, y + h - 30.0)


def park():
    """The pointer onto the parking spot, so no tooltip and no hover stands in a still."""
    return r.move(parking_spot, frames=8)


def _guid(value):
    return unreal.GuidLibrary.conv_guid_to_string(value)


def _same(a, b):
    return _guid(a) == _guid(b)
