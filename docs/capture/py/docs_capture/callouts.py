"""Callouts: numbered discs, and accent boxes round controls, drawn into a delivered still by encode.py.

A storyboard marks a still right after taking it:

    from docs_capture import callouts as co
    r.still("tools"),
    co.mark("tools",
            co.Callout(co.Around(r.Text("Create", tab=mr.PANEL_TAB), r.Text("Misc", tab=mr.PANEL_TAB)), box=True),
            r.Text("Find Junctions", tab=mr.PANEL_TAB)),

mark() is a step that takes no frame, so it runs in the same editor frame as the still before it: each control's place
is resolved then, in window pixels, and written to <still>.callouts.json beside the still. encode.py reads that file,
puts each disc beside its control, moves discs and boxes through the picture's crop and scale, draws them, and fails the
picture when one falls outside the crop. Every picture delivered from that still carries its callouts.

A control is named as any position of the runner is: r.Text(label, tab), r.Viewport, r.ViewportFrac, r.World, (x, y)
window pixels, or a function returning one. Some give a rectangle, which a box can be drawn round and a disc sits
beside: r.Text (the text block), r.Tab(label) (the docked tab's content), Rect(x, y, w, h) (window pixels) and
Around(...) (the rectangle round several of them). The rest give a point, which a disc sits beside.
"""

import json
import os

from . import runner as r
from .ue import CaptureError

# Where a disc sits against its control: beside the rectangle (or the point) on this side.
SIDES = ("left", "right", "above", "below")
# Window pixels between a control's rectangle and the box drawn round it.
BOX_PAD = 6.0
# The suffix of the file mark() writes beside <still>.png; encode.py reads it.
CALLOUTS_SUFFIX = ".callouts.json"
# Still targets whose pixels are window pixels moved by a known origin (a tab or widget still has no origin).
MARKABLE_TARGETS = ("window", "viewport")

_marked = set()  # (output folder, still) pairs marked in this editor session: a still is marked once.


class Rect:
    """A control's rectangle in window pixels, where no label or tab names it."""
    def __init__(self, x, y, width, height):
        self.x, self.y, self.width, self.height = x, y, width, height

    def __repr__(self):
        return f"Rect({self.x}, {self.y}, {self.width}, {self.height})"


class Around:
    """The rectangle round several controls (a row of buttons, say): each a rectangle or a point."""
    def __init__(self, *parts):
        if not parts:
            raise CaptureError("Around() needs at least one control")
        self.parts = parts

    def __repr__(self):
        return "Around(" + ", ".join(_describe(part) for part in self.parts) + ")"


class Callout:
    """One control marked on a still.

    at      the control (any position, or a control with a rectangle; see the module's text)
    side    where the disc sits: left of the control (the default), right, above or below
    offset  (dx, dy) window pixels from the control's centre to the disc's centre, instead of `side`
    box     draw the accent box round the control (it needs a rectangle)
    disc    draw the numbered disc; a callout with box=True, disc=False marks a control without a number
    pad     window pixels between the control and its box
    """
    def __init__(self, at, side="left", offset=None, box=False, disc=True, pad=BOX_PAD):
        if side not in SIDES:
            raise CaptureError(f"callout side {side!r}: one of {', '.join(SIDES)}")
        if offset is not None and len(offset) != 2:
            raise CaptureError(f"callout offset {offset!r}: (dx, dy) in window pixels")
        if not (box or disc):
            raise CaptureError("a callout with neither a disc nor a box draws nothing")
        self.at, self.side, self.box, self.disc, self.pad = at, side, box, disc, float(pad)
        self.offset = None if offset is None else [float(offset[0]), float(offset[1])]


def _describe(at):
    if isinstance(at, r.Text):
        return f"text {at.text!r}" + (f" in tab {at.tab!r}" if at.tab else "") + (f" #{at.index}" if at.index else "")
    if isinstance(at, r.Tab):
        return f"tab {at.label!r}"
    if isinstance(at, (Rect, Around)):
        return repr(at)
    if isinstance(at, r.Viewport):
        return f"viewport ({at.x}, {at.y})"
    if isinstance(at, r.ViewportFrac):
        return f"viewport fraction ({at.fx}, {at.fy})"
    if isinstance(at, r.World):
        return f"world {at.location}"
    if callable(at):
        return getattr(at, "__name__", "a position function")
    return f"window {tuple(at)}"


def _rect(at, rn):
    """The control's rectangle (x, y, w, h) in window pixels, or None for a control known only as a point."""
    if isinstance(at, Rect):
        return (float(at.x), float(at.y), float(at.width), float(at.height))
    if isinstance(at, r.Text):
        rect = rn.ed.find_text(at.text, at.tab, at.index)
        if rect is None:
            raise CaptureError(f"no text {at.text!r} on screen" + (f" in tab {at.tab!r}" if at.tab else ""))
        return tuple(float(v) for v in rect)
    if isinstance(at, r.Tab):
        return tuple(float(v) for v in rn.ed.tab_rect(at.label))
    if isinstance(at, Around):
        boxes = []
        for part in at.parts:
            rect = _rect(part, rn)
            if rect is None:
                x, y = r.resolve(part, rn)
                rect = (x, y, 0.0, 0.0)
            boxes.append(rect)
        left, top = min(b[0] for b in boxes), min(b[1] for b in boxes)
        right, bottom = max(b[0] + b[2] for b in boxes), max(b[1] + b[3] for b in boxes)
        return (left, top, right - left, bottom - top)
    return None


def _record(index, number, callout, rn):
    rect = _rect(callout.at, rn)
    if rect is None:
        if callout.box:
            raise CaptureError(f"callout {index} ({_describe(callout.at)}): a box needs a control with a rectangle "
                               f"(r.Text, r.Tab, co.Rect, co.Around), this one is a point")
        anchor = {"point": list(r.resolve(callout.at, rn))}
    else:
        anchor = {"rect": list(rect)}
    return {"number": number, **anchor, "side": callout.side, "offset": callout.offset, "box": callout.box,
            "pad": callout.pad, "what": _describe(callout.at)}


def mark(still, *items):
    """A step right after r.still(still): numbers the controls in the order given (a disc each; box-only callouts take
    no number) and records where they are. An item is a Callout or a bare control (a disc on its left)."""
    callouts = [item if isinstance(item, Callout) else Callout(item) for item in items]
    if not callouts:
        raise CaptureError(f"mark({still!r}) names no control")

    def step(rn):
        png = os.path.join(rn.out_dir, f"{still}.png")
        sidecar = os.path.join(rn.out_dir, f"{still}.json")
        if not (os.path.isfile(png) and os.path.isfile(sidecar)):
            raise CaptureError(f"mark({still!r}): there is no still {still!r} yet; put it right after r.still({still!r})")
        with open(sidecar, encoding="utf-8") as handle:
            target = json.load(handle).get("target")
        if target not in MARKABLE_TARGETS:
            raise CaptureError(f"mark({still!r}): a {target} still cannot carry callouts; take it as r.still({still!r}) "
                               f"(the window) and choose the crop in r.picture()")
        key = (rn.out_dir, still)
        if key in _marked:
            raise CaptureError(f"mark({still!r}) twice: give all of a still's callouts in one mark()")
        records, number = [], 0
        for index, callout in enumerate(callouts, start=1):
            if callout.disc:
                number += 1
            records.append(_record(index, number if callout.disc else None, callout, rn))
        document = {"still": still, "still_mtime_ns": os.stat(png).st_mtime_ns, "callouts": records}
        with open(os.path.join(rn.out_dir, still + CALLOUTS_SUFFIX), "w", encoding="utf-8") as handle:
            json.dump(document, handle, indent=1)
        _marked.add(key)
        return
        yield
    return step
