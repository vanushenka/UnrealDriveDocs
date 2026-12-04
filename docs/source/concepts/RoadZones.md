# Road Zones and Zone Types

A road zone says what one surface is: a lane, or the fill of a closed road. It names a zone type, a surface category
defined once for the whole project, and may override that type's defaults for this one surface.

![A built road whose driving lanes, bike lane, parking lane and sidewalks each wear their zone type's material](/img/concepts/road-zones-overview.png)

## Zone Types (project-wide)

Zone types live in **Project Settings > Plugins > MetaRoad > Road Zone Types**. MetaRoad registers **Driving**,
**Sidewalk**, **Shoulder**, **Border**, **Stop**, **Median**, **Undirected**, **Parking**, **Biking**, **Restricted**,
**Marking**, **Tram**, **Rail** and **Bus**. Add your own with the **+** of the list.

![Project Settings open at MetaRoad, the Road Zone Types list expanded with the Driving type opened](/img/concepts/road-zones-project-settings.png)

| Property | Default | What it does |
|---|---|---|
| **Mesh Material** | per type | The material the surface gets when the road is [built](/baking/BakeStaticMesh.md) |
| **Decal Material** | per type | The [decal](/baking/Decals.md) material; empty means no decal for this type |
| **Material Priority** | per type: **Driving** 0, **Sidewalk** 1, **Marking** 3 | Where surfaces overlap, the higher priority takes the triangle |
| **Editor Color**, **Editor Material** | per type | How the surface looks in the Schematic view |
| **Description** | per type | A note for your team |
| **UV Density** | off, 0.001 | Tick it to give this type its own texture density, in UV per cm; it replaces the road-wide [Default UV Density](/baking/Texturing.md#uv-density) |

**Undirected** is a drivable surface that names no direction of travel: a forecourt, a parking area, the filled middle
of a junction. A junction's middle takes it by default, set by **Island Zone Type** in the
**Drive Surface** section of the actor's **Build Settings**. It has a material slot of its own, so a junction's middle can be textured apart from its lanes.

## Road Zones (per surface)

A road zone holds a **Zone Type** and four overrides, each with its own tick box.

| Property | What it does |
|---|---|
| **Zone Type** | Which zone type this surface is |
| **Override Material** | A material for this surface instead of the type's **Mesh Material** |
| **Override Decal** | A decal material for this surface instead of the type's **Decal Material** |
| **Override Priority** | A priority for this surface instead of the type's **Material Priority** |
| **Override UV Density** | A texture density for this surface; it wins over the type's **UV Density** |

A road zone also has a kind, picked in the lane's **Road Zone** row of the **Selection** panel:

| Kind (as the list shows it) | For | Adds |
|---|---|---|
| **RoadZoneDriving** | A surface vehicles may use: a lane, a shoulder, a bike, bus or tram lane | **Invert UV0**: flips the U texture coordinate of the lane |
| **RoadZoneSidewalk** | A raised pedestrian surface | **Default Height**, 15 cm, varied along the lane by the [Sidewalk Height attribute](/attributes/SidewalkHeightAttribute.md); inside and outside curbs on |
| **RoadZone** | A surface of no kind | Nothing: it is not built |

### Where road zones are used

| Surface | Where you set its road zone |
|---|---|
| A lane | **Road Zone** in the **Selection** panel, in [Section mode](/editing/SectionMode.md) |
| A stretch of a lane | The [Road Zone attribute](/attributes/RoadZoneAttribute.md): it changes the zone type and the four overrides between two keys, never the kind or the curb |
| The fill of a closed road | **Looped Road Zone** in **Details > Road Layout**; see [Closed-Loop Splines](/concepts/ClosedLoopSpline.md) |

## Curb (any surface)

Any road zone can grow a curb along its edges: tick the edges and keep a **Curb Profile**.

| Property | Default | What it does |
|---|---|---|
| **Inside Curb**, **Outside Curb** | on for a sidewalk, off otherwise | Build the curb along the inner or the outer edge |
| **Begin Curb**, **End Curb** | off | Round the surface's start or end by **Begin Cap Curve** or **End Cap Curve**, a half circle by default, and run the curb round it |
| **Curb Profile** | `DefaultCurb` | The [Curb Profile](/profiles/CurbProfile.md) swept along the ticked edges; empty builds no curb |
| **Override Curb Material** | off | A material for this curb instead of the profile's |

The curb's top sits on its own surface and the profile hangs down from there. On a sidewalk that is the familiar curb,
falling to the carriageway. On a driving lane the top is flush with the lane and the profile falls below it: the edge
of a bridge deck or of a road over open ground.

![The same curb profile on a sidewalk, where it steps down to the carriageway, and on a driving lane's outer edge, where it forms the slab edge](/img/concepts/road-zones-curb.png)

```{tip}
A driving lane's curb hangs below the road, so terrain fitted to the road hides it. Narrow the flattened band with a
negative **Landscape Side Offset** on the road, or switch the fit off.
```

## Surface Mode

**Surface Mode** says how deep a filled shape sits in the road. It belongs to the shape, not to its zone type, so a
**Marking** fill can be a painted arrow on one road and a raised island on another.

| Value | The shape | Default for |
|---|---|---|
| **Surface** | Is the road there and sets its height | A lane (always), the fill of a closed road |
| **Inlay** | Is set flush into the road and sets no height | -- |
| **Overlay** | Is laid on top of the finished road | Crosswalks, mark splines, Polygon attribute fills |

A closed road's fill typed **Marking** starts as **Surface** and raises a crease under itself: set its **Surface Mode**
in the **Looped Road Zone** group to **Inlay** or **Overlay**. Details: [Surface Mode](/baking/Overlays.md#surface-mode).

## How the material is chosen

1. The zone type's **Mesh Material**, from Project Settings.
2. Replaced for one road actor by **Override Materials** in the **Triangulation** section of its **Build Settings**.
3. Replaced for one surface by its road zone's **Override Material**.

Where surfaces overlap, the one with the higher priority takes the triangle. Decals follow the same order with
**Decal Material** and **Override Decal**. More: [Texturing](/baking/Texturing.md#lane-materials).

## See also

- [Roads](/concepts/RoadModel.md)
- [Road Zone attribute](/attributes/RoadZoneAttribute.md)
- [Closed-Loop Splines](/concepts/ClosedLoopSpline.md)
- [Texturing](/baking/Texturing.md)
- [Bake](/baking/BakeStaticMesh.md)
