# Section Mode

```{note}
**Edit → Section** in the Meta Road mode, then select a road.
```

Section mode changes a road's lanes: add and delete lanes, and change what each lane is. It also splits the road into
[sections](/concepts/RoadModel.md#sections-and-side-sections), so the lanes can change along it, on both sides or on one.

## What you see

![A road in Section mode with a lane selected](/img/roads/section-mode-overview.png)

1. The center lane of each section. Click it to select the section.
2. The handle at a section's start: its boundary.
3. The selected lane or section, orange.
4. A line across the road where you clicked: a split goes there.
5. The **Section** box with the **S** field: where the selected section starts, in centimeters along the road.
6. The Selection panel: the fields of the selected lane or section.

(selecting-a-lane)=
(selecting-multiple-lanes)=

## You want / you do

| You want | You do |
|---|---|
| Select a lane | Click it. {kbd}`Ctrl`+click adds or removes a lane, also in another section of the same road |
| Select a section | Click its center lane or its handle |
| Add a lane | Select a lane, right-click → **Add Lane to Left** or **Add Lane to Right** |
| Delete lanes | Select them, right-click → **Delete Lane** |
| Set what a lane is: driving, sidewalk, parking... | **Road Zone** in the Selection panel |
| Make a lane run against its side's traffic | Right-click → **Reverse Direction**, or set **Direction** to **Invert** in the Selection panel |
| Change the lanes from a point on | Click the road where the change goes, right-click → **Split Full Section**; then add or delete lanes in the new section |
| Change one side only | Click a lane of that side where the change goes, right-click → **Split Left section** or **Split Right section** |
| Move a boundary | Select the section and drag the gizmo along the road, or type **S**. It stops at the next boundary |
| Merge a section into the one before it | Select it, right-click → **Delete Section** |
| Cut the road in two | Click the road where to cut, right-click → **Split Spline**. The two halves stay joined; the second half is selected |
| Give the whole road a profile's lanes | Drag a [Road Profile](/profiles/RoadProfile.md) from the Content Browser onto the road |
| Save the section's lanes as a profile | Right-click → **Create Profile** |

With several lanes selected, **Delete Lane**, **Reverse Direction** and every field of the Selection panel act on all
of them; a field where they differ shows **Multiple Values**. Each edit is one {kbd}`Ctrl+Z`, with everything that
followed it.

A lane you add copies the selected lane's zone, direction and width. At a section boundary or a joined road end, it
takes the width of the lane that carries it on there; where no lane does, it opens from zero over 5 m. At a free road
end it keeps its width. Set its width in [Width Mode](/editing/WidthMode.md).

```{video} /img/roads/section-mode-split-add-lane.mp4
:autoplay:
:loop:
:muted:
:playsinline:
```

## Split Spline

The second half is a new road on the same actor. It keeps the road's lanes, sections, offset and settings, such as
**Sub Group** and the **Landscape** group. Junctions, lights and detail-spline points on it move to it.

**Split Spline** does nothing on a closed road, inside a crossing, where a road joins the road's side, or too close
to a road end or a section boundary. The Output Log says why. To cut a closed road, clear **Spline** →
**Closed Loop** in **Details** first.

## Roads joined to a boundary

A boundary is also where a slip road, a T-junction or a crossing ([Junctions](/concepts/Junctions.md)) joins the
road's side.

- Moving the boundary of a slip road or a T-junction moves that road along with it, as far as the road allows. The
  status line says what stopped it.
- **Delete Section** on a crossing's boundary is refused. Remove the crossing first with **Dissolve** in
  [Junction mode](/editing/JunctionMode.md).
- A road with a junction on its side takes no profile: the drop is refused and a notice says why.

## The Selection panel

Its title names what you selected, for example **Lane -1** or **Section 2**.

| Lane field | What it is |
|---|---|
| **Road Zone** | What the lane is. Below it, the zone's own fields: material, decal, curb ([Road Zones](/concepts/RoadZones.md)) |
| **Direction** | **Default** runs with its side's traffic, **Invert** against it |
| **Skip Procedural Generation** | Leave the lane out of the road mesh |
| **Decal Priority** | Which lane's decals win where decals of several lanes overlap (0-1) |
| **String Tags**, **Float Tags**, **Zone Tags** | Your own data; **Zone Tags** go to ZoneGraph |
| **Label** | A name for your own use |
| **Attributes** | The lane's attributes; double-click one to edit it in [Attribute Mode](/editing/AttributeMode.md) |

| Section field | What it is |
|---|---|
| **SOffset** | Where the section starts, in centimeters from the road's start |
| **SOffset End Cached** | Where the section ends (read only) |
| **Section Index** | The section's number (read only) |
| **Label** | A name for your own use |
| **Skip Landscape** | The section does not shape the landscape |
| **Attributes** | Attributes of the center lane, such as a road mark |

## See also

- [Roads](/concepts/RoadModel.md#sections-and-side-sections) -- what sections, side sections and lanes are.
- [Road Zones and Zone Types](/concepts/RoadZones.md) -- what a lane can be.
- [Width Mode](/editing/WidthMode.md) -- how wide each lane is along the road.
- [Connect Roads by Dragging](/junctions/ConnectByDragging.md) -- land a road end on a section boundary.
- [Road Profile](/profiles/RoadProfile.md) -- lanes saved to draw new roads with.
