# Roads

A road is a curve, its reference line, with lanes on both sides of it. Along the road, the lanes change from section to section.

![A road from above with five labels: Reference line (the pink line, which is also the center lane 0), Left lanes -1 and -2, Right lanes 1 and 2, Section boundary (the line across the road), Lane 3 (the right-side lane that starts at that boundary); each lane carries its index](/img/concepts/road-model-overview.svg)

How roads, junctions and actors fit together: [The Data Model](/concepts/DataModel.md).

(road-reference-line)=

## The reference line

The pink line in the viewport is the road's reference line. Every place on the road is measured from it.

![A curved road from above with two labels: S (an arrow along the pink reference line from the road's start, with a distance mark at one point) and R (an arrow from that point across the road, pointing to the right of the direction of S)](/img/concepts/road-model-s-r.svg)

| Axis | Runs | Where you see it |
|---|---|---|
| **S** | Along the reference line, from the road's start | The **S** field of a selected key or section boundary |
| **R** | Across the reference line, positive to the right | The **R** field of an offset key |

The reference line passes through its spline points. Move them, turn their tangents and set their **Spline Point Type**
in [Spline mode](/editing/SplineMode.md). In the **Selection** panel, a point's **Location**
sets its height and its **Rotation** its roll: roll tilts the road across, for a banked curve.

(lane-sections)=
(asymmetric-lane-sections)=

## Sections and side sections

A section is a stretch of road with one set of lanes. A new section begins wherever a lane starts or ends; the line
between two sections is the section boundary.

A side section lets one side of the road change its lanes where the other side does not. A right-turn lane can start at 50 m while the left
side runs on unchanged.

![A road from above with three labels: Side-section boundary (a line across the right side only), New right lane (the turn lane that starts there), Left side unchanged (the left lanes running on with no boundary)](/img/concepts/road-model-side-section.svg)

| You want | In Section mode, right-click a lane and choose |
|---|---|
| A boundary across the whole road | **Split Full Section** |
| A boundary on the selected lane's side only | **Split Left section** or **Split Right section** |
| To remove the section | **Delete Section** |

In the **Details** panel, **Road Layout** lists the sections; each holds a **Left Side** and a **Right Side**.

(road-lanes)=
(lane-direction)=

## Lanes

The center lane, index 0, is the line between the left and the right lanes. It has no width; with no offset it lies
on the reference line. Lane indexes count outwards from it: 1, 2, 3 on the right, -1, -2, -3 on the left. The
**Selection** panel names a selected lane by its index, for example **Lane -1**.

| A lane has | What it is | Where you edit it |
|---|---|---|
| An index | Its place counted from the center lane; it follows from where the lane is | Not edited: add or delete lanes with **Add Lane to Left**, **Add Lane to Right**, **Delete Lane** in [Section mode](/editing/SectionMode.md) |
| A road zone | What the lane is: driving, sidewalk, parking, bike, ... | **Road Zone** in the **Selection** panel; see [Road Zones](/concepts/RoadZones.md) |
| A width | Keys along the road; between keys the width changes smoothly | [Width mode](/editing/WidthMode.md) |
| A direction | **Default** runs with its side's traffic, **Invert** against it | **Direction** in the **Selection** panel, or **Reverse Direction** on right-click in Section mode |
| Attributes | Data along the lane: speed limits, marks, props | [Attribute mode](/editing/AttributeMode.md); see [Attributes](/concepts/Attributes.md) |

A lane narrower than 2 cm along its whole length is removed when the road updates.

(lane-offset)=

## Offset

The offset shifts all lanes sideways off the reference line, for example to make room for a left-turn lane. It is a
row of keys, points along the road, each with an **S** and an **R**; edit it in [Offset mode](/editing/OffsetMode.md).

![A road from above with three labels: Reference line (the straight pink line), Center lane (the white line between left and right lanes, leaving the pink line), Offset key (one of the two keys, with its R value)](/img/concepts/road-model-offset.svg)

## Road direction

**Direction** in **Details > Road Layout** says which side traffic drives on. With **Right Hand** (the default), right
lanes run the way the reference line runs and left lanes run against it. **Left Hand** is the mirror.

## A closed road

A road can close on itself, its **Looped Road Zone** filling the middle: see
[Closed-Loop Splines](/concepts/ClosedLoopSpline.md).

How roads join is a junction's matter: see [Junctions](/concepts/Junctions.md).

## If you know OpenDRIVE

The road follows the ideas of ASAM OpenDRIVE, with the side signs flipped:

| MetaRoad | OpenDRIVE |
|---|---|
| Reference line, **S** | Reference line, `s` |
| **R**, positive to the right | `t`, positive to the left |
| Lane indexes 1, 2 on the right, -1, -2 on the left | Lane ids 1, 2 on the left, -1, -2 on the right |
| Section; side section | `<laneSection>`; one with `singleSide` |
| Offset | `<laneOffset>` |

The [OpenDRIVE import and export](/integrations/OpenDrive.md) {{pro}} convert between them.

## See also

- [Draw Spline Tool](/create-tools/DrawSplineTool.md)
- [Section Mode](/editing/SectionMode.md)
- [Width Mode](/editing/WidthMode.md)
- [Road Zones and Zone Types](/concepts/RoadZones.md)
- [Attributes](/concepts/Attributes.md)
