# Connect Roads by Dragging

```{note}
**Meta Road** mode → **Edit** → **Spline**. Select a road on a MetaRoad actor, then click the spline point at one of its ends.
Only the **Spline** edit mode joins ends: in other edit modes the drag only moves the point.
```

Drag a road's end onto another road and let go: MetaRoad joins them. The target's colour and the drag hint say what
will be built before you let go.

```{video} /img/junctions/connect-drag-ends.mp4
:autoplay:
:loop:
:muted:
:playsinline:
```

## What you can drop an end on

| Drop it on | Hold | You get |
|---|---|---|
| Another road's end | -- | A joint: one road carries on as the other. |
| A lane arrow at a road end | -- | A joint where your road carries on from that lane. |
| A section boundary | -- | A joint at the boundary, such as a ramp onto the lane that begins there. |
| The side of a road | {kbd}`Space` | A slip road, a one-sided T, a T-junction or a crossing. |
| A built junction (inside its outline) | -- | The junction, built again with your road as one more arm. |

![The targets offered while a road end is dragged: a bar across another road's end, its lane arrows, a dimmed arrow, a section boundary's bar, a built junction's outline and the drag hint](/img/junctions/connect-drag-targets.png)

1. A road end: a bar across the road, with a disc where you aim.
2. Its lane arrows, pointing the way your road would run.
3. A dimmed arrow: no lane of your road can carry on from it.
4. A section boundary.
5. A built junction.
6. The drag hint.

### On the side of a road

Hold {kbd}`Space` while you drag: the roads themselves become the target. Where you let go across the road decides:

| Let go of the end | The hint says | You get |
|---|---|---|
| From the near edge to the middle of the near side's driving lanes | "Slip road", "One-sided T: sidewalks" or "One-sided T: two-way" | Only the near side is joined. |
| From there to past the far edge by your road's own width | "T-junction" | A T-junction across the whole road. |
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

On the near side, your road picks the shape:

- **Slip road:** a one-way road joins the outer driving lane; under 30° it always does.
- **One-sided T: sidewalks:** your road comes in at 30° or more, and it or the near side has a sidewalk or
  shoulder.
- **One-sided T: two-way:** your road drives both ways and comes in at 30° or more.

```{video} /img/junctions/connect-drag-slip.mp4
:autoplay:
:loop:
:muted:
:playsinline:
```

A slip road or a T-junction let go near a section boundary snaps onto it.

### How the screen answers

The target under the end takes the verdict's colour; the others stay white. With {kbd}`Space` held, the junction to
be built is outlined, its lanes drawn in that colour.

| Colour | Means |
|---|---|
| Green | It will be built. |
| Amber | It will be built; the status line says what to check: "2 lanes meet 3: the unpaired ones end here". |
| Red | Refused: letting go puts the road back. |

| The drag hint | Means |
|---|---|
| "Hold to join into another road: slip road, T-junction or crossing" | {kbd}`Space` is not held. |
| "T-junction: too close to the end of the road" | Refused, and why. |
| "Wheel: corners 6.3 m (round the pavement)" | Turn the mouse wheel to change the corners. |

## Steps

1. Select the road and open the **Spline** edit mode.
2. Click the spline point at the end to join.
3. Drag it with the move gizmo towards the other road.
4. To join a road's side, hold {kbd}`Space`.
5. Move until the target is green, or amber with a note you accept.
6. Let go of the mouse button, still holding {kbd}`Space` for a side. To cancel, press {kbd}`Esc` first.

## After you let go

- **A joint** is done. Your road's lanes take the widths of the lanes they meet.
- **A junction** is built at once, and the [Junction tool](/create-tools/JunctionTool.md) opens over it. Change it if
  you need to, then click **Accept**. **Cancel** takes the drag back, as if it had not been made.

One {kbd}`Ctrl+Z` undoes the whole drag.

## Options

**Project Settings → Plugins → MetaRoad Editor**, advanced options:

| Option | Default | What it does |
|---|---|---|
| **Link Snap Radius Pixels** | 20 | How near, in screen pixels, the end snaps onto a target or a section boundary. |
| **Link Body Target Key** | Space | The key you hold to land an end on the side of a road. |
| **Road Connections Max View Distance** | 30000 | Roads farther from the camera (cm) offer no target. |
| **Road Connection Max View Ortho Width** | 50000 | A wider orthographic view (cm) offers no road ends or arrows. |

## Taking roads apart

Dragging a joined end moves the joint; it does not free it. In the **Junction** edit mode, select the junction,
right-click its seam and choose **Disconnect this end** (**Disconnect All**: both ends of that road). **Dissolve**
removes the junction ([Edit a Junction](/editing/JunctionMode.md)).

## Traps

- **A road that is not on a MetaRoad actor** is no target and offers none. The viewport says
  "N roads not on MetaRoad actors -- not joined, not built": click **Convert**.
- **Lane widths at the joint** follow the road you drop on; that road keeps its own ([Width Mode](/editing/WidthMode.md)).

## See also

- [Junctions](/concepts/Junctions.md)
- [Junction Tool](/create-tools/JunctionTool.md)
- [Edit a Junction](/editing/JunctionMode.md)
- [Spline Mode](/editing/SplineMode.md)
- [Quick Start: Connect Roads](/getting-started/QuickStartConnect.md)
