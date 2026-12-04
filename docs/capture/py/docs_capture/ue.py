"""A raising wrapper over unreal.DocsCaptureSubsystem (the DocsCapture editor plugin).

Every position is in window pixels: physical pixels from the top-left corner of the level editor's main window.
The subsystem logs the reason of a failure to LogDocsCapture; this wrapper turns the failure into CaptureError.
"""

import unreal

BUTTONS = {
    "left": unreal.DocsCaptureButton.LEFT,
    "right": unreal.DocsCaptureButton.RIGHT,
    "middle": unreal.DocsCaptureButton.MIDDLE,
}


class CaptureError(RuntimeError):
    pass


def _check(ok, what):
    if not ok:
        raise CaptureError(f"{what} failed; the reason is in the Output Log under LogDocsCapture")


class Editor:
    """The level editor as a storyboard drives it."""

    def __init__(self):
        self.sub = unreal.get_editor_subsystem(unreal.DocsCaptureSubsystem)
        if self.sub is None:
            raise CaptureError("DocsCaptureSubsystem is missing: enable the DocsCapture plugin in the host project")

    # -- session --

    def begin(self):
        _check(self.sub.begin_session(), "begin_session")

    def end(self):
        self.sub.end_session()

    # -- geometry --

    def set_window_size(self, width, height):
        self.sub.set_window_size(int(width), int(height))

    def window_size(self):
        size = self.sub.get_window_size()
        return (size.x, size.y)

    def dpi_scale(self):
        return self.sub.get_window_dpi_scale()

    def viewport_rect(self):
        """(x, y, width, height) of the active level viewport in window pixels."""
        result = self.sub.get_viewport_rect()
        if result is None:
            raise CaptureError("get_viewport_rect failed: no active level viewport")
        top_left, size = result
        return (top_left.x, top_left.y, size.x, size.y)

    def world_to_window(self, location):
        """Window pixel of a world location through the viewport camera, or None when it is behind the camera."""
        result = self.sub.world_to_window_pixel(_vector(location))
        return None if result is None else (result.x, result.y)

    # -- input --

    def move(self, x, y):
        _check(self.sub.pointer_move(unreal.Vector2D(x, y)), f"pointer_move({x:.0f}, {y:.0f})")

    def button(self, x, y, button, down):
        _check(self.sub.pointer_button(unreal.Vector2D(x, y), BUTTONS[button], down),
               f"pointer_button({button}, {'down' if down else 'up'})")

    def queue_button(self, x, y, button, down):
        _check(self.sub.queue_button(unreal.Vector2D(x, y), BUTTONS[button], down),
               f"queue_button({button}, {'down' if down else 'up'})")

    def wheel(self, x, y, delta):
        _check(self.sub.pointer_wheel(unreal.Vector2D(x, y), float(delta)), "pointer_wheel")

    def key(self, name, down):
        _check(self.sub.key_event(name, down), f"key_event({name}, {'down' if down else 'up'})")

    def type_text(self, text):
        _check(self.sub.type_text(text), "type_text")

    def focus_viewport(self):
        _check(self.sub.focus_viewport(), "focus_viewport")

    def pointer_state(self):
        """(x, y, button_mask) as injected last: bit 0 left, bit 1 right, bit 2 middle."""
        position, mask = self.sub.get_pointer_state()
        return (position.x, position.y, mask)

    # -- capture --

    def capture_window(self, path):
        _check(self.sub.capture_window(path), f"capture_window({path})")

    def capture_viewport(self, path):
        _check(self.sub.capture_viewport(path), f"capture_viewport({path})")

    def capture_widget_at(self, x, y, widget_type, path):
        _check(self.sub.capture_widget_at(unreal.Vector2D(x, y), widget_type, path), f"capture_widget_at({widget_type})")

    def capture_tab(self, label, path):
        _check(self.sub.capture_tab(label, path), f"capture_tab({label})")

    def capture_titled_window(self, title, path):
        """Captures the visible window titled exactly `title`; returns its (x, y, width, height) in window pixels."""
        result = self.sub.capture_titled_window(title, path)
        if result is None:
            raise CaptureError(f"capture_titled_window({title!r}) failed; the visible windows are in the log under "
                               f"LogDocsCapture")
        top_left, size = result
        return (top_left.x, top_left.y, size.x, size.y)

    def modal_window(self):
        """The title of the dialog (modal window) open now, or None."""
        return self.sub.get_modal_window_title()

    def close_modal_window(self):
        _check(self.sub.close_modal_window(), "close_modal_window()")

    def describe_widgets_at(self, x, y):
        return self.sub.describe_widgets_at(unreal.Vector2D(x, y))

    def describe_hit_proxy_at(self, x, y):
        return self.sub.describe_hit_proxy_at(unreal.Vector2D(x, y))

    # -- widgets --

    def tab_rect(self, label):
        """(x, y, width, height) of a visible docked tab's content in window pixels."""
        result = self.sub.get_tab_rect(label)
        if result is None:
            raise CaptureError(f"get_tab_rect({label!r}) failed; the visible tabs are in the Output Log under LogDocsCapture")
        top_left, size = result
        return (top_left.x, top_left.y, size.x, size.y)

    def find_text(self, text, tab="", index=0):
        """(x, y, width, height) of the index-th text block on screen showing exactly `text`, inside a tab or anywhere;
        None when there is none."""
        result = self.sub.find_text(text, tab, index)
        if result is None:
            return None
        top_left, size = result
        return (top_left.x, top_left.y, size.x, size.y)

    def visible_tabs(self):
        return [label for label in self.sub.list_visible_tabs().split("\n") if label]

    def other_windows(self):
        return [line for line in self.sub.list_other_windows().split("\n") if line]

    def close_tab(self, label):
        _check(self.sub.close_tab(label), f"close_tab({label!r})")

    def open_tab(self, tab_id):
        """Opens a tab by its id; returns its label."""
        label = self.sub.open_tab(tab_id)
        if label is None:
            raise CaptureError(f"open_tab({tab_id!r}) failed; the cause is in the log under LogDocsCapture")
        return label

    # -- editor --

    def activate_mode(self, mode_id):
        _check(self.sub.activate_editor_mode(mode_id), f"activate_editor_mode({mode_id})")

    def set_game_view(self, on):
        _check(self.sub.set_game_view(on), f"set_game_view({on})")

    def close_tab_by_id(self, tab_id):
        """Closes the tab of this id, in front of its stack or behind another; True when there was one."""
        # A bool function with an out parameter gives Python the out value, or None where it returned false.
        was_open = self.sub.close_tab_by_id(tab_id)
        _check(was_open is not None, f"close_tab_by_id({tab_id})")
        return was_open

    def focus_in_blueprint_editor(self, graph_or_node):
        """Brings a Blueprint graph (unreal.EdGraph) to the front of its Blueprint's editor, as a double-click on it in
        My Blueprint does; given a node, centres the graph's view on it (the zoom kept) and selects it."""
        _check(self.sub.focus_in_blueprint_editor(graph_or_node), f"focus_in_blueprint_editor({graph_or_node.get_name()})")

    def reshape_titled_window(self, title, width, height):
        """An asset editor's window of its own given an outer size in physical pixels, at the main window's corner."""
        _check(self.sub.reshape_titled_window(title, unreal.IntPoint(int(width), int(height))),
               f"reshape_titled_window({title!r}, {width}, {height})")

    def set_viewport_decorations(self, shown):
        """The level viewport's ground grid and axis triad; the session puts back what they were when it ends."""
        _check(self.sub.set_viewport_decorations(shown), f"set_viewport_decorations({shown})")

    def set_engine_selection_outline(self, on):
        """The engine's outline round selected meshes: on is the editor's own setting (the console override 2 lets it
        through), off forces the show flag off in every viewport."""
        world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
        unreal.SystemLibrary.execute_console_command(world, f"ShowFlag.SelectionOutline {2 if on else 0}")

    def deactivate_mode(self, mode_id):
        _check(self.sub.deactivate_editor_mode(mode_id), f"deactivate_editor_mode({mode_id})")

    def compiling_assets(self):
        """Assets the editor still compiles (shaders, textures, meshes)."""
        return self.sub.get_compiling_asset_count()

    def set_gizmo_visible(self, visible):
        _check(self.sub.set_transform_gizmo_visible(visible), "set_transform_gizmo_visible")

    def gizmo_visible(self):
        return self.sub.is_transform_gizmo_visible()

    def set_camera(self, location, rotation):
        editor = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
        editor.set_level_viewport_camera_info(_vector(location), _rotator(rotation))


def _vector(value):
    return value if isinstance(value, unreal.Vector) else unreal.Vector(*value)


def _rotator(value):
    """A rotator from unreal.Rotator or (pitch, yaw, roll) in degrees."""
    if isinstance(value, unreal.Rotator):
        return value
    pitch, yaw, roll = value
    return unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw)
