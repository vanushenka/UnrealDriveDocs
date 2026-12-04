"""Steps the Profiles storyboards share: a shipped profile opened in its asset editor, a window of its own, found by its
title, taken alone (the `dialog` crop) and closed again unsaved; the Content Browser opened and its right-click menu.

An asset editor's window takes the asset's own title, known once it is open: AssetEditor.window is the still's target,
its title filled by the open step. Nothing is saved: an editor is closed through the asset editor subsystem, which asks
nothing of an asset it did not change.
"""

import json
import os
import re

import unreal

from docs_capture import metaroad as mr
from docs_capture import runner as r
from docs_capture import scenes
from docs_capture.ue import CaptureError

PROFILES = "/MetaRoad/MetaRoad/Profiles"
OPEN_FRAMES = 60          # an asset editor builds its tabs and its preview viewport
CLOSE_FRAMES = 10
MENU_FRAMES = 15
CONTENT_BROWSER_TAB = "ContentBrowserTab1"
CONTENT_BROWSER_LABEL = "Content Browser"
# A tab an earlier board on the host left open beside the level's (the host's layout persists): closed for a window still.
STRAY_TABS = ("Project Settings",)
# An empty spot of the Content Browser's asset view: right of its folder tree, below its toolbar, left enough that the
# menu and its submenu open inside the window (fractions of the tab).
EMPTY_SPOT = (0.45, 0.6)
_TITLE = re.compile(r"^'(.*)' at \(")
_WIDGET_LINE = re.compile(r"^\d+ (\S+) tag=\S* rect=\(([-\d.]+), ([-\d.]+), ([-\d.]+) x ([-\d.]+)\)")


def window_titles(rn):
    """The titles of the normal windows standing beside the main one."""
    return [m.group(1) for m in (_TITLE.match(line) for line in rn.ed.other_windows()) if m]


def _subsystem():
    return unreal.get_editor_subsystem(unreal.AssetEditorSubsystem)


class AssetEditor:
    """A shipped profile's asset editor: open() and close() are steps, `window` the target of its still."""

    def __init__(self, path):
        self.path = path
        self.window = r.Window(None)

    def asset(self):
        found = unreal.load_asset(self.path)
        if found is None:
            raise CaptureError(f"no asset {self.path}")
        return found

    def open(self):
        """The editor opened as a double-click opens it; its window found as the one window that was not there."""
        def step(rn):
            before = set(window_titles(rn))
            asset = self.asset()
            # Closed again however the board ends: an editor left open holds a Details tab the next board's mode
            # entry cannot close.
            rn.restore_at_end(f"close {self.path}", lambda: _subsystem().close_all_editors_for_asset(asset))
            if not _subsystem().open_editor_for_assets([asset]):
                raise CaptureError(f"no editor opened for {self.path}")
            for _ in range(OPEN_FRAMES):
                yield
            new = [title for title in window_titles(rn) if title not in before]
            unreal.log(f"[docs_capture] windows after opening {self.path}: {rn.ed.other_windows()}")
            if len(new) != 1:
                raise CaptureError(f"opening {self.path} made {len(new)} new windows: {rn.ed.other_windows()}")
            self.window.title = new[0]
        return step

    def close(self):
        def step(rn):
            _subsystem().close_all_editors_for_asset(self.asset())
            for _ in range(CLOSE_FRAMES):
                yield
            if self.window.title in window_titles(rn):
                raise CaptureError(f"the editor of {self.path} did not close")
        return step

    def rect(self, rn, still):
        """(x, y, w, h) of the editor's window in window pixels, as its still recorded it."""
        with open(os.path.join(rn.out_dir, still + ".json"), encoding="utf-8") as handle:
            return json.load(handle)["window_rect"]


def editor_still(editor, still):
    """The editor's window alone, the pointer away from it."""
    return [r.jump((0, 0)), r.wait(5), r.still(still, editor.window)]


def widget_at(rn, x, y, widget_type):
    """(x, y, w, h) of the first widget of a Slate type under a window pixel."""
    for line in rn.ed.describe_widgets_at(x, y).splitlines():
        found = _WIDGET_LINE.match(line.strip())
        if found and found.group(1) == widget_type:
            return tuple(float(v) for v in found.groups()[1:])
    raise CaptureError(f"no {widget_type} at ({x:.0f}, {y:.0f})")


def header_corner(label, below_px=0.0):
    """A position for co.Around(): the top left of a Details category header's text, `below_px` lower. Its text
    spans the whole row, so the header's own rectangle would widen a frame to the window; and a frame's pad above a
    first header would take in the search bar."""
    def position(rn):
        rect = rn.ed.find_text(label, "")
        if rect is None:
            raise CaptureError(f"no header {label!r} on screen")
        return (rect[0], rect[1] + below_px)
    return position


# A frame's top edge from a first header's text: the frame's pad less this, so it stops below the search bar.
FIRST_HEADER_INSET_PX = 14.0


# -- the Content Browser ---------------------------------------------------------------------------------------------------

def _content_browser_rect(rn):
    labels = [label for label in rn.ed.visible_tabs() if label.startswith(CONTENT_BROWSER_LABEL)]
    if len(labels) != 1:
        raise CaptureError(f"{len(labels)} Content Browser tabs visible: {rn.ed.visible_tabs()}")
    return rn.ed.tab_rect(labels[0])


def close_stray_tabs():
    def step(rn):
        unreal.log(f"[docs_capture] tabs before closing the stray ones: {rn.ed.visible_tabs()}")
        for label in STRAY_TABS:
            if label in rn.ed.visible_tabs():
                rn.ed.close_tab(label)
        for _ in range(CLOSE_FRAMES):
            yield
    return step


def open_content_browser():
    """An empty level (nothing of an earlier board behind the menu), the Content Browser docked again (the boards close
    it), its path logged."""
    def log_path():
        unreal.log(f"[docs_capture] the Content Browser shows "
                   f"{unreal.EditorUtilityLibrary.get_current_content_browser_path()}")
    return [r.call(scenes.new_stage), *mr.enter(), *mr.open_spline_mode(), close_stray_tabs(),
            r.open_tab(CONTENT_BROWSER_TAB), r.wait(20), r.call(log_path)]


def empty_spot(rn):
    x, y, w, h = _content_browser_rect(rn)
    return (x + w * EMPTY_SPOT[0], y + h * EMPTY_SPOT[1])


def into_submenu(category, entry):
    """A position in the open submenu level with its category: the pointer goes across before it goes down, so it
    never rests on a neighbouring category."""
    def position(rn):
        x, _ = r.resolve(r.Text(entry), rn)
        _, y = r.resolve(r.Text(category), rn)
        return (x, y)
    return position


def open_meta_road_menu(category):
    """A right-click on an empty spot of the Content Browser, the pointer resting on the menu's category: its submenu
    opens."""
    return [
        r.click(empty_spot, button="right"),
        r.wait(MENU_FRAMES),
        r.move(r.Text(category), frames=10),
        r.wait(MENU_FRAMES),
    ]


# -- a board of one asset editor -----------------------------------------------------------------------------------------

EDITOR_STILL = "editor"


def editor_steps(path, file, in_editor=None, callouts=None, frame=None, frame_size=None):
    """The steps and the picture of one shipped profile's editor: open it, `in_editor(editor)` steps (expand, click),
    its window alone as a still with `callouts(editor)` marked on it, close it. Delivered with the `dialog` crop, or,
    where the subject is a part of the large window, cut to `frame(editor)` (a place: a control or co.Around(first row,
    last row)), grown to `frame_size` (window pixels) to keep the rows' values in."""
    from docs_capture import callouts as co
    editor = AssetEditor(path)
    steps = [editor.open(), *(in_editor(editor) if in_editor else []), *editor_still(editor, EDITOR_STILL)]
    if frame:
        steps.append(co.frame(EDITOR_STILL, frame(editor), min_size=frame_size))
    if callouts:
        steps.append(co.mark(EDITOR_STILL, *callouts(editor)))
    steps.append(editor.close())
    crop = "frame" if frame else "dialog"
    return steps, r.picture(EDITOR_STILL, file, crop=crop)


def editor_board(name, out_dir, path, file, **options):
    """The board of one shipped profile's editor (editor_steps)."""
    steps, picture = editor_steps(path, file, **options)
    r.run([r.window(), *mr.enter(), *steps], out_dir=out_dir, name=name, deliver=[picture])


# -- a new profile's editor --------------------------------------------------------------------------------------------

# Where a new asset is made, in memory only: a board never saves it. Not /Temp: a read-only root, where the asset
# tools refuse to make an asset, with a message box.
NEW_ASSET_DIR = "/Game/DocsCapture"


def new_asset(name, asset_class, factory):
    """A step: a new asset of `asset_class` made by `factory` at NEW_ASSET_DIR/name, as the Content Browser's add menu
    makes one, never saved; and the object path an AssetEditor opens."""
    path = f"{NEW_ASSET_DIR}/{name}"
    def step(rn):
        if unreal.EditorAssetLibrary.does_asset_exist(path):
            raise CaptureError(f"{path} exists already: one board a session makes it")
        made = unreal.AssetToolsHelpers.get_asset_tools().create_asset(name, NEW_ASSET_DIR, asset_class, factory)
        if made is None:
            raise CaptureError(f"no {asset_class} made at {path}")
        unreal.log(f"[docs_capture] made {made.get_path_name()}")
        return
        yield
    return step, f"{path}.{name}"


def place_window(editor, width, height):
    """A step: the editor's window put at the main window's corner at `width` x `height`, inside the main window, so a
    recording of it (r.record(name, editor.window)) holds its menus. The size an asset editor's window opens at is the
    editor's (its layout keeps the last one), so it differs from host to host: the board sets it."""
    def step(rn):
        rn.ed.reshape_titled_window(editor.window.title, width, height)
        for _ in range(OPEN_FRAMES):
            yield
    return step
