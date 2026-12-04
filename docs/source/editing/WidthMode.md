# Width Mode

```{note}
**Edit → Width** in the Meta Road mode, then select a road and click a lane.
```

Width mode sets how wide each lane is along the road. A lane's width is a curve of keys: between keys it changes
smoothly. Widths are in centimeters.

## What you see

![A road in Width mode with a lane's width keys and the Width Key overlay](/img/roads/width-mode-overview.png)

1. Each lane's outer edge. The selected lane's edge is brighter.
2. The width keys of the selected lane, on its outer edge.
3. The selected key and its tangent handles.
4. The **Width Key** overlay: **S**, the key's distance from the start of the lane's section, and **Width**.
5. The **Selection** panel.
6. At the lower left, the status line: what a drag of the selected key would change. "lane +1: nothing follows" means
   only this lane.

## You want / you do

| You want | You do |
|---|---|
| Add a key | Right-click the lane where you want it → **Add Width Key**. The key holds the width the lane has there |
| Change the width at a key | Drag the key: the lane's outer edge goes to the pointer |
| Change a key's place along the road | Drag the key along the lane, or type **S** |
| An exact width | Type **Width** in the overlay, or **Value** in the **Selection** panel |
| Shape the curve between keys | Drag a tangent handle, or pick a **Tangent Mode** in the **Selection** panel |
| Delete a key | Select it, right-click → **Delete Width Key** |
| Carry a lane's width along the roads joined to it | Right-click the lane → **Width Along Route** |
| Lanes, sections, a profile | The menu's **Road Section** and **Road Lane** commands: [Section Mode](/editing/SectionMode.md) |

Two keys dropped at the same place merge into one. A whole drag, or a command, is one {kbd}`Ctrl+Z`.

## The Selection panel

With a key selected the panel is titled **Width Key** and its number.

| Field | What it does |
|---|---|
| **Tangent Mode** | How the curve leaves the key: auto, user, broken or linear tangents, weighted or not |
| **SOffset** | The key's place, cm from the start of the lane's section |
| **Value** | The lane's width at the key |

## Width where roads join

A lane that ends at a [joint](/concepts/Glossary.md) carries on into a lane of the next road. Drag a key that changes
the width at the lane's end, and the lanes that carry on from it follow:

- the same lane in the next section of this road;
- the lanes it meets at a joint, on other roads too. There the width changes near the joint and tapers back to the
  lane's own.

While you drag, the outer edges of the lanes that follow turn cyan, and the drag hint counts them: "Hold to change only this lane --
now 3 lanes on 2 roads follow it". A key in the middle of a lane, with keys on both sides, changes nothing beyond it.

```{video} /img/roads/width-mode-drag-followers.mp4
:autoplay:
:loop:
:muted:
:playsinline:
```

Hold {kbd}`Space` during the drag to change only this lane. Nothing is lit and the hint reads "Only this lane changes".
The joint is then left with a width step: [Junction mode](/editing/JunctionMode.md) draws it red.

```{video} /img/roads/width-mode-drag-this-lane-only.mp4
:autoplay:
:loop:
:muted:
:playsinline:
```

A width you type in the overlay or the **Selection** panel always carries to the lanes that follow.

Two more things you meet at a joint:

- **Snap.** A key at a lane's end snaps onto the edge of the lane across the joint within the snap radius
  ([**Link Snap Radius Pixels**](/junctions/ConnectByDragging.md#options)).
- **A key held by the other road.** Where a road ends on another road's side, the width there is the other road's
  lane width. The same holds at the arm of a built junction. Dragging that key moves the lane's next key in from it;
  the status line says so: "the width at the cut is the host lane's -- dragging the key 1200 cm in".

A lane that a drag would leave with no width is not changed; the status line names it.

### Make widths agree

| Command | Where | What it does |
|---|---|---|
| **Fit Lanes Width** | Right-click a road in Spline, Section, Offset or Width mode → **Utils** | The lanes at both ends of the road take the widths of the lanes they meet there, tapering back to their own |
| **Level width here** | Junction mode, right-click a seam → section **Width at this Approach** | The same for this seam's lanes only. The heading adds the step, for example "-- a step of 50.00 cm" |
| **Width Along Route** | Width mode, right-click a lane | The lane's width carries on from both its ends along the roads joined end to end, as if they were one road. It stops at the first junction or cut |

## See also

- [Roads](/concepts/RoadModel.md#lanes) -- what a lane is.
- [Section Mode](/editing/SectionMode.md) -- add and remove lanes and sections.
- [Offset Mode](/editing/OffsetMode.md) -- shift all lanes sideways.
- [Edit a Junction](/editing/JunctionMode.md) -- seams and their width steps.
- [Junctions](/concepts/Junctions.md) -- joints, cuts and built junctions.
