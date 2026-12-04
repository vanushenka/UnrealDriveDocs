# The Road Snapshot

Every build stores the built road as data on its MetaRoad actor: the **Road Snapshot**. A build is the **Preview**, a
**Bake** or the **Update** button. PCG, ZoneGraph, the landscape fit and a game read the snapshot instead of the meshes,
so none of them needs a bake.

![A build writes the Road Snapshot onto the MetaRoad actor; PCG, ZoneGraph, the landscape fit and Blueprint projection read it](/img/concepts/road-snapshot-flow.svg)

PCG, ZoneGraph and the landscape fit are {{pro}}; Blueprint projection is in both editions.

## What it holds

The actor keeps one snapshot for each **Sub Group** of its roads, as it builds one mesh for each
([Actors and Grouping](/concepts/ActorsAndGrouping.md)).

| Part | What | Read by |
|---|---|---|
| Lane lines | Three lines a lane (inner edge, center, outer edge), with the lane's zone and direction | [PCG](/integrations/PCG.md) **Get Road Lane Data**, [ZoneGraph](/integrations/ZoneGraph.md), projection |
| Outer contours | The outline of the whole paved area, holes included | **Get Road Boundary**, ZoneGraph, `DistanceToEdge` |
| Surface | The road's own triangles, with the zone of each and the curb lift | **Get Road Surface**, heights in projection, the [landscape fit](/integrations/Landscape.md) in **Generated Mesh** mode |
| Owners | Which lane or junction made each triangle of the surface | **Project To Road** with **Lane From Surface** ticked |
| Curb cuts {{pro}} | Where the [dropped curbs](/attributes/CurbCutAttribute.md) are | `bOnRamp` and `DistanceToCurbCut` of **Project To Road** |

The lane lines, the contours and the curb cuts are always stored. The surface and the owners, a few hundred kilobytes
a road, are stored only when **Use With PCG** is on or the landscape **Fit Mode** is **Generated Mesh** {{pro}}.

Its heights are those of the built surface: ground snapping, the [Cross Section](/attributes/CrossSectionAttribute.md)
gutter and the curb lift included.

## Keeping it up to date

An edit of a road, of a road joined to it, or a move of its actor marks its snapshot **Out of date**. The next build
refreshes it.

| Where | What you see | What you do |
|---|---|---|
| Details → **Snapshot** | **Status**: **Up to date**, **Out of date** or **No data** | **Update** builds the selected actors' snapshots now |
| Viewport, top right | "N road actors are out of date and need to be rebuilt" | **Rebuild** builds every out-of-date road; roads the Preview is rebuilding are left to it |

![The Snapshot category of a MetaRoad actor: the Status row reading Out of date, and the Update button](/img/concepts/road-snapshot-details.png)

An out-of-date snapshot is a warning, not a stop: ZoneGraph still builds from it and logs a warning, and the PCG nodes
mark it `bStale`. Under World Partition the notice counts loaded roads only.

## Settings

**Details → Snapshot** of a MetaRoad actor:

| Option | Default | What it does |
|---|---|---|
| **Use With PCG** | on | Store the surface and the owners: for the [PCG nodes](/integrations/PCG.md) {{pro}}, and for surface heights in projection. Off keeps the level smaller |
| **Use With ZoneGraph** | on | Include this road in the [ZoneGraph](/integrations/ZoneGraph.md) build {{pro}}. Changes nothing stored |
| **Cook Mode** | **Full** | What a packaged game gets: **Full**, everything; **None**, nothing |
| **Surface Storage** | **Persistent** | **Persistent** saves the surface with the level. **Transient Rebuild On Demand** keeps it out of the level file; see the warning below |

The **Road Snapshot** section of the actor's [**Build Settings**](/baking/Triangulation.md) sets the lane lines only:

| Option | Default | What it does |
|---|---|---|
| **Build** | on | Off: the snapshot is never updated |
| **Lane Chord Tolerance (cm2)** | 100 | How far a lane line may leave the true curve. Squared: 100 is 10 cm |
| **Max Lane Segment Length** | 300 | The longest step between two points of a lane line, in cm |

The contours and the surface follow the mesh's [Triangle Size](/baking/Triangulation.md#surface-density).

```{important}
A road with **Transient Rebuild On Demand** loads with no surface, contours or lane edges, and shows as out of date.
ZoneGraph and the boundary nodes get nothing from it until you rebuild it. Use it while authoring, never for a road
you ship. Under a **Generated Mesh** landscape fit the surface is always saved.
```

## In a packaged game

The snapshot ships with the level, as **Cook Mode** says, and nothing in the game can rebuild it: build every road
before you package. The cook warns for each out-of-date road, and for each road with **Cook Mode** **None** that still
has **Use With PCG** or **Use With ZoneGraph** on.

In a game, the PCG nodes {{pro}} and these Blueprint nodes read it:

| Node | Use it for |
|---|---|
| **Make Road Projector**, **Make World Road Projector** | Index a set of roads, or every road in the world. The handle holds a copy, so make it again after roads change |
| **Project** | For a location: the road, lane and zone under it, the surface height, the distance to the paved edge. **Max Distance** defaults to 5000 cm, from the lane's edge |
| **Set Lane From Surface** | Answer with the lane that paved the spot, not the nearest lane's center. Off by default |
| **Is Empty**, **Get Num Roads Without Data** | Why **Project** finds nothing: no roads indexed, or roads with no snapshot |

A road made and built while the game runs gets its own snapshot: see [Runtime Build](/baking/RuntimeBuild.md).

## See also

- [The MetaRoad Workflow](/concepts/Workflow.md)
- [Actors and Grouping](/concepts/ActorsAndGrouping.md)
- [PCG](/integrations/PCG.md), [ZoneGraph](/integrations/ZoneGraph.md), [Landscape](/integrations/Landscape.md)
- [Runtime Build](/baking/RuntimeBuild.md)
