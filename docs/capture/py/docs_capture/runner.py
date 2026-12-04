"""A storyboard runner stepped by the editor's Slate tick.

A storyboard is a list of steps. Each step runs over zero or more editor frames; steps that need no frame run in the
same tick as the next one. While a recording is on, every tick first captures a frame and then advances the
storyboard, so frame N shows the editor after the input of tick N-1 has been processed and drawn.

    from docs_capture import runner as r
    r.run([
        r.window(1600, 900),
        r.record("sweep", target="viewport"),
        r.move(r.ViewportFrac(0.9, 0.5), frames=30),
        r.stop(),
    ], out_dir="C:/captures", name="example")

Positions ("at" / "to" arguments) are resolved when their step starts:
    (x, y)                 window pixels
    Viewport(x, y)         pixels from the viewport's top-left corner
    ViewportFrac(fx, fy)   a fraction of the viewport's size
    World(location)        a world location projected through the viewport camera
    a callable             called with the Runner, returns any of the above
"""

import json
import math
import os
import traceback

import unreal

from .ue import CaptureError, Editor

DEFAULT_FPS = 30
# The editor window of every docs capture (IMAGES.md, "Captures from the editor"), at application scale 1.0.
EDITOR_WINDOW = (1600, 900)
# Frames the editor gets after a storyboard starts, so the first capture does not show a half-built frame.
WARMUP_FRAMES = 10
# Tabs a storyboard opens in the main window's tab well and a failed one may leave there: closed when a storyboard starts.
STRAY_TAB_IDS = ("ProjectSettings",)
# Frames to wait for the level viewport to exist (the editor may still be starting under -ExecutePythonScript).
VIEWPORT_WAIT_FRAMES = 600
# Frames a click holds its button, as a hand does.
CLICK_HOLD_FRAMES = 3
# Frames a drag rests after the press and before the release, so the editor sees a still pointer at both ends.
DRAG_REST_FRAMES = 3
# Frames a window resize gets to settle before its size is checked.
WINDOW_SETTLE_FRAMES = 5
# Frames a dialog gets to open and draw after the click that opens it.
DIALOG_OPEN_FRAMES = 10
# The button mask bits of Editor.pointer_state().
BUTTON_BITS = {"left": 1, "right": 2, "middle": 4}
# Frames the viewport draws after its gizmo is shown or hidden, so a capture sees the change.
GIZMO_FRAMES = 2
# Frames a capture waits for the editor's shader and asset compilation (a first run on a host compiles the schematic's
# materials for minutes).
COMPILE_WAIT_FRAMES = 18000
# Frames the viewport draws after compilation ends, so the compiled materials are on screen.
COMPILED_DRAW_FRAMES = 2

_active = None  # The running storyboard; the callback handle lives as long as it does.


# -- positions --------------------------------------------------------------------------------------------------------

class Viewport:
    def __init__(self, x, y):
        self.x, self.y = x, y

    def resolve(self, runner):
        vx, vy, _, _ = runner.ed.viewport_rect()
        return (vx + self.x, vy + self.y)


class ViewportFrac:
    def __init__(self, fx, fy):
        self.fx, self.fy = fx, fy

    def resolve(self, runner):
        vx, vy, vw, vh = runner.ed.viewport_rect()
        return (vx + self.fx * vw, vy + self.fy * vh)


class World:
    def __init__(self, location):
        self.location = location

    def resolve(self, runner):
        pixel = runner.ed.world_to_window(self.location)
        if pixel is None:
            raise CaptureError(f"world location {self.location} is behind the viewport camera")
        return pixel


class Text:
    """The centre of the index-th text on screen that reads exactly `text` (a tile's or a button's label), inside the
    docked tab labelled `tab`, or anywhere in the main window."""
    def __init__(self, text, tab="", index=0):
        self.text, self.tab, self.index = text, tab, index

    def resolve(self, runner):
        rect = runner.ed.find_text(self.text, self.tab, self.index)
        if rect is None:
            raise CaptureError(f"no text {self.text!r} on screen" + (f" in tab {self.tab!r}" if self.tab else ""))
        x, y, w, h = rect
        return (x + w / 2.0, y + h / 2.0)


def resolve(at, runner):
    if callable(at) and not hasattr(at, "resolve"):
        at = at(runner)
    if hasattr(at, "resolve"):
        return at.resolve(runner)
    x, y = at
    return (float(x), float(y))


# -- easing -----------------------------------------------------------------------------------------------------------

EASINGS = {
    "linear": lambda t: t,
    "in_out": lambda t: t * t * (3.0 - 2.0 * t),
    "out": lambda t: 1.0 - (1.0 - t) * (1.0 - t),
    "in": lambda t: t * t,
}


def _path_point(start, end, t, ease, arc):
    """A point of an eased path; arc bows it sideways by that many pixels at its middle, as a hand's path bows."""
    k = EASINGS[ease](t)
    x = start[0] + (end[0] - start[0]) * k
    y = start[1] + (end[1] - start[1]) * k
    if arc:
        dx, dy = end[0] - start[0], end[1] - start[1]
        length = math.hypot(dx, dy)
        if length > 0.0:
            bow = arc * math.sin(math.pi * k)
            x += -dy / length * bow
            y += dx / length * bow
    return (x, y)


# -- steps ------------------------------------------------------------------------------------------------------------
# A step is a function of the Runner that returns a generator; each `yield` ends the step's work for one frame.

def wait(frames):
    def step(rn):
        for _ in range(frames):
            yield
    return step


def call(fn, *args, **kwargs):
    """Calls a scene function once (spawn, select, load a level...)."""
    def step(rn):
        fn(*args, **kwargs)
        return
        yield
    return step


def check(predicate, message):
    """Stops the storyboard with CaptureError when predicate() is false."""
    def step(rn):
        if not predicate():
            raise CaptureError(message)
        return
        yield
    return step


def when(predicate, inner):
    """Runs the inner step only when predicate() is true as this step starts."""
    def step(rn):
        if predicate():
            yield from inner(rn)
    return step


def log(message):
    def step(rn):
        unreal.log(f"[docs_capture] {message}")
        return
        yield
    return step


def window(width=EDITOR_WINDOW[0], height=EDITOR_WINDOW[1]):
    """Gives the main window an exact outer size in physical pixels (the docs' size by default); fails when the screen
    cannot hold it."""
    def step(rn):
        rn.ed.set_window_size(width, height)
        for _ in range(WINDOW_SETTLE_FRAMES):
            yield
        actual = rn.ed.window_size()
        if actual != (width, height):
            raise CaptureError(f"window is {actual}, asked {(width, height)}: pick a size the screen holds")
    return step


def camera(location, rotation=None, settle=2):
    """Sets the level viewport's camera: location (x, y, z), rotation (pitch, yaw, roll) or unreal types; or
    camera(fn) with a function returning (location, rotation) when the step starts (a camera framing a scene)."""
    def step(rn):
        if callable(location):
            where, how = location()
        else:
            where, how = location, rotation
        rn.ed.set_camera(where, how)
        for _ in range(settle):
            yield
    return step


def mode(mode_id, settle=10):
    """Activates an editor mode by its id."""
    def step(rn):
        rn.ed.activate_mode(mode_id)
        for _ in range(settle):
            yield
    return step


def leave_mode(mode_id, settle=5):
    """Leaves an editor mode if it is active."""
    def step(rn):
        rn.ed.deactivate_mode(mode_id)
        for _ in range(settle):
            yield
    return step


def compiled():
    """Waits until the editor compiles no asset (shaders above all: until then a material draws as the grey default
    one); fails after COMPILE_WAIT_FRAMES. still() and record() wait for it themselves."""
    def step(rn):
        yield from _wait_compiled(rn)
    return step


def _wait_compiled(rn):
    dialog = rn.ed.modal_window()
    if dialog is not None:
        # The dialog's loop runs only Slate: the editor compiles nothing until it closes, and the level viewport under it
        # stays as it was drawn when it opened.
        unreal.log(f"[docs_capture] dialog '{dialog}' open: no wait for the editor's compilation")
        return
    for waited in range(COMPILE_WAIT_FRAMES):
        if rn.ed.compiling_assets() == 0:
            if waited:
                unreal.log(f"[docs_capture] waited {waited} frames for the editor's compilation")
                for _ in range(COMPILED_DRAW_FRAMES):
                    yield
            return
        yield
    raise CaptureError(f"the editor still compiles {rn.ed.compiling_assets()} assets after {COMPILE_WAIT_FRAMES} frames")


def open_tab(tab_id):
    """Opens a docked tab by its id, as the Window menu does (or brings it to front): "LevelEditorSceneOutliner",
    "LevelEditorSelectionDetails", "ProjectSettings", "OutputLog" ... Logs the tab's label."""
    def step(rn):
        unreal.log(f"[docs_capture] open_tab {tab_id}: '{rn.ed.open_tab(tab_id)}'")
        for _ in range(WINDOW_SETTLE_FRAMES):
            yield
    return step


def close_tabs(*labels):
    """Closes each docked tab with one of these labels that is open (Content Browser, Output Log...), so the viewport
    takes the room; a tab already closed is left as it is."""
    def step(rn):
        # A tab behind another in its stack comes to the front when that one closes: look again after each close.
        for _ in range(len(labels)):
            visible = rn.ed.visible_tabs()
            open_ones = [label for label in labels if label in visible]
            if not open_ones:
                break
            rn.ed.close_tab(open_ones[0])
            yield
        for _ in range(WINDOW_SETTLE_FRAMES):
            yield
        still_open = [label for label in labels if label in rn.ed.visible_tabs()]
        if still_open:
            raise CaptureError(f"tabs still open after closing: {still_open}")
    return step


def only_main_window():
    """Fails while another editor window is open (a floating tab such as the Message Log an editor opens at start for
    its load errors, a dialog): one over the main window takes the storyboard's clicks, as it would a person's."""
    def step(rn):
        others = rn.ed.other_windows()
        if others:
            raise CaptureError("other editor windows are open; close them (close_tabs) first: " + "; ".join(others))
        return
        yield
    return step


def text_visible(text, tab=""):
    """A predicate for check() / when(): the text is on screen (in the tab)."""
    def predicate():
        return _active is not None and _active.ed.find_text(text, tab) is not None
    return predicate


def focus_viewport():
    def step(rn):
        rn.ed.focus_viewport()
        return
        yield
    return step


def jump(to):
    """Puts the pointer at a position in one move."""
    def step(rn):
        rn.pointer_to(resolve(to, rn))
        yield
    return step


def move(to, frames=24, ease="in_out", arc=0.0):
    """Moves the pointer along an eased path, one injected move per frame."""
    def step(rn):
        end = resolve(to, rn)
        yield from rn.glide(end, frames, ease, arc)
    return step


def press(button="left", at=None):
    def step(rn):
        position = resolve(at, rn) if at is not None else rn.require_pointer()
        rn.button(position, button, True)
        yield
    return step


def release(button="left", at=None):
    def step(rn):
        position = resolve(at, rn) if at is not None else rn.require_pointer()
        rn.button(position, button, False)
        yield
    return step


def click(at=None, button="left", hold=CLICK_HOLD_FRAMES, frames=12, ease="in_out", opens_window=False):
    """Glides to the position (when given), presses, holds for `hold` frames, releases. `opens_window` for a click that
    opens a dialog (a modal window): the release is sent at the start of the next frame, so the dialog's own loop runs
    outside this step and the next steps play inside it (capture it, click its buttons; close it before the board ends)."""
    def step(rn):
        if at is not None:
            yield from rn.glide(resolve(at, rn), frames, ease, 0.0)
        position = rn.require_pointer()
        rn.button(position, button, True)
        for _ in range(hold):
            yield
        if opens_window:
            rn.queue_release(position, button)
            for _ in range(DIALOG_OPEN_FRAMES):
                yield
            if rn.ed.pointer_state()[2] & BUTTON_BITS[button]:
                raise CaptureError(f"the queued {button} release was not sent: see LogDocsCapture")
        else:
            rn.button(position, button, False)
        yield
    return step


def drag(frm, to, frames=30, button="left", ease="in_out", arc=0.0, approach_frames=12):
    """Glides to `frm`, presses, rests, glides to `to`, rests, releases. Both ends resolve when the step starts,
    before anything moves. Hold keys around it with key_down / key_up (Space for a MetaRoad snap, say)."""
    def step(rn):
        start, end = resolve(frm, rn), resolve(to, rn)
        yield from rn.glide(start, approach_frames, ease, 0.0)
        rn.button(start, button, True)
        for _ in range(DRAG_REST_FRAMES):
            yield
        yield from rn.glide(end, frames, ease, arc)
        for _ in range(DRAG_REST_FRAMES):
            yield
        rn.button(end, button, False)
        yield
    return step


def wheel(delta, at=None):
    def step(rn):
        position = resolve(at, rn) if at is not None else rn.require_pointer()
        rn.ed.wheel(position[0], position[1], delta)
        rn.pointer = position
        yield
    return step


def key_down(name):
    def step(rn):
        rn.ed.key(name, True)
        rn.keys.add(name)
        yield
    return step


def key_up(name):
    def step(rn):
        rn.ed.key(name, False)
        rn.keys.discard(name)
        yield
    return step


def tap(name, hold=2):
    def step(rn):
        rn.ed.key(name, True)
        rn.keys.add(name)
        for _ in range(hold):
            yield
        rn.ed.key(name, False)
        rn.keys.discard(name)
        yield
    return step


def type_text(text):
    def step(rn):
        rn.ed.type_text(text)
        yield
    return step


def describe(at):
    """Logs the widgets under a position, root to leaf: how to find a type name for still(..., WidgetAt)."""
    def step(rn):
        x, y = resolve(at, rn)
        unreal.log(f"[docs_capture] widgets at ({x:.0f}, {y:.0f}):\n{rn.ed.describe_widgets_at(x, y)}")
        return
        yield
    return step


class Tab:
    """still() target: the content of the visible docked tab with this label."""
    def __init__(self, label):
        self.label = label


class WidgetAt:
    """still() target: the leafmost widget of a Slate type under a position (see describe())."""
    def __init__(self, at, widget_type):
        self.at, self.widget_type = at, widget_type


class Window:
    """still() and record() target: the visible window of its own with exactly this title (a dialog, an asset
    editor)."""
    def __init__(self, title):
        self.title = title


def still(name, target="window", gizmo=False):
    """Saves one PNG and a sidecar JSON with the pointer: target "window" (the main window with the menus and windows
    over it), "viewport", Window(title), Tab(label) or WidgetAt(...). The viewport's transform gizmo is hidden for the
    still unless `gizmo`."""
    def step(rn):
        yield from _wait_compiled(rn)
        yield from _decorations_off(rn)
        hide = not gizmo and rn.ed.gizmo_visible()
        if hide:
            rn.ed.set_gizmo_visible(False)
            for _ in range(GIZMO_FRAMES):
                yield
        rn.save_still(name, target)
        if hide:
            rn.ed.set_gizmo_visible(True)
    return step


def selection_outline(on):
    """Off: the orange lane borders MetaRoad draws round a selected road go, for a picture of a result (the Preview
    builds meshes of the selected actors only). They are the plugin's drawing of the selection, which only the
    viewport's Game View (the editor's G key) leaves out: off turns Game View on -- only what a game draws, so no
    gizmo and no schematic either -- and the engine's outline round the selected meshes off; on gives both back. On
    again when the storyboard ends."""
    def step(rn):
        rn.ed.set_game_view(not on)
        rn.ed.set_engine_selection_outline(on)
        for _ in range(GIZMO_FRAMES):
            yield
    return step


def gizmo(visible):
    """Shows or hides the viewport's transform gizmo from here on (shown again when the storyboard ends)."""
    def step(rn):
        rn.ed.set_gizmo_visible(visible)
        for _ in range(GIZMO_FRAMES):
            yield
    return step


def describe_hit(at):
    """Logs the viewport's hit proxy under a position (a gizmo arrow names its axis) and the gizmo's current axis."""
    def step(rn):
        x, y = resolve(at, rn)
        unreal.log(f"[docs_capture] hit at ({x:.0f}, {y:.0f}): {rn.ed.describe_hit_proxy_at(x, y)}")
        return
        yield
    return step


def record(name, target="window", fps=DEFAULT_FPS):
    """Starts capturing a frame on every tick into <out_dir>/<name>/ (target "window", "viewport" or Window(title)),
    once the editor compiles nothing. A Window's frames are the main window's, with the windows and menus over it, cut
    to the window by the `dialog` crop: the window must lie inside the main window (reshape_titled_window puts it at
    the main window's corner), so its menus are in the frames as a person sees them."""
    def step(rn):
        yield from _wait_compiled(rn)
        yield from _decorations_off(rn)
        rn.start_recording(name, target, fps)
    return step


def _decorations_off(rn):
    """The ground grid and the axis triad off again right before a still or a recording: the warmup's switch alone left
    the grid in some runs' pictures. The switch keeps the values it puts back at the end from its first call, so it
    can be repeated."""
    rn.ed.set_viewport_decorations(False)
    for _ in range(GIZMO_FRAMES):
        yield


def stop():
    """Ends the recording and writes its frames.json."""
    def step(rn):
        rn.stop_recording()
        return
        yield
    return step


# -- deliverables -----------------------------------------------------------------------------------------------------
# What a storyboard hands to the docs: each names a recording or a still of the run, the file under docs/source it
# becomes, and its crop. The runner writes them to <out_dir>/_deliver.json when the storyboard succeeds; the launcher
# (capture.py) encodes them by the standard of IMAGES.md with encode.py.

def video(recording, file, crop="panel+viewport"):
    return {"kind": "video", "source": recording, "file": file, "crop": crop}


def picture(still_name, file, crop="panel+viewport", pointer=False, callouts=True):
    """A still: no pointer is drawn unless `pointer` (a picture of a gesture under way, its button held); its shot's
    callouts are drawn unless `callouts` is False."""
    item = {"kind": "still", "source": still_name, "file": file, "crop": crop, "pointer": pointer}
    if callouts is False:
        item["callouts"] = False
    return item


def side_by_side(stills, file, crop="viewport", pointer=False, callouts=True):
    """Stills cut by the same crop and set left to right in one picture of the standard width (a setting off, then on);
    the rest as picture()."""
    if len(stills) < 2:
        raise CaptureError(f"side_by_side({file!r}) needs two stills or more, got {list(stills)}")
    item = picture(stills[0], file, crop, pointer, callouts)
    del item["source"]
    return {**item, "kind": "side_by_side", "sources": list(stills)}


# -- the runner -------------------------------------------------------------------------------------------------------

class Runner:
    def __init__(self, steps, out_dir, name, on_finish=None, deliver=None):
        self.steps = list(steps)
        self.out_dir = os.path.abspath(out_dir)
        self.name = name
        self.on_finish = list(on_finish or [])
        self.deliver = list(deliver or [])
        self.ed = Editor()
        self.pointer = None          # Window pixel injected last.
        self.buttons = set()         # Buttons held now.
        self.keys = set()            # Keys held now.
        self._pressed_since = set()  # Buttons pressed since the last recorded frame (a click ripple starts there).
        self._released_since = set()
        self.recording = None
        self.tick_index = 0
        self.error = None
        self.finished = False
        self._step_index = -1
        self._current = None
        self._handle = None
        self._in_tick = False
        self._reentry_reported = False
        self._restores = set()

    # -- life cycle --

    def start(self):
        os.makedirs(self.out_dir, exist_ok=True)
        self.ed.begin()
        self.steps = [self._warmup()] + self.steps
        self._handle = unreal.register_slate_post_tick_callback(self._tick)
        unreal.log(f"[docs_capture] storyboard '{self.name}' started, output {self.out_dir}")

    def _warmup(self):
        def step(rn):
            for _ in range(VIEWPORT_WAIT_FRAMES):
                if rn.ed.sub.get_viewport_rect() is not None:
                    break
                yield
            else:
                raise CaptureError("no level viewport appeared")
            # One look for every capture: no ground grid and no axis triad, in Schematic, Preview and Game View alike.
            rn.ed.set_viewport_decorations(False)
            # A tab an earlier board left open in the main window's tab well (a failed board's Project Settings) would
            # show in a window picture: closed, in front of the level's tab or behind it.
            for tab_id in STRAY_TAB_IDS:
                if rn.ed.close_tab_by_id(tab_id):
                    unreal.log(f"[docs_capture] closed the tab {tab_id} an earlier board left open")
            for _ in range(WARMUP_FRAMES):
                yield
        return step

    def _tick(self, delta_seconds):
        if self.finished:
            return
        if self._in_tick:
            # A modal window opened inside a step's own call runs its loop there, and the loop ticks us again.
            if not self._reentry_reported:
                self._reentry_reported = True
                unreal.log_error(f"[docs_capture] storyboard '{self.name}': a window opened inside step "
                                 f"{self._step_index} holds the editor in its loop; open a dialog with "
                                 f"click(..., opens_window=True)")
            return
        self._in_tick = True
        try:
            self._tick_once()
        finally:
            self._in_tick = False

    def _tick_once(self):
        try:
            self.tick_index += 1
            if self.recording is not None:
                self._capture_frame()
            self._advance()
        except Exception as error:  # Report any failure and leave the editor usable.
            self.error = error
            unreal.log_error(f"[docs_capture] storyboard '{self.name}' failed at step {self._step_index}:\n"
                             f"{traceback.format_exc()}")
            if not self.finished:  # A failure inside _finish has already ended the session.
                try:  # What the window showed when the storyboard failed (an open dialog is all Slate draws).
                    dialog = self.ed.modal_window()
                    self.save_still("_failure", "window" if dialog is None else Window(dialog))
                except Exception:
                    unreal.log_error(f"[docs_capture] no failure still:\n{traceback.format_exc()}")
                self._finish()

    def _advance(self):
        while True:
            if self._current is None:
                self._step_index += 1
                if self._step_index >= len(self.steps):
                    self._finish()
                    return
                self._current = self.steps[self._step_index](self)
            try:
                next(self._current)
                return  # The step continues next frame.
            except StopIteration:
                self._current = None  # Instant end: the next step starts in this tick.

    def _finish(self):
        self.finished = True
        global _active
        try:
            dialog = self.ed.modal_window()
            if dialog is not None:
                # The next storyboard plays in the same editor and would start inside this dialog's loop.
                self.ed.close_modal_window()
                if self.error is None:
                    self.error = CaptureError(f"the storyboard ended with the dialog '{dialog}' open; close it in a step")
                    unreal.log_error(f"[docs_capture] storyboard '{self.name}': {self.error}")
            if self.recording is not None:
                self.stop_recording()
            if self.error is None and self.deliver:
                _write_json(os.path.join(self.out_dir, "_deliver.json"), self.deliver)
            for fn in self.on_finish:
                try:
                    fn()
                except Exception:
                    unreal.log_error(f"[docs_capture] on_finish failed:\n{traceback.format_exc()}")
        finally:
            self.ed.end()
            if self._handle is not None:
                unreal.unregister_slate_post_tick_callback(self._handle)
                self._handle = None
            _active = None
            self.ed.set_engine_selection_outline(True)
            verdict = "FAILED" if self.error else "done"
            unreal.log(f"[docs_capture] storyboard '{self.name}' {verdict} after {self.tick_index} ticks")

    # -- pointer helpers used by steps --

    def require_pointer(self):
        if self.pointer is None:
            raise CaptureError("the pointer has no position yet: jump() or move() first")
        return self.pointer

    def pointer_to(self, position):
        self.ed.move(position[0], position[1])
        self.pointer = position

    def glide(self, end, frames, ease, arc):
        """Moves to `end` over `frames` frames (one injected move per frame); a first move jumps there."""
        if self.pointer is None or frames <= 1:
            self.pointer_to(end)
            yield
            return
        start = self.pointer
        for i in range(1, frames + 1):
            self.pointer_to(_path_point(start, end, i / frames, ease, arc))
            yield

    def restore_at_end(self, key, restore):
        """Registers `restore` to run when the storyboard ends, once per key: the first change of a setting keeps the
        value the host had."""
        if key not in self._restores:
            self._restores.add(key)
            self.on_finish.append(restore)

    def queue_release(self, position, button):
        """A release sent at the start of the next frame (see click(opens_window=True))."""
        self.ed.queue_button(position[0], position[1], button, False)
        self.pointer = position
        self.buttons.discard(button)
        self._released_since.add(button)

    def button(self, position, button, down):
        self.ed.button(position[0], position[1], button, down)
        self.pointer = position
        if down:
            self.buttons.add(button)
            self._pressed_since.add(button)
        else:
            self.buttons.discard(button)
            self._released_since.add(button)

    # -- capture --

    def _target_origin(self, target):
        if target == "window":
            return (0.0, 0.0)
        if target == "viewport":
            vx, vy, _, _ = self.ed.viewport_rect()
            return (float(vx), float(vy))
        raise CaptureError(f"unknown frame target {target!r}: use 'window' or 'viewport'")

    def _pointer_record(self, origin):
        return {
            "pointer": None if self.pointer is None else [self.pointer[0] - origin[0], self.pointer[1] - origin[1]],
            "buttons": sorted(self.buttons),
            "keys": sorted(self.keys),
            "pressed": sorted(self._pressed_since),
            "released": sorted(self._released_since),
        }

    def _meta(self, target, origin):
        meta = {
            "storyboard": self.name,
            "target": target,
            "origin_in_window": list(origin),
            "window_size": list(self.ed.window_size()),
            "dpi_scale": self.ed.dpi_scale(),
        }
        meta["viewport_rect"] = list(self.ed.viewport_rect())
        # Where each visible docked tab's content is, in window pixels: encode.py crops a window capture by these
        # ("panel+viewport" is the union of a mode panel's tab and the viewport).
        meta["tab_rects"] = {label: list(self.ed.tab_rect(label)) for label in self.ed.visible_tabs()}
        return meta

    def save_still(self, name, target):
        path = os.path.join(self.out_dir, f"{name}.png")
        if isinstance(target, Window):
            x, y, w, h = self.ed.capture_titled_window(target.title, path)
            origin = (float(x), float(y))
            # A window of its own is a whole capture: its "window" crop is all of it.
            record = {"file": os.path.basename(path), **self._meta("window", origin), "window_title": target.title,
                      "window_rect": [x, y, w, h], **self._pointer_record(origin)}
            _write_json(os.path.join(self.out_dir, f"{name}.json"), record)
            return
        if isinstance(target, Tab):
            self.ed.capture_tab(target.label, path)
            origin, kind = None, f"tab:{target.label}"
        elif isinstance(target, WidgetAt):
            x, y = resolve(target.at, self)
            self.ed.capture_widget_at(x, y, target.widget_type, path)
            origin, kind = None, f"widget:{target.widget_type}"
        else:
            origin = self._target_origin(target)
            (self.ed.capture_window if target == "window" else self.ed.capture_viewport)(path)
            kind = target
        # A panel's pointer is not recorded: its origin in the window is not known here.
        record = {"file": os.path.basename(path), **self._meta(kind, origin or (0.0, 0.0))}
        if origin is not None:
            record.update(self._pointer_record(origin))
        _write_json(os.path.join(self.out_dir, f"{name}.json"), record)

    def start_recording(self, name, target, fps):
        if self.recording is not None:
            raise CaptureError(f"recording '{self.recording['name']}' is still on: stop() it first")
        folder = os.path.join(self.out_dir, name)
        os.makedirs(folder, exist_ok=True)
        if isinstance(target, Window):
            meta = self._window_recording_meta(target.title, folder)
            target, origin = "window", (0.0, 0.0)
        else:
            origin = self._target_origin(target)
            meta = self._meta(target, origin)
        self.recording = {"name": name, "folder": folder, "target": target, "origin": origin, "fps": fps,
                          "meta": meta, "frames": []}
        self._pressed_since.clear()
        self._released_since.clear()

    def _window_recording_meta(self, title, folder):
        """The metadata of a recording of a window of its own: the main window's, with the window's title and its
        rectangle (the crop). The window is taken alone once, into window.png, which also finds it by its title."""
        x, y, w, h = self.ed.capture_titled_window(title, os.path.join(folder, "window.png"))
        width, height = self.ed.window_size()
        if x < 0 or y < 0 or x + w > width or y + h > height:
            raise CaptureError(f"recording the window {title!r}: it stands at {(x, y, w, h)}, not inside the main window "
                               f"({width} x {height}), and a frame is the main window with the windows over it: put it "
                               f"inside first (reshape_titled_window)")
        return {**self._meta("window", (0.0, 0.0)), "window_title": title, "window_rect": [x, y, w, h]}

    def _capture_frame(self):
        rec = self.recording
        index = len(rec["frames"])
        file_name = f"frame_{index:05d}.png"
        path = os.path.join(rec["folder"], file_name)
        (self.ed.capture_viewport if rec["target"] == "viewport" else self.ed.capture_window)(path)
        rec["frames"].append({"file": file_name, "tick": self.tick_index, **self._pointer_record(rec["origin"])})
        self._pressed_since.clear()
        self._released_since.clear()

    def stop_recording(self):
        rec = self.recording
        if rec is None:
            raise CaptureError("stop() without record()")
        self.recording = None
        document = {**rec["meta"], "name": rec["name"], "fps": rec["fps"], "frames": rec["frames"]}
        _write_json(os.path.join(rec["folder"], "frames.json"), document)
        unreal.log(f"[docs_capture] recording '{rec['name']}': {len(rec['frames'])} frames in {rec['folder']}")


def _write_json(path, document):
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(document, handle, indent=1)


def default_out_dir(fallback):
    """DOCS_CAPTURE_OUT when set, else the fallback folder."""
    return os.environ.get("DOCS_CAPTURE_OUT") or fallback


def run(steps, out_dir, name, on_finish=None, deliver=None):
    """Starts a storyboard and returns its Runner; the editor's tick drives it from here on."""
    global _active
    if _active is not None and not _active.finished:
        raise CaptureError(f"storyboard '{_active.name}' is still running")
    runner = Runner(steps, out_dir, name, on_finish, deliver)
    _active = runner
    try:
        runner.start()
    except Exception:
        _active = None
        runner.ed.end()
        raise
    return runner
