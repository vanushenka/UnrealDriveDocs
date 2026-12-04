# Curb Profile

A Curb Profile shapes a curb's cross-section and gives it a material. A
[road zone](/concepts/RoadZones.md#curb-any-surface) lays it along the edges you tick.

![A Curb Profile in its Details window, with its curve in the curve editor](/img/profiles/curb-profile-details.png)

## Make one

1. In the Content Browser, right-click → **Meta Road** → **Curb Profile**.
2. Double-click it to edit it in a Details window.

## Properties

| Property | Default | What it does |
|---|---|---|
| **Curb Curve** | -- | The curb's cross-section. X runs across the curb (0 to **Width**), Y is the height |
| **Width** | 15 cm | How wide the curb is: the X range of **Curb Curve** |
| **Default Material** | -- | The curb's material. A zone can override it with **Override Curb Material** |

The curve's highest point sits at the zone's surface; the rest hangs below it. So one profile makes a curb on a
sidewalk and an edge on a driving lane.

## Use it

Pick it as a road zone's **Curb Profile**: see [Road Zones and Zone Types](/concepts/RoadZones.md#curb-any-surface).
A point of a [Sidewalk Spline Tool](/create-tools/SidewalkSplineTool.md) {{pro}} sidewalk can take another one.

## Traps

- **Curb Curve** needs two keys or more. With fewer, no curb is built and the warning `Mark: Can't build curb mesh`
  appears.

## See also

- [Profiles](/profiles/Profiles.md): where the shipped `DefaultCurb` is.
- [Bake](/baking/BakeStaticMesh.md): where the curb is built.
