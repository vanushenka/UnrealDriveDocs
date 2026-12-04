# Overlays and Surface Mode

**Surface Mode** says how a filled shape joins the road: woven into the road mesh, or laid on top of it. The
**Overlays** layer builds the shapes laid on top: crosswalk stripes, chevrons, stamped arrows. It cuts them out of the
finished road surface and lays them just above it, as a mesh of its own.

![The same crosswalk in wireframe, left as Surface and right as Overlay: as Surface the stripes split the lane edges, as Overlay the lane edges stay whole under them](/img/bake/overlays-surface-modes.png)

```{note}
Overlays are not [Decals](/baking/Decals.md). Decals copy the road surface to carry ruts and wear; overlays build the
shapes you drew. Both can be on.
```

## Surface Mode

| Mode | The shape | For |
|---|---|---|
| **Surface** | Is part of the road: it joins the road mesh and sets the height where it lies | driving lanes, sidewalks, a refuge island, a raised platform |
| **Inlay** | Joins the road mesh but never sets its height | a stop line that must follow the asphalt without a crease under it |
| **Overlay** | Lies on top and never enters the road mesh, so it may cross a curb, a lane boundary or a zone boundary | crosswalks, arrows, hatching, chevrons |

**Overlay** also adds nothing to the road mesh. A crosswalk woven into the road adds a vertex wherever a stripe crosses
a lane edge.

### Where it is set

Surface Mode belongs to the shape, not to its zone type.

| Shape | Where | Default |
|---|---|---|
| [Crosswalk](/create-tools/DrawCrosswalkTool.md) {{pro}} | **Surface Mode** on the crosswalk | **Overlay** |
| [Mark spline](/create-tools/MarkSplineTool.md) {{pro}}, chevrons | **Surface Mode** in the **Chevron Profile** group | **Overlay** |
| The fill of a [closed road](/concepts/ClosedLoopSpline.md) | **Surface Mode** in the **Looped Road Zone** group | **Surface** |
| [Road Polygon Profile](/profiles/PolygonProfile.md) shapes {{pro}}: stamps and the [Polygon attribute](/attributes/PolygonAttribute.md) | **Surface Mode** on the polygon, in the asset | **Overlay** |
| A Blueprint fill | **Surface Mode** on its polygon data | **Surface** |
| Lanes and sidewalks | -- | always **Surface** |

## The Overlays layer

The settings are the **Overlays** section of the actor's
[build settings](/baking/Triangulation.md#where-to-find-these-settings).

| Property | Default | What it does |
|---|---|---|
| **Build** | on | Off builds no overlay mesh. **Overlay** shapes still stay out of the road surface |
| **Z Offset** | 0.2 cm | Height above the road. Keep it small: a 2 cm lift shows a dark edge about 23 cm wide under a low sun |
| **Overlap Mode** | **Cut** | Where two overlays overlap. **Cut**: the later one cuts the earlier. **Union**: they merge into one piece. **Keep**: both stay (only where they cannot really overlap) |
| **Zone Type Filter** | empty (any) | The zone types an overlay may lie on. It cuts: a stripe across a curb keeps its driving-lane half and loses the sidewalk half |
| **Collision** | **NoCollision** | The overlay mesh's collision profile |

An overlay's material is chosen as for any surface: [Triangulation](/baking/Triangulation.md#output-and-materials).

## When Overlay is not possible

Two cases are built as **Inlay** instead, with a warning in the build log:

- **The fill of a closed road**: it is part of the road surface. A fill typed **Marking** starts as **Surface** and
  leaves a crease under itself: set it to **Inlay** ([Road Zones](/concepts/RoadZones.md#surface-mode)).
- **A shape in a sub group with no road**: there is no road surface to cut it from. Give the shape the road's
  **Sub Group**.

## See also

- [Road Zones and Zone Types](/concepts/RoadZones.md)
- [Decals](/baking/Decals.md)
- [Triangulation](/baking/Triangulation.md)
- [Actors and Grouping](/concepts/ActorsAndGrouping.md#how-to-split)
