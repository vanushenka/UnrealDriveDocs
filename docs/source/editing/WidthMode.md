# Width Mode

```{note}
**Edit → Width** in the Meta Road mode, then select a road and click a lane.
```

Width mode sets how wide each lane is along the road. A lane's width is a curve of keys: between keys it changes
smoothly. Widths are in centimetres.

## What you see

![A road in Width mode: every lane's outer edge drawn, the selected lane's width keys on its edge, a selected key with its tangent handles, the Width Key overlay with its S and Width fields, and the Selection panel](/img/roads/width-mode-overview.png)

1. Each lane's outer edge. The selected lane's edge is brighter.
2. The width keys of the selected lane, on its outer edge.
3. The selected key and its tangent handles.
4. The **Width Key** overlay: **S**, the key's distance from the start of the lane's section, and **Width**.
5. The **Selection** panel.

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

Keys let go of at one place become one key. A whole drag is one undo step.

## The Selection panel

With a key selected the panel is titled **Width Key** and its number.

| Field | What it does |
|---|---|
| **Tangent Mode** | How the curve leaves the key: auto, user, broken or linear tangents, weighted or not |
| **SOffset** | The key's place, cm from the start of the lane's section |
| **Value** | The lane's width at the key, cm |

## Width where roads join

A lane that ends at a joint carries on into a lane of the next road. When you drag a key that changes the width at the
lane's end, the lanes that carry on from it follow:

- the same lane in the next section of this road;
- the lanes it meets at a joint, on other roads too. There the width changes near the joint and tapers back to the
  lane's own.

While you drag, the lanes that follow are lit cyan, and the drag hint counts them: "Hold to change only this lane --
now 3 lanes on 2 roads follow it". A key in the middle of a lane, with keys on both sides, changes nothing beyond it.

```{video} /img/roads/width-mode-drag-followers.mp4
:autoplay:
:loop:
:muted:
:playsinline:
```

Hold {kbd}`Space` during the drag to change only this lane. Nothing is lit and the hint reads "Only this lane changes".
The joint is then left with a width step: Junction mode draws its seam red.

```{video} /img/roads/width-mode-drag-this-lane-only.mp4
:autoplay:
:loop:
:muted:
:playsinline:
```

A width you type in the overlay or the **Selection** panel always carries to the lanes that follow.

Two more things you meet at a joint:

- **Snap.** A key at a lane's end snaps onto the edge of the lane across the joint when it comes within the snap radius
  (**Link Snap Radius Pixels**, 20 screen pixels, Project Settings → Plugins → **MetaRoad Editor**).
- **A key held by the other road.** Where a road ends on a cut in another road's side, the width at the cut is the
  host lane's. The same holds at the arm of a built junction. Dragging that key moves the lane's next key in from it;
  the status line says so: "the width at the cut is the host lane's -- dragging the key 1200 cm in".

A lane that a drag would leave with no width is not changed; the status line names it.

### Make widths agree

| Command | Where | What it does |
|---|---|---|
| **Fit Lanes Width** | Right-click a road in Spline, Section, Offset or Width mode → **Utils** | The lanes at both ends of the road take the widths of the lanes they meet there, tapering back to their own |
| **Level width here** | Junction mode, right-click a seam → section **Width at this Approach** | The same for this seam's lanes only. The heading adds the step, for example "-- a step of 50.00 cm" |
| **Width Along Route** | Width mode, right-click a lane → **Width** | The lane's width goes out of both its ends along the roads joined end to end, as if they were one road. It goes no further than the first junction or cut |

## Keys

| Key | What it does |
|---|---|
| {kbd}`Space` (held while you drag a key) | Change only this lane; nothing follows |
| {kbd}`Ctrl+Z` | Undo the last drag or command whole |

## See also

- [Lanes](/concepts/RoadModel.md#lanes): what a lane is.
- [Section Mode](/editing/SectionMode.md): add and remove lanes and sections.
- [Offset Mode](/editing/OffsetMode.md): shift all lanes sideways.
- [Edit a Junction](/editing/JunctionMode.md): seams and their width steps.
- [Junctions](/concepts/Junctions.md): joints, cuts and built junctions.
