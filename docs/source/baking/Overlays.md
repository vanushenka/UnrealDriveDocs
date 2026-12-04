# Overlays and Surface Mode

Paint on a road is not the road. **Surface Mode** says how deep a filled shape sits in the road, and the **Overlays**
layer builds the shapes that sit on top: crosswalk stripes, chevrons, stamped arrows. They are cut out of the finished
road surface and laid just above it.

![The same crosswalk in wireframe as Surface and as Overlay: as Surface the stripes split the lane edges, as Overlay the lane edges stay whole under them](/img/bake/overlays-surface-modes.png)

## Surface Mode

| Mode | The shape | For |
|---|---|---|
| **Surface** | Is the road there: it is woven into the road mesh and sets the height of the vertices it shares | carriageway, pavement, a refuge island, a raised platform |
| **Inlay** | Is woven into the road mesh but never sets its height | a stop line that must follow the asphalt without a crease under it |
| **Overlay** | Is laid on top and never enters the road mesh: it splits no lane edge and adds no vertex there, so it may cross a curb, a lane boundary or a zone boundary | crosswalks, arrows, hatching, chevrons |

**Overlay** is also the cheaper one: a crosswalk woven into the road adds a vertex wherever a stripe crosses a lane edge.

### Where it is set

Surface Mode belongs to the shape, not to its zone type.

| Shape | Where | Default |
|---|---|---|
| [Crosswalk](/create-tools/DrawCrosswalkTool.md) {{pro}} | `Surface Mode` on the crosswalk | **Overlay** |
| [Mark spline](/create-tools/MarkSplineTool.md) {{pro}}, chevrons | `Surface Mode` in the **Chevron Profile** group | **Overlay** |
| The fill of a [closed road](/concepts/ClosedLoopSpline.md) | `Surface Mode` in the **Looped Road Zone** group | **Surface** |
| [Polygon Profile](/profiles/PolygonProfile.md) shapes {{pro}}: stamps and the [Polygon attribute](/attributes/PolygonAttribute.md) | `Surface Mode` on the polygon, in the asset | **Overlay** |
| A Blueprint fill | `Surface Mode` on its polygon data | **Surface** |
| Lanes and sidewalks | -- | always **Surface** |

## The Overlays layer

The settings are the **Overlays** section of the actor's
[build settings](/baking/Triangulation.md#where-to-find-these-settings). The layer is its own mesh.

| Property | Default | What it does |
|---|---|---|
| `Build` | on | Off builds no overlay mesh. **Overlay** shapes still stay out of the road surface |
| `Z Offset` | 0.2 cm | How far the overlay is lifted. Keep it small: a 2 cm lift casts a 23 cm dark rim under a low sun |
| `Overlap Mode` | **Cut** | Where two overlays overlap: **Cut**, the later one wins and cuts the earlier; **Union**, they merge into one piece; **Keep**, they stay on top of each other (only where they cannot really overlap) |
| `Zone Type Filter` | empty (any) | The zone types an overlay may lie on. It cuts: a stripe across a curb keeps its carriageway half and loses the sidewalk half |
| `Collision` | **NoCollision** | The overlay mesh's collision profile |

An overlay takes its zone type's **Mesh Material**, or the actor's **Override Materials** in the **Triangulation**
section ([Texturing](/baking/Texturing.md#lane-materials)).

## When Overlay is not possible

Two cases are built as **Inlay** instead, with a warning in the build log:

- **The fill of a closed road.** It is built as part of the road surface.
- **A shape in a sub group with no road.** There is no road surface to cut it from. Put the shape in the road's
  **Sub Group**.

A closed road's fill typed **Marking** starts as **Surface** and raises a crease under itself: set it to **Inlay**
([Road Zones](/concepts/RoadZones.md#surface-mode)).

## See also

- [Road Zones and Zone Types](/concepts/RoadZones.md)
- [Decals](/baking/Decals.md): a different layer, despite the name
- [Triangulation](/baking/Triangulation.md)
- [Actors and Grouping](/concepts/ActorsAndGrouping.md#how-to-split)
