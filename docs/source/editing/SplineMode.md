# Spline Mode

```{note}
**Edit → Spline** in the Meta Road mode, then select a road. Point editing works outside the mode too: select a road
in the level and its points show.
```

Spline mode reshapes a road: you move, add and delete the points of its [reference line](/concepts/RoadModel.md#the-reference-line)
and bend it with tangent handles.

## What you see

![A road selected in Spline mode, with its points and tangent handles](/img/roads/spline-mode-overview.png)

1. The reference line, pink.
2. The points. A selected point is orange.
3. The tangent handles of the selected point.
4. A road end joined to a junction. Green: all its roads are there. Gray: one of them is not loaded. Red: the junction
   is damaged, for example a road of it is missing.
5. The Selection panel: the selected point's numbers.

## You want / you do

| You want | You do |
|---|---|
| Move a point | Drag it |
| Bend the road at a point | Drag a tangent handle |
| A sharp corner at a point | {kbd}`Alt`+drag a tangent handle: the point turns **Broken** and the handle moves alone |
| Add a point | Right-click the line between two points → **Add Spline Point Here** |
| Add a point by dragging | {kbd}`Alt`+drag a point: a copy follows the pointer. On an end point it extends the road |
| Delete a point | Select it, {kbd}`Delete` |
| Change how the curve leaves a point | Right-click → **Spline Point Type** → **CurveAuto**, **CurveUser**, **CurveAutoClamped**, **Linear**, **Arc** (a circular arc to the next point, up to 180°), **Broken** |
| Put a point on the ground, another road's point or an actor | Right-click → **Snap/Align** → **Snap to Floor**, **Snap to Nearest Spline Point**, **Snap to Actor** |
| Make the lanes meet their neighbors' widths at both ends | Right-click → **Fit Lanes Width** |
| Move the road to another MetaRoad actor | Right-click → **Attach To** |
| Hide the road while you work | Right-click → **Hide**; **Unhide All** shows every hidden road again |
| Join a road on a plain actor to the network | Right-click → **Convert to MetaRoad Actor** |

## What follows a road

What is joined to the road follows while you drag; one {kbd}`Ctrl+Z` takes it all back.

```{video} /img/roads/spline-mode-follow.mp4
:autoplay:
:loop:
:muted:
:playsinline:
```

| What is joined to the road | What happens when you move a point |
|---|---|
| Another road's end, joined end to end | The joint moves whole: the other road's end goes with yours |
| A slip road, or a road joined to the road's side with nothing built there yet | Its end follows the new shape and keeps its angle to the lane |
| A built junction on the road's side | The roads inside the junction keep their ends on your road and stretch; the side road stays where it is |
| A junction at the road's end | The roads inside the junction stretch. To lay them again to the new shape, select the junction in [Junction mode](/editing/JunctionMode.md), click **Change Arms...**, then **Accept** |
| Your road's end stands on another road's side | It is pinned: the drag is refused and the status line says why. Move the other road, or take the end off in [Junction mode](/editing/JunctionMode.md) |

Moving the whole actor moves the junctions and roads joined to it the same way.

## Road ends

Drag a road end onto another road's end, a lane arrow, a section boundary or a built junction to join them. Hold
{kbd}`Space` while dragging to land on a road's side: [Connect Roads by Dragging](/junctions/ConnectByDragging.md).

Hold {kbd}`Space` with a road selected, without dragging: lane arrows show where a new road can start. Click one to
draw from it: [Draw Spline Tool](/create-tools/DrawSplineTool.md).

## The Selection panel

The panel under the palette, titled **Spline** in this mode, shows the selected point.

| Field | What it is |
|---|---|
| **Input Key** | The point's number along the curve |
| **Location** | Where the point is; **Relative** to the actor or **World** |
| **Rotation** | Which way the point faces; **Relative** or **World** |
| **Scale** | The point's scale |
| **Arrive Tangent** / **Leave Tangent** | The handles' direction and length |
| **Type** | The point type, as in **Spline Point Type** |

The buttons of **Select Spline Points**, above the fields, select the first, previous, next or last point, or all of
them.

## Keys

| Key | Does |
|---|---|
| Click / {kbd}`Ctrl`+click | Select a point / add a point to the selection |
| {kbd}`.` / {kbd}`,` | Select the next / previous point |
| {kbd}`Shift+.` / {kbd}`Shift+,` | Add the next / previous point to the selection |
| {kbd}`F` | Focus the view on the selection |
| {kbd}`Shift+P` / {kbd}`Alt+Shift+P` | Snap the point to the nearest road point / to an actor |
| {kbd}`Esc` | Clear the selection |

## See also

- [Roads](/concepts/RoadModel.md) -- the reference line, sections and lanes.
- [Connect Roads by Dragging](/junctions/ConnectByDragging.md) -- join a road end to another road.
- [Junctions](/concepts/Junctions.md) -- what follows a road and why.
- [Section Mode](/editing/SectionMode.md) -- change the lanes along the road.
- [Draw Spline Tool](/create-tools/DrawSplineTool.md) -- draw a new road.
