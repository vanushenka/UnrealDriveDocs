# The Road Snapshot

Every build of a road — the live **Preview**, a **Bake**, the **Update** button — also stores a compact description
of the **built** road on the `AMetaRoad` actor: the **Road Snapshot**. It is the road *as data*: where the lanes and
the edges actually are on the finished surface, heights included. Blueprint's road projection reads it, and so do ZoneGraph, the PCG nodes and the landscape
fit, which are Pro. None of them read the meshes, and none of them need a bake.

```{image} /img/road-snapshot-flow.svg
:align: center
:width: 640px
:alt: Every build of a road writes the Road Snapshot onto the road actor; ZoneGraph, the PCG nodes, the landscape fit and Blueprint projection read it
```

## What it holds

One snapshot per [generation unit](/concepts/Workflow.md#bake-spline-grouping) — the road actor and each of its
sub-groups:

| Channel | What | Read by |
|---------|------|---------|
| **Lane lines** | Three lines per lane — inner edge, center, outer edge — with the lane's zone, direction and offset along the road | [Get Road Lane Data](/integrations/PCG.md), [ZoneGraph](/integrations/ZoneGraph.md), Project To Road |
| **Outer contours** | The outline of the whole paved area, holes included — one ring for a whole junction | Get Road Boundary, ZoneGraph, `Distance To Edge` |
| **Surface** | The road's own triangulation, with the zone of every triangle and the curb lift | Get Road Surface, heights in Project To Road, the [Generated Mesh landscape fit](/integrations/Landscape.md#fit-mode) |
| **Owners** | Which lane, junction interior or feature actually paved each triangle — the build's own answer, not a guess from the nearest center line | Project To Road, with `Lane From Surface` ticked |
| **Curb cuts** *(Pro)* | Where the [dropped curbs](/attributes/CurbCutAttribute.md) are and how far each reaches along the road | `On Ramp` and `Distance To Curb Cut` in Project To Road |

The lane lines and the contours are always stored, and so are the curb cuts *(Pro)* — they are a handful of numbers per
road. The surface and the owners are stored when the actor declares a reader for them — `Use With PCG` (on by
default) or `Fit Mode = Generated Mesh` *(Pro)* — because it is the big part: a few hundred kilobytes per road.
ZoneGraph is not one of them: it reads the lane lines and the contours, which every snapshot carries.

```{note}
Heights come from the **built** surface: ground snapping, the [cross-section gutter](/attributes/CrossSectionAttribute.md),
overlap blending and the curb lift are all in them. That is why the readers use the snapshot rather than the
spline: the spline knows none of that.
```

## Keeping it up to date

Any edit to the road marks its snapshot **out of date**; so does moving the actor, and so does connecting or
disconnecting a spline — which stales **both** roads. Editing one road also stales every road connected to it,
because they share the surface along the joint. It is refreshed by the next Preview rebuild, by a Bake, or on
demand:

- **Per road** — select the actor → **Details → Snapshot**. The **Status** row reads *Up to date*, *Out of date* or
  *No data*; **Update** rebuilds it now.
- **Whole level** — a notice at the top right of the viewport, *N road actors are out of date*, with a
  **Rebuild** button. Roads currently rebuilding in the Preview are not counted.

<!-- ![The Snapshot category of a road actor, with its status row and the Update button](/img/snapshot-details.png) -->

<!-- ![The out-of-date notice at the top right of the viewport, with its Rebuild button](/img/snapshot-out-of-date-notice.png) -->

Out of date is a warning, not a stop: ZoneGraph still builds from a stale road (with a warning in the log) and
the PCG nodes report it per road (`bStale`), so nothing goes dark while you edit.

The **Road Snapshot** section of the road's [build settings](/baking/Triangulation.md#where-to-find-these-settings)
tunes the lane lines only:

| Property | Default | Meaning |
|----------|---------|---------|
| `Build` | on | Off = the stored snapshot is never updated, and the road leaves the out-of-date notice |
| `Lane Chord Tolerance (cm2)` | 100 | How far a lane line may leave the true curve before a point is added — **squared**, so 100 is 10 cm |
| `Max Lane Segment Length` | 300 cm | Longest stretch between two points of a lane line. Anything narrower than this along the lane — a curb cut is about 200 cm — falls between points and is not in the lane lines |

The contours and the surface come from the mesh itself, so their density is
[Triangle Size](/baking/Triangulation.md#surface-density).

## Settings on the road actor

**Details → Snapshot**:

| Property | Default | Meaning |
|----------|---------|---------|
| `Use With PCG` | on | Store the surface for the [PCG nodes](/integrations/PCG.md) *(Pro)* |
| `Use With ZoneGraph` | on | Include this road in the [ZoneGraph](/integrations/ZoneGraph.md) build *(Pro)*. Purely a gate on the export — storage is unaffected |
| `Cook Mode` | `Full` | What a packaged game gets: `Full` — everything, or `None` — nothing. A game cannot rebuild it |
| `Surface Storage` | `Persistent` | `Persistent` saves the surface in the level. `Transient Rebuild On Demand` rebuilds it each editor session instead — smaller `.umap`, but the road loads **without its contours** (nothing for ZoneGraph or the exclusion mask) and shows as out of date until rebuilt. Suits a road being authored, not one being shipped. Ignored under `Fit Mode = Generated Mesh` |

## In a packaged game

The snapshot ships with the level (per `Cook Mode`) and nothing in the game can rebuild it — build every road
before you package. The cook warns per road if you do not: once for an out-of-date snapshot, and once for
`Cook Mode = None` on a road that still declares a reader.

In the game it is read by the PCG nodes *(Pro)* and by Blueprint. **Make Road Projector** (a set of roads) or
**Make World Road Projector** (every road in the world) builds a handle; **Project** then answers, for a location,
which road, lane and zone is under it, the surface height there and the distance to the edge of the pavement —
within `Max Distance` (5000 cm), measured from the lane edge.

| Node | Use it for |
|------|------------|
| `Make Road Projector` / `Make World Road Projector` | Build the handle. It holds a **copy** of the geometry, so rebuild it after the roads change |
| `Project` | The query above |
| `Set Lane From Surface` | Report the lane the build actually paved a spot with, instead of the nearest center line. Off by default — see [Project To Road](/integrations/PCG.md) for what changes |
| `Is Empty` / `Get Num Roads Without Data` | Why `Project` always returns not-found: no roads indexed, or roads with no committed snapshot |

<!-- ![Make Road Projector feeding Project in a Blueprint graph](/img/road-projector-bp.png) -->

A road **created at runtime** gets its own snapshot when it is built — see
[Building Roads at Runtime](/baking/RuntimeBuild.md).

## See also

- [The MetaRoad Workflow](/concepts/Workflow.md) — where the snapshot sits in Create → Edit → Bake.
- [PCG](/integrations/PCG.md), [ZoneGraph](/integrations/ZoneGraph.md), [Landscape](/integrations/Landscape.md) —
  the readers.
- [Building Roads at Runtime](/baking/RuntimeBuild.md) — a snapshot produced in a running game.
