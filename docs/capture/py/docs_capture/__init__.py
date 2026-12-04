"""Scripted documentation captures of the Unreal Editor.

Runs inside the editor's Python. `ue` wraps the DocsCapture plugin's editor subsystem, `runner` steps a storyboard
on the editor's tick and writes frames, stills and their pointer data.
"""

from . import ue
from . import runner

__all__ = ["ue", "runner"]
