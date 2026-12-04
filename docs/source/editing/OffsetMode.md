# Offset Mode

```{note}
**Edit → Offset** in the Meta Road mode, then select a road.
```

Offset mode shifts all lanes of a road sideways off its reference line. What the offset is:
[Offset](/concepts/RoadModel.md#offset).

## What you see

![A road in Offset mode with its offset keys on the center lane and the Offset Key overlay](/img/roads/offset-mode-overview.png)

1. The reference line, gray-violet.
2. The center lane: the line between the left and right lanes. It has no width.
3. The offset keys, on the center lane.
4. The selected key and its tangent handles.
5. The **Offset Key** overlay: **S**, the key's distance from the road's start, and **R**, the shift off the reference
   line, in centimeters.

```{video} /img/roads/offset-mode-drag-key.mp4
:autoplay:
:loop:
:muted:
:playsinline:
```

## You want / you do

| You want | You do |
|---|---|
| Add a key | Right-click the center lane where you want it → **Add Key**. The key holds the offset the road has there |
| Shift the lanes at a key | Drag the key across the road |
| Move a key along the road | Drag it along, or type **S** |
| An exact shift | Type **R** in the overlay, or **Value** in the **Selection** panel |
| Shape the curve between keys | Drag a tangent handle, or pick a **Tangent Mode** in the **Selection** panel |
| Delete a key | Select it, right-click → **Delete Key** |
| **Fit Lanes Width**, **Attach To**, **Hide** | Right-click the road, as in [Spline Mode](/editing/SplineMode.md#you-want-you-do) |

Roads and junctions joined to the road follow the shift. Two keys dropped at the same place merge into one. A whole
drag is one undo step.

## The Selection panel

| Field | What it does |
|---|---|
| **Tangent Mode** | How the curve leaves the key: auto, user, broken or linear tangents, weighted or not |
| **SOffset** | The key's place, cm from the road's start |
| **Value** | The shift off the reference line at the key, cm |

## See also

- [Roads](/concepts/RoadModel.md#offset) -- what the offset is, and the reference line it is measured from.
- [Spline Mode](/editing/SplineMode.md) -- the right-click commands every edit mode shares.
- [Width Mode](/editing/WidthMode.md) -- the width of each lane.
