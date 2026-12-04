# Connect Roads by Dragging

```{note}
**Meta Road** mode → **Edit** → **Spline**. Only this edit mode joins ends; in the others the drag only moves the
point. Only roads on a MetaRoad actor join: [Roads on other actors](/concepts/ActorsAndGrouping.md#roads-on-other-actors).
```

Drag a road's end onto another road and let go: MetaRoad joins them. The target's color and the drag hint say what
will be built before you let go.

```{video} /img/junctions/connect-drag-ends.mp4
:autoplay:
:loop:
:muted:
:playsinline:
```

## What you can drop an end on

| Drop it on | You get |
|---|---|
| Another road's end | A joint: one road carries on as the other. |
| A lane arrow at a road end | A joint where your road carries on from that lane. |
| A section boundary | A joint at the boundary, such as a ramp onto the lane that begins there. |
| The side of a road, {kbd}`Space` held | A slip road, a one-sided T, a T-junction or a crossing. |
| A built junction (inside its outline) | The junction, built again with your road as one more arm. |

![The targets offered while a road end is dragged: road ends, lane arrows, a section boundary and a built junction](/img/junctions/connect-drag-targets.png)

1. A road end: a bar across the road, with a disc where you aim.
2. Its lane arrows, pointing the way your road would run.
3. A dimmed arrow: no lane of your road can carry on from it.
4. A section boundary.
5. A built junction.
6. The drag hint.

### On the side of a road

With {kbd}`Space` held, where you let go across the road decides:

| Let go of the end | The hint says | You get |
|---|---|---|
| From the near edge to the middle of the near side's driving lanes | A slip road or a one-sided T ([below](#on-the-near-side)) | Only the near side is joined. |
| Up to your road's own width beyond the far edge | "T-junction" | A T-junction across the whole road. |
| Further across | "Crossing" | Both roads cut and joined by one crossing. |

```{video} /img/junctions/connect-drag-t.mp4
:autoplay:
:loop:
:muted:
:playsinline:
```

```{video} /img/junctions/connect-drag-crossing.mp4
:autoplay:
:loop:
:muted:
:playsinline:
```

(on-the-near-side)=

On the near side, your road picks the shape.

| The hint says | Your road |
|---|---|
| "Slip road" | Is one-way, and comes in under 30° or has no sidewalk or shoulder on it or on the near side. It joins the outer driving lane. |
| "One-sided T: sidewalks" | Comes in at 30° or more, and it or the near side has a sidewalk or shoulder. |
| "One-sided T: two-way" | Drives both ways, at any angle, unless the row above applies. |

```{video} /img/junctions/connect-drag-slip.mp4
:autoplay:
:loop:
:muted:
:playsinline:
```

A slip road or a T-junction dropped near a section boundary snaps onto it.

### How the screen answers

The target under the end turns green, amber or red; the others stay white. With {kbd}`Space` held, the outline and
lanes of the junction to be built take the same color.

| Color | Means |
|---|---|
| Green | It will be built. |
| Amber | It will be built; the status line says what to check: "2 lanes meet 3: the unpaired ones end here". |
| Red | Refused: letting go puts the road back. The drag hint says why: "T-junction: too close to the end of the road". |

| The drag hint | Means |
|---|---|
| "Hold to join into another road: slip road, T-junction or crossing" | {kbd}`Space` is not held. |
| "Wheel: corners 6.3 m (round the pavement)" | The mouse wheel changes the [corners](#corners-by-the-mouse-wheel). |

### Corners by the mouse wheel

With {kbd}`Space` held, the mouse wheel changes the corners of the junction to be built by 50 cm a notch. The choice
is kept for every junction you make next, in the [Junction tool](/create-tools/JunctionTool.md#corners) too. A choice in the tool's panel applies to that junction only.

## Steps

1. Select the road and click the spline point at the end to join.
2. Drag it with the move gizmo toward the other road. For a road's side, hold {kbd}`Space` until you let go.
3. Move until the target is green, or amber with a note you accept.
4. Let go of the mouse button. To cancel instead, press {kbd}`Esc` before you let go.

## After you let go

- **A joint** is done. Your road's lanes take the widths of the lanes they meet; that road keeps its own
  ([Width Mode](/editing/WidthMode.md)).
- **A junction** is built at once, and the [Junction tool](/create-tools/JunctionTool.md) opens on it.
  **Accept** keeps it; **Cancel** takes the drag back.

One {kbd}`Ctrl+Z` undoes the whole drag.

## Options

**Project Settings → Plugins → MetaRoad Editor**, advanced options:

| Option | Default | What it does |
|---|---|---|
| **Link Snap Radius Pixels** | 20 | How near, in screen pixels, an end snaps onto a target. |
| **Link Body Target Key** | Space | The key you hold to drop an end on a road's side. |
| **Road Connections Max View Distance** | 30000 (cm) | Roads farther from the camera offer no target. |
| **Road Connection Max View Ortho Width** | 50000 (cm) | A wider orthographic view offers no road ends or arrows. |

## Taking roads apart

Dragging a joined end moves the joint; it does not free it. To free it, right-click its seam in
[Junction mode](/editing/JunctionMode.md): **Disconnect this end** (**Disconnect All**: both ends of that road), or
**Dissolve** the junction.

## See also

- [Junctions](/concepts/Junctions.md)
- [Junction Tool](/create-tools/JunctionTool.md)
- [Edit a Junction](/editing/JunctionMode.md)
- [Spline Mode](/editing/SplineMode.md)
- [Quick Start: Connect Roads](/getting-started/QuickStartConnect.md)
