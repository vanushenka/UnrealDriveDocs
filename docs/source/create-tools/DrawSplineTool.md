# Draw Spline Tool

```{note}
**Meta Road** mode → **Create** → **Spline**. The bar at the bottom of the viewport names the tool **Draw Spline**.
```

Draw a road point by point, with the lanes of a road profile, into a new or the selected MetaRoad actor. Its ends can
join other roads as you draw.

```{video} /img/roads/draw-spline-four-clicks.mp4
:autoplay:
:loop:
:muted:
:playsinline:
```

## Steps

1. Pick the lanes in **Draw Profile** (the tool's options in the mode panel).
2. Click in the viewport to place a point. Press and drag to place a point and pull its tangent.
3. Go on clicking. Each click is one undo step: {kbd}`Ctrl+Z` takes back the last click.
4. To join another road, put the first or last point on it (below).
5. Accept: click **Create New Actor** or **Add to Selected Actor** in the bar at the bottom of the viewport.
   **Cancel** drops the drawing.

A greyed button says why in its tooltip.

After Accept the new road is selected and **Spline** mode edits it. One {kbd}`Ctrl+Z` takes away the road and every
junction it built.

## Ending on another road

Put the first or last point on:

| Click on | Hold | At Accept you get |
|---|---|---|
| A lane arrow at a road end (last point) | -- | Your road carries on from that lane |
| The side of a road | {kbd}`Space` | A slip road, a one-sided T or a T-junction |
| A built junction, inside its outline | -- | The junction built again, with your road as one more arm |

Where your road crosses another, a round button with a plus appears. Click it to pick it (a tick): Accept cuts both
roads there and builds a crossing.

![A road being drawn: lane arrows at another road's end, a cross button where the drawn road crosses a road, and a built junction's outline](/img/roads/draw-spline-end-targets.png)

1. Lane arrows at a road end.
2. A cross button: a plus, a tick once picked.
3. A built junction's outline.

They are a dragged end's targets: [Connect Roads by Dragging](/junctions/ConnectByDragging.md). A link Accept would
refuse is said first in the tool's message line: "Accept will not link the road: ...".

## Starting from a lane

**Draw From Lane** draws a road that leaves a lane of another road: an exit, or a lane that splits off.

1. In **Spline** mode, select a road and hold {kbd}`Space`. White arrows mark the lanes in view that a road can start
   from.
2. Click an arrow. In **Junction** mode, right-click a lane end and choose **Start a road from this lane** instead.
3. Click the disc on a lane beside it to widen the new road up to that lane. Click it again to give one lane back.
4. Draw and finish as above.

```{video} /img/roads/draw-spline-from-lane.mp4
:autoplay:
:loop:
:muted:
:playsinline:
```

The new road leaves along the lane. Its lanes copy the zone, direction, width and attribute values there, but no
signal or other thing standing on a lane. A lane where traffic arrives is refused.

### Drawing inside a junction

A built junction's lane arrows where traffic goes into it start a road too. End the road on a lane arrow of the same
junction where traffic leaves it: the arm it came from, for a U-turn. Either button puts the road into the junction's
actor.

```{video} /img/roads/draw-spline-inside-junction.mp4
:autoplay:
:loop:
:muted:
:playsinline:
```

- A road of the junction already runs between those lanes: it takes your shape and becomes a kept road. The junction
  stays as it was.
- None does, for example a U-turn: your road becomes a movement of its own, and the junction becomes **Assembled**, kept
  as it stands ([Edit a Junction](/editing/JunctionMode.md#kept-as-it-stands)).
- Any other end is refused, with the reason, before Accept.

With **Spline**, a first and a last point clicked inside the outline of one built junction draw such a road too.

## Options

| Option | Default | What it does |
|---|---|---|
| **Draw Profile** | `2_Lanes+Borders` | The [road profile](/profiles/RoadProfile.md) the road takes its lanes from |
| **Loop** | off | Closes the road into a ring. Accept waits until the points make one |
| **Looped Road Zone** | none | The zone that fills the ring ([Closed-Loop Splines](/concepts/ClosedLoopSpline.md)) |
| **Click Offset** | 20 | Distance of each point from the surface clicked, along its normal, cm |
| **World Objects** | on | Points land on objects in the level |
| **Custom Plane** | off | Points land on a plane you place, shown as a grid |
| **Ground Planes** | on | Where nothing else is hit, points land on the plane through the origin |
| **Create Blueprint** | off | **Create New Actor** places an actor of **Blueprint To Create** |
| **Blueprint To Create** | none | A Blueprint whose parent class is MetaRoad |
| **Rerun Construction Script On Drag** | on | Reruns the Blueprint's construction script during a drag |

## Traps

- While {kbd}`Space` is held, lane arrows are hidden: a point lands on the side of the road, never on an arrow beside it.
- A crossing of a ring (a road drawn with **Loop**, a roundabout) and a road of another actor is refused until both are
  in one actor. The refusal names the road to move.

## See also

- [Spline Mode](/editing/SplineMode.md)
- [Connect Roads by Dragging](/junctions/ConnectByDragging.md)
- [Edit a Junction](/editing/JunctionMode.md)
- [Road Profile](/profiles/RoadProfile.md)
- [Actors and Grouping](/concepts/ActorsAndGrouping.md)
