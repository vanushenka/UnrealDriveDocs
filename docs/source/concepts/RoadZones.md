# Road Zones and Zone Types

A road zone says what one surface is, such as driving, sidewalk or parking. The surface is a lane, or the fill of a
closed road. The road zone names a zone type, defined once for the whole project, and may override that type's
settings for this one surface.

![A built road whose driving lanes, bike lane, parking lane and sidewalks each wear their zone type's material](/img/concepts/road-zones-overview.png)

## Zone Types (project-wide)

Zone types live in **Project Settings > Plugins > MetaRoad > Road Zone Types**. MetaRoad registers **Driving**,
**Sidewalk**, **Shoulder**, **Border**, **Stop**, **Median**, **Undirected**, **Parking**, **Biking**, **Restricted**,
**Marking**, **Tram**, **Rail** and **Bus**. Add your own with the **+** of the list.

![The Road Zone Types rows of Project Settings, the Driving type opened: its materials and Material Priority](/img/concepts/road-zones-project-settings.png)

| Property | Default | What it does |
|---|---|---|
| **Mesh Material** | per type | The material the surface gets when the road is [built](/baking/BakeStaticMesh.md) |
| **Decal Material** | per type | The [decal](/baking/Decals.md) material; empty means no decal for this type |
| **Material Priority** | per type: **Driving** 0, **Sidewalk** 1, **Marking** 3 | Where surfaces overlap, the higher priority takes the triangle |
| **Editor Color**, **Editor Material** | per type | How the surface looks in the Schematic view |
| **Description** | per type | A note for your team |
| **UVDensity** | off, 0.001 | Tick it to give this type its own texture density, in UV per cm; it replaces the road-wide [Default UV Density](/baking/Texturing.md#uv-density) |

**Undirected** is a drivable surface with no direction of travel: a forecourt, a parking area, the filled middle of a
junction. The junction's middle takes it by default (**Island Zone Type**, **Drive Surface** section of the actor's
**Build Settings**) and has its own material slot, so it can be textured apart from the lanes.

## Road Zones (per surface)

A road zone holds a **Zone Type** and four overrides, each with its own tick box.

| Property | What it does |
|---|---|
| **Zone Type** | Which zone type this surface is |
| **Override Material** | A material for this surface instead of the type's **Mesh Material** |
| **Override Decal** | Has no effect: decals take the type's **Decal Material** |
| **Override Priority** | A priority for this surface instead of the type's **Material Priority** |
| **Override UVDensity** | A texture density for this surface; it wins over the type's **UVDensity** |

In the lane's **Road Zone** row of the **Selection** panel you also pick the road zone's kind, which decides what is
built:

| Kind (as the list shows it) | For | Adds |
|---|---|---|
| **RoadZoneDriving** | A surface vehicles may use: a lane, a shoulder, a bike, bus or tram lane | **Invert UV0**: flips the U texture coordinate of the lane |
| **RoadZoneSidewalk** | A raised pedestrian surface | **Default Height** (15 cm; change it along the lane with the [Sidewalk Height attribute](/attributes/SidewalkHeightAttribute.md)). Curbs on both edges |
| **RoadZone** | A surface of no kind | Nothing: it is not built |

### Where road zones are used

| Surface | Where you set its road zone |
|---|---|
| A lane | **Road Zone** in the **Selection** panel, in [Section mode](/editing/SectionMode.md) |
| A stretch of a lane | The [Road Zone attribute](/attributes/RoadZoneAttribute.md): it changes the zone type and the overrides between two keys. It cannot change the kind or the curb |
| The fill of a closed road | **Looped Road Zone** in **Details > Road Layout**; see [Closed-Loop Splines](/concepts/ClosedLoopSpline.md) |

## Curb (any surface)

Any road zone can grow a curb along its edges: tick the edges and keep a **Curb Profile**.

| Property | Default | What it does |
|---|---|---|
| **Inside Curb**, **Outside Curb** | on for a sidewalk, off otherwise | Build the curb along the inner or the outer edge |
| **Begin Curb**, **End Curb** | off | Round the surface's start or end by **Begin Cap Curve** or **End Cap Curve**, a half circle by default, and run the curb round it |
| **Curb Profile** | `DefaultCurb` | The [Curb Profile](/profiles/CurbProfile.md) swept along the ticked edges; empty builds no curb |
| **Override Curb Material** | off | A material for this curb instead of the profile's |

The curb hangs down from its surface. On a sidewalk it is the usual curb, down to the road. On a driving lane it falls
below the lane: the slab edge of a bridge or of a road over open ground.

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

A closed road's fill of zone type **Marking** starts as **Surface**, which raises a crease in the road under it. Set
its **Surface Mode** in the **Looped Road Zone** group to **Inlay**. A fill set to **Overlay** is built as **Inlay**,
with a warning. Details: [Overlays and Surface Mode](/baking/Overlays.md#surface-mode).

## How the material is chosen

The zone type's **Mesh Material**, replaced for one actor by its **Build Settings** and for one surface by **Override
Material**: [Output and materials](/baking/Triangulation.md#output-and-materials). Decals take the **Decal Material**
the same way, without the last step. More: [Texturing](/baking/Texturing.md#lane-materials).

## See also

- [Roads](/concepts/RoadModel.md)
- [Road Zone Attribute](/attributes/RoadZoneAttribute.md)
- [Closed-Loop Splines](/concepts/ClosedLoopSpline.md)
- [Texturing](/baking/Texturing.md)
- [Bake](/baking/BakeStaticMesh.md)
