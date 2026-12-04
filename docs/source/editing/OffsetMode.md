# Offset Mode

```{note}
**Edit → Offset** in the Meta Road mode, then select a road.
```

Offset mode shifts all lanes of a road sideways off its reference line. What the offset is:
[Offset](/concepts/RoadModel.md#offset).

The viewport draws the reference line and the center lane; the offset keys sit on the center lane. Select a key and
the **Offset Key** overlay shows its fields: **S**, the key's distance from the road's start, and **R**, the shift off
the reference line. Both are in centimetres.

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
| Make the lanes meet their neighbours' widths at both ends | Right-click → **Fit Lanes Width** ([Width Mode](/editing/WidthMode.md#make-widths-agree)) |
| Move the road to another MetaRoad actor | Right-click → **Attach To** |
| Hide the road while you work | Right-click → **Hide**; **Unhide All** shows every hidden road again |

Roads and junctions joined to the road follow the shift. Keys let go of at one place become one key. A whole drag is
one undo step.

## The Selection panel

| Field | What it does |
|---|---|
| **Tangent Mode** | How the curve leaves the key: auto, user, broken or linear tangents, weighted or not |
| **SOffset** | The key's place, cm from the road's start |
| **Value** | The shift off the reference line at the key, cm |

## See also

- [Offset](/concepts/RoadModel.md#offset): what the offset is.
- [The reference line](/concepts/RoadModel.md#the-reference-line): what the offset is measured from.
- [Width Mode](/editing/WidthMode.md): the width of each lane.
