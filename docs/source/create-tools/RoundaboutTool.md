# Roundabout Tool {{pro}}

```{note}
**Meta Road** mode → **Create** → **Roundabout**. Pro only. The bar at the bottom of the viewport names the tool
**Draw Roundabout**.
```

Draw a ring road by its centre and radius, in one drag. The ring is an ordinary closed road: you edit it, add lanes and
join roads to it like any other road.

```{video} /img/roads/roundabout-drag.mp4
:autoplay:
:loop:
:muted:
:playsinline:
```

## Steps

1. Press at the centre of the ring.
2. Drag outward. The ring follows the mouse, its radius shown beside the centre; the ring's first point stands toward
   the mouse.
3. Release. Set **Radius**, **Num Points**, **Rotation** and the rest in the tool's options: the ring updates at once.
   To start again, press at a new centre.
4. Accept: click **Create New Actor** or **Add to Selected Actor** in the bar at the bottom of the viewport.
   **Cancel** drops the ring.

A greyed button says why in its tooltip, after "Not now:". After Accept the ring's actor is selected; one {kbd}`Ctrl+Z`
takes the ring away.

## Joining roads to the ring

Drag a road's end onto the side of the ring with {kbd}`Space` held, or draw a road with the
[Draw Spline Tool](/create-tools/DrawSplineTool.md#ending-on-another-road) and end it there. It lands as a slip road, a
one-sided T or a T-junction, as on any road: [Connect Roads by Dragging](/junctions/ConnectByDragging.md).

## Options

| Option | Default | What it does |
|---|---|---|
| **Draw Profile** | `2_Lanes+Borders_Coodirect` | The [road profile](/profiles/RoadProfile.md) the ring takes its lanes from |
| **Looped Road Zone** | none | The zone that fills the island in the middle ([Closed-Loop Splines](/concepts/ClosedLoopSpline.md)) |
| **Radius** | 1000 | The ring's radius, cm. Set by the drag; typed, at least 200 |
| **Num Points** | 4 | Points of the ring, 3 to 16. The ring is round for any number |
| **Rotation** | 0 | Turns the first point about the centre, -180° to 180°. Set by the drag |
| **Clockwise** | off | Which way the ring runs: off is counter-clockwise |
| **World Objects** | on | The press and drag land on objects in the level |
| **Ground Plane** | on | Where nothing else is hit, they land on the plane through the origin |
| **Click Offset** | 20 | Distance of the ring above the surface, cm |
| **Create Blueprint** | off | **Create New Actor** places an actor of **Blueprint To Create** |
| **Blueprint To Create** | none | A Blueprint whose parent class is MetaRoad |

## Traps

- A crossing of the ring and a road of another actor is refused until both are in one actor. The refusal names the road
  to move.

## See also

- [Draw Spline Tool](/create-tools/DrawSplineTool.md)
- [Connect Roads by Dragging](/junctions/ConnectByDragging.md)
- [Closed-Loop Splines](/concepts/ClosedLoopSpline.md)
- [Road Profile](/profiles/RoadProfile.md)
