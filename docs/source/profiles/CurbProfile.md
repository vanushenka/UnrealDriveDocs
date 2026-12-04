# Curb Profile

A Curb Profile shapes a curb's cross-section and gives it a material. A [road zone](/concepts/RoadZones.md#curb-any-surface)
names the profile, and the build lays the curb along that zone's edges.

![A Curb Profile open in its Details window: the CurbCurve drawn in the curve editor, Width and Default Material below](/img/profiles/curb-profile-details.png)

Make one in the Content Browser (right-click → **Meta Road** → **Curb Profile**). Double-click it to edit it in a Details
window.

## Properties

| Property | Default | What it does |
|---|---|---|
| `Curb Curve` | -- | The curb's silhouette. X runs across the curb, from 0 to `Width`; Y is the height there |
| `Width` | 15 cm | How wide the curb is: the X range of `Curb Curve` |
| `Default Material` | -- | The curb's material. A zone can override it with **Override Curb Material** |

The highest point of the curve sits at the surface of the zone, and the rest hangs below it. So one profile makes a
curb on a sidewalk and a slab edge on a driving lane.

A `Curb Curve` needs two keys at least. With fewer the build lays no curb and warns `Mark: Can't build curb mesh`.

## See also

- [Road Zones](/concepts/RoadZones.md#curb-any-surface): which edges of a zone get a curb.
- [Profiles](/profiles/Profiles.md): the `DefaultCurb` MetaRoad ships.
- [Baking](/baking/BakeStaticMesh.md): where the curb is built.
