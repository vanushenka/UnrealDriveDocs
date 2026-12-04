# Mark Profile

A Mark Profile describes a painted line: its width, its dashes and its color. The
[Mark Attribute](/attributes/RoadMarkAttribute.md) paints it along a lane.

![The Mark Profile editor with a broken line in the preview](/img/profiles/mark-profile-editor.png)

## Make one

1. In the Content Browser, right-click → **Meta Road** → **Mark Profile**.
2. Double-click it to open its editor.

## Properties

**Lane Mark Profiles** sets the kind of line: **Road Lane Mark Profile Solid**, **Road Lane Mark Profile Broken** or
**Road Lane Mark Profile Double** (Solid, Broken and Double below). Each kind has its own fields:

| Kind | Property | Default | What it does |
|---|---|---|---|
| Solid, Broken | **Width** | 15 cm | The line's width |
| Broken | **Long**, **Gap** | 300 cm, 450 cm | A dash and the gap after it. They stretch a little to fit whole dashes |
| Double | **Left**, **Right** | -- | The two lines, each with a kind and fields of its own |
| Double | **Gap** | 400 cm | From the center of one line to the center of the other |
| Solid, Broken | **Vertex Color** | white | The vertex color of the line's mesh |
| Solid, Broken | **Default Material** | -- | The line's material. A Mark key can override it |
| All | **Type** | Solid: **Solid**; Broken: **Broken**; Double: **None** | A label for traffic and export. It does not change the mesh |

## Use it

Pick it as the **Profile** of a Mark key, or drop it onto a lane: see [Mark Attribute](/attributes/RoadMarkAttribute.md)
and [Attribute Mode](/editing/AttributeMode.md#drop-an-asset-on-a-lane).

## Traps

- Set **Type** to what the line means. A wrong one looks right and misleads traffic and export.

## See also

- [Mark Spline Tool](/create-tools/MarkSplineTool.md): draw a marked line anywhere on the road.
- [Profiles](/profiles/Profiles.md): the Mark Profiles MetaRoad ships.
