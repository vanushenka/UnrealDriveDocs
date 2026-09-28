# PCG

*(Pro)*

MetaRoad exposes its road network to Unreal's **Procedural Content Generation** framework through ten nodes.
Point them at your road actors and PCG can scatter, mask and dress from the road layout instead of by hand.

```{note}
The whole PCG module is part of the **Pro** edition. The Free edition ships without it, without the engine's
`PCG` and `PCGGeometryScriptInterop` plugin dependencies, and without the sample gallery.
```

## The nodes

Search the palette for *road*. The seven that read the road live under **Spatial**; the three that work on a
generated mesh live under **Dynamic Mesh**.

| Node | Emits | Reach for it when |
|------|-------|-------------------|
| **Get Road Lane Data** | one spline per lane | scattering along or filling a single lane |
| **Get Road Boundary** | one closed spline per built road, plus its holes | masking: subtract the road from a landscape scatter |
| **Get Road Surface** | the built road as a mesh | scattering over the whole paved area |
| **Get Road Features** | crosswalks, island fills, curb and mark lines | telling one part of the surface from another |
| **Get Road Attribute Keys** | one point per key you authored in [Attribute Mode](/editing/AttributeMode.md) | placing signs, signals, anything you marked on the road |
| **Get Road Info** | one row per road: is it built, is it stale | branching on whether the data is usable — and see below |
| **Project To Road** | your points, annotated with the road under them | you already have points and need the road's height, lane and zone |
| **Make Road Patch Mesh** | a patch of the road surface per input point | cutting patches, repairs or puddles out of the road itself |
| **Spawn Road Decal Mesh** | a mesh component per input mesh, set up as a decal | putting a generated mesh **onto** the road — patches, painted areas, repairs |
| **Assign Road Patch Variants** | the same mesh, with each separate patch given one look | making scattered patches differ from each other |

The canonical area recipe is three nodes: **Get Road Surface → Mesh Sampler → Project To Road**. Set the Mesh
Sampler to **Poisson**; *One Point Per Triangle* follows the road's own triangulation, which is deliberately
finer at the kerb, so points pile up along the edges. Tick **Extract Mesh From Input** on the Mesh Sampler
first — until you do it has no input pin at all and fails on its own empty Static Mesh.

Besides height, lane and zone, `Project To Road` answers two things no amount of sampling would find:
`bOnRamp` — the point is inside a [dropped curb](/attributes/CurbCutAttribute.md) — and `DistanceToCurbCut`.
A ramp is far shorter than the spacing a lane is sampled at, so both come from the road's own record of the
cut. Use them to keep bollards and planters clear of a wheelchair ramp.

```{important}
**Column names are written exactly as they appear**, with no spaces — `bOnRamp`, `DistanceToEdge`,
`SectionIndex`. That is the string a Filter or an attribute expression has to match; the spaced-out form a
Details panel would show is not a column name. See [the columns](#the-columns).
```

```{note}
**Distance To Edge measures to the kerb, and the joint between two roads is not one.** A road is built in
scopes — one per actor, or one per sub-group — and each scope's outline is closed, so the seam where two of
them meet used to read as an edge straight across the carriageway. A filter like `DistanceToEdge > 180`
then quietly removed a 360 cm stripe of road at every joint. It no longer does — the node asks whether
the pavement continues on both sides of an outline, so the two roads only have to MEET, not to be
connected. A visible gap between them is a real edge and still reads as one. If you tuned content against
the old behaviour, `Scope Seams Are Edges` (advanced) brings it back.
```

Where lanes overlap — a junction, a merge — tick **Lane From Surface** to have the node report the lane that
actually paved the ground under each point instead of the nearest one that contains it. It is off by default
because it changes which lane about a tenth of a junction's points report, so an existing graph keeps its
scatter until you ask.

## Choosing the roads once

Eight of the ten nodes carry an **Actor Selector** of their own, and configuring the same selection eight times is not the intent.

Put **one** `Get Road Info` in the graph and configure its selector there. On every other road node set
**Actor Filter** to **From Input** — an input pin appears — and wire the roster into it. That is the whole
setup: each node then reads exactly the roads the first one matched.

On the `Get Road *` nodes that pin is **In**; on **Project To Road** and **Make Road Patch Mesh**, whose `In`
already carries your points, it is a separate pin called **Roads**. Both read the same `ActorReference` column, and every road node writes
one, so nothing else needs setting.

<!-- ![One Get Road Info driving three road nodes through their From Input pins](/img/pcg-roads-from-input.png) -->

`Get Road Info` is the natural roster because its columns can be filtered with stock nodes *before* they drive
anything: put a **Filter Data By Attribute** on `bHasSurface` and the rest of the graph only ever sees roads
that can answer a surface query.

```{tip}
Prefer not to run wires? Every selector field is also an override pin, so a single graph parameter on
**Actor Selection Class** or **Actor Selection Tag** drives all eight road nodes.
```

```{warning}
The node holding the selector keeps tracking roads by class, so a road added to the level regenerates the
graph. Nodes fed **From Input** track the specific roads they were handed. Keep exactly one node on a real
selector, at the top of the chain, and everything downstream follows it.
```

## Get Road Lane Data

### Output

| Setting | Default | Meaning |
|---------|---------|---------|
| `Output Type` | `Polygon (closed)` | A closed loop around the lane, from its inner (`Alpha = 0`) and outer (`Alpha = 1`) edges. `Polyline (open)` — one open line along the lane. `Alpha Band (closed strip)` — a strip between `Alpha Min` and `Alpha Max` |
| `Polyline Alpha` | `0.5` | Only for `Polyline`: where the line sits across the lane — `0` = inner edge, `0.5` = centre, `1` = outer edge |
| `Alpha Min` / `Alpha Max` | `0.0` / `1.0` | Only for `Alpha Band`: the two edges of the strip across the lane |
| `Data Source` | `Prefer snapshot` | `Snapshot (built, strict)` reads the **built** road — the [Road Snapshot](/concepts/RoadSnapshot.md) — so heights include the kerb and the cross-section gutter. `Authoring (live)` reads the reference line and works before any build |
| `Orient To Traffic` | off | Turn each point to face the way traffic runs on its lane |
| `Export User Tags` | on | Also write the lane's own attribute values as columns |
| `Attribute Name Prefix` | *(empty)* | Prefix every column this node writes, to keep two sources apart in one graph |

### Choosing which lanes come through

The filters combine — a lane must pass all of them. Leave a filter empty to accept everything.

| Setting | Default | Meaning |
|---------|---------|---------|
| `Zone Struct Filter` | `All` | The kind of surface: `All`, `Driving (FRoadZoneDriving)` or `Sidewalk (FRoadZoneSidewalk)` |
| `Zone Type Filter` | *(empty)* | A list of [Zone Types](/concepts/RoadZones.md#zone-types-project-wide) to accept, e.g. `Parking` + `Bus` |
| `Zone Tags Filter` | *(none)* | A ZoneGraph tag mask; a lane must carry at least one matching tag. Tags come from the lane's `Zone Tags` in [Section Mode](/editing/SectionMode.md) |
| `Sub Group Filter` | *(empty)* | Only lanes in this [sub-group](/concepts/Workflow.md#bake-spline-grouping) |
| `Sub Group Filter Matches None` | off | With a `Sub Group Filter` set, also accept lanes in no sub-group |

```{tip}
Filtering is usually the cheapest way to control a graph: ask for `Sidewalk` lanes when you are scattering
street furniture, rather than generating everywhere and culling later.
```

### Sampling

Lane edges are curves, converted to polylines with the same adaptive sampling the mesh generator uses —
denser through tight curves, sparse on straights.

| Setting | Default | Meaning |
|---------|---------|---------|
| `Max Square Distance From Spline` | `5.0` | Chord tolerance in **cm²** — how far a straight segment may sit from the true curve before it is subdivided |
| `Min Segment Length` | `100.0` | Longest segment in **cm**; a straight lane still gets a point at least this often |

Raise them for a coarse pass over a large city, lower them when the shape of a curve matters. They control
sampling **for PCG** only and never affect the baked road.

## The other road sources

Every source shares three settings: `Sub Group Filter` and `Sub Group Filter Matches None` (as above), and
`Attribute Name Prefix`. What each adds:

| Node | Setting | Default | Meaning |
|------|---------|---------|---------|
| **Get Road Boundary** | `Min Area 2D` | `0.0` | Drop contours smaller than this, in cm2 — kerb slivers and stray rings |
| **Get Road Surface** | `Zone Type Filter` | *(empty)* | Keep only triangles paved with these [Zone Types](/concepts/RoadZones.md#zone-types-project-wide). Empty = the whole paved area |
| | `Merge Scopes` | off | One mesh for the whole selection instead of one per road |
| **Get Road Features** | `Emit Fills` / `Emit Lines` / `Emit Holes` | all on | Which of the three kinds come through. `FeatureKind` says which one each datum is |
| | `Zone Type Filter` | *(none)* | One Zone Type to accept |
| | `Min Area 2D` | `0.0` | As above, for fills |
| | `Resolve Height From Snapshot` | on | Take heights off the built surface rather than the authored curve |
| **Get Road Attribute Keys** | `Descriptor Filter` | *(empty)* | Only keys of these attribute types. Empty = every attribute |
| | `Include Centre Line` | on | Also emit keys authored on the section centre line |
| | `Resolve Height From Snapshot` | on | As above |
| | `Orient To Road` | on | Turn each point to the road's direction at that key |
| | `Export Key Fields` | on | Write the key's own fields as columns, one per property |
| **Get Road Info** | `Warn On Stale` | off | Raise a node warning, not just a `bStale` column, when a road is out of date |

**Get Road Boundary** has two extra output pins: **Holes** (the inner rings on their own) and, on UE 5.7+,
**Polygon** — a `Polygon2D` carrying the outer ring and its holes as one datum, which replaces the usual
outer-minus-holes Difference. **Get Road Surface** has a **Zones** pin: one row per material slot, with
`MaterialId` and `ZoneType`, for colouring or filtering what you scattered.

## Project To Road

Takes your points and annotates each with the road underneath it. Wire the roads into the **Roads** pin, or
give the node its own Actor Selector.

| Setting | Default | Meaning |
|---------|---------|---------|
| `Snap To Surface` | **on** | Move each point onto the built surface. Off leaves the point where it was and only annotates it |
| `Max Distance` | `5000.0` | How far, in cm, a point may sit from the road and still find it — measured from the lane **edge** |
| `Discard Off Road` | off | Drop points that found no road instead of passing them through with `bFound` false |
| `Require Inside Lane` | off | A point outside every lane counts as not found |
| `Require On Surface` | off | The same, for the built surface rather than the lanes |
| `Orient To Road` | off | Turn each point to the road's direction |
| `Orient Upright` | off | With `Orient To Road`: keep the point's up axis vertical instead of following the camber |
| `Smooth Orientation Across Lanes` | off | With `Orient To Road`: blend the direction across a lane boundary instead of flipping at it |
| `Orientation Blend Radius` | `500.0` | How wide that blend is, in cm |
| `Lane From Surface` | off | Report the lane that actually paved the ground, not the nearest centre line — see above |
| `Scope Seams Are Edges` *(advanced)* | off | Treat the joint between two roads as a road edge again, as before 3.3 |
| `Attribute Name Prefix` | *(empty)* | Prefix every column this node writes |

## Make Road Patch Mesh

Cuts a patch of the road out of the road itself — one per input point — and hands them all back as a single
mesh. Feed it points from a scatter, or from `Project To Road`, and it does in one node what otherwise takes
four: an empty mesh, a box per point, a boolean, and a lift.

The patches are made of the road's own triangles, so they follow it exactly: the camber, the cross-section
gutter, and the step at a kerb.

| Setting | Default | Meaning |
|---------|---------|---------|
| `Patch Size` | `300 x 200` | Size in **cm**, before the point's scale. Scale the points to vary it |
| `Overlap Mode` | `Cut` | What happens where two patches overlap — see below |
| `Z Offset` | `0.2` | How far above the road the patch sits, in **cm**. Millimetres, not centimetres — a higher patch throws a rim of shadow |
| `Min Fragment Area` | `0.01` | Slivers smaller than this, in **cm2**, are dropped |
| `Use Reference Z` | *on* | Keeps each patch on the deck its point came from, so a patch on the road under a bridge does not also appear on the bridge |
| `Reference Z Band` | `200.0` | How far from the point's own height the road may be and still count, in **cm** |
| `Zone Type Filter` | *(empty)* | Which zones a patch may be cut from. Empty means the whole paved area — **pavements included** |
| `Material` | *(empty)* | The patch material. Unlike a boolean, a patch here does **not** inherit the road's asphalt |
| `Edge Fade Width` | `20.0` | Fades the patch out over this distance from its own edge, in **cm**. `0` switches the fade off |
| `Fade Channel` | `Red` | Which vertex-colour channel the fade is written to |

**Overlap Mode**

- `Cut` — the later patch wins, the earlier one is cut back. Both keep their own look.
- `Union` — overlapping patches merge into one, and share a single look.
- `Keep` — leave them stacked. Two surfaces at the same height flicker against each other, so choose this
  only when you know they cannot overlap.

Needs the road's surface: switch **Use With PCG** on for the road actor and rebuild.

```{important}
Set `Zone Type Filter`, or patches will appear on the pavement. This node reads the road directly, so unlike
the `Get Road Surface` → boolean route there is nothing upstream that has already excluded the footway. List
the zones you want asphalt patches on — `Driving`, `Parking`, `Shoulder`, `Marking`, `Restricted`,
`Undirected`, `Bus`, `Stop` is what the shipped sample uses.

It **cuts** rather than rejects: a patch that straddles a kerb keeps its carriageway half instead of
disappearing, so a scatter does not develop holes near the edges.
```

```{tip}
Every patch keeps its own identity here, which is what a boolean cannot do. Set `Assign Road Patch Variants`'
**Patch Source** to `Poly Groups` to use it — otherwise a patch that crosses a kerb is dressed as two.
```

```{warning}
`Edge Fade Width` and `Write Vertex Color` on `Assign Road Patch Variants` write the same vertex colours, and
the variants node runs last. Use the fade with the material-slot route, or the colour route without the fade.
```

## Assign Road Patch Variants

Patches cut out of the road all arrive as **one mesh**, so on their own they all look the same. This node
walks that mesh, finds the separate patches in it, and gives each one a look drawn at random from a weighted
list.

| Setting | Meaning |
|---------|---------|
| `Patch Source` | Where one patch ends and the next begins. `Connected Components` is the only thing available after a boolean; set it to `Poly Groups` when the patches came from **Make Road Patch Mesh** |
| `Variants` | The looks to choose from. Each has a `Weight` (relative, `0` means never), a `Color` and a `Material` |
| `Write Vertex Color` | Writes the variant's colour into the mesh. Use **one** material that reads Vertex Color and varies itself |
| `Write Random To Alpha` | Puts a per-patch random `0..1` in the alpha — for wear, texture rotation, a blend |
| `Assign Material IDs` | Gives each patch its variant's material slot. Still one component, with one draw section per variant |
| `Collapse Material IDs` | Puts every patch on slot 0, so a single patch material covers them all |
| `Seed` | Change it to reshuffle which patch got what |

The two routes are independent — you can use either, or both.

```{tip}
Leave `Collapse Material IDs` on when using the colour route. A patch inherits the **road's** zone material
IDs, so without it one batch of patches is spread across the asphalt, sidewalk and marking slots, and a
single patch material has to be repeated into every one of them to take effect.
```

```{note}
With `Patch Source` on `Connected Components`, two patches whose boxes overlapped are **one** patch and get
one look — they are one piece of surface after the boolean — while a patch crossing a kerb arrives as **two**.
Raise the Mesh Sampler's Poisson radius to keep them apart, or build the patches with
**Make Road Patch Mesh** and switch this to `Poly Groups`, where each patch is whatever you asked for.

The look is tied to **where** a patch is, not to the order it was found in, so adding one patch does not
change the others.
```

For two or three looks you do not need this node at all: split the points with the stock **Random Choice**
and give each branch its own boolean and its own spawner with its own material.

## Spawn Road Decal Mesh

The engine's **Spawn Dynamic Mesh** gives you no way to reach the component it creates, so a mesh you lay on
the road arrives with the settings of a wall: it casts a shadow, it collides, and it keeps whatever material
the geometry came with. This node is the same spawner with those settings exposed — and defaulted the other
way.

| Setting | Default | Meaning |
|---------|---------|---------|
| `Cast Shadow` | *off* | A decal lying a little above the road throws a hard rim of shadow at a low sun — the single biggest reason a patch looks like it is floating |
| `Enable Collision` | *off* | Nothing drives on paint |
| `Receives Decals` | *off* | Keeps other decals from landing on top and giving it away as a separate object |
| `Override Materials` | *(empty)* | Per slot; an empty entry keeps the material the mesh already had |
| `Translucency Sort Priority` | `0` | Draw order, if the material is translucent |

```{tip}
A mesh cut out of the road by a **boolean** inherits the road's material, so it is the same asphalt as its
surroundings until you set `Override Materials`. That, not the shadow, is usually why a generated patch is
invisible. A patch from **Make Road Patch Mesh** carries its own `Material` instead, so set it there.
```

```{warning}
The component is reused between generations, and it is identified by the mesh and the target actor — not by
these settings. Two spawners fed the **same** mesh onto the same actor share one component, and the one that
runs last wins. Give each its own mesh or its own target actor.
```

## The columns

What each node writes, spelled exactly as a filter has to match it. Every source also writes `ActorReference`
and `SubGroup`, which is what makes one selection drive the whole graph.

| Node | Columns |
|------|---------|
| **Get Road Lane Data** | per lane: `SplineRef` `SectionIndex` `LaneIndex` `ZoneType` `ZoneStruct` `ZoneTags` `bForward` `bSkipGen` `Label` `StartS` `EndS` `LaneLength` `MeanWidth` `Source` `Seed` — per point: `SOffset` `Alpha` `ROffset` `Width` `Up` `Fwd` `ZoneTypeAtS` `MaxSpeed` `Height` |
| **Get Road Boundary** | `BoundaryIndex` `bIsHole` `ParentIndex` `Area2D` `Perimeter` `Revision` `bStale` `Source` `Seed` |
| **Get Road Surface** | `Revision` `bStale` `Source` `NumTriangles`; on the **Zones** pin `MaterialId` `ZoneType` |
| **Get Road Features** | `FeatureKind` (`Fill` / `Line` / `Hole`) `ComponentRef` `bClosed` `ZoneType` `ZoneStruct` `Area2D` `Perimeter` `Source`; per point `SOffset` `Height` |
| **Get Road Attribute Keys** | `SplineRef` `SectionIndex` `LaneIndex` `Descriptor` `KeyIndex` `SOffset` `KeyAlpha`, plus one column per field of the key itself |
| **Get Road Info** | `bHasData` `bStale` `Revision` `NumSplines` `NumLanes` `NumBoundaries` `bHasSurface` `BoundsMin` `BoundsMax` |
| **Project To Road** | `bFound` `bInsideLane` `bInsideSurface` `SplineRef` `SectionIndex` `LaneIndex` `SOffset` `ROffset` `Alpha` `Width` `ZoneType` `ZoneStruct` `bForward` `Height` `Distance2D` `Fwd` `DistanceToEdge` `bOnRamp` `DistanceToCurbCut`; with the surface also `bOnEmittedSurface` `SurfaceZoneType` `SurfaceNormal` `Slope` |

```{tip}
`Seed` is a **stable** per-lane, per-contour seed: it depends on where the lane is, not on the order roads were
processed. Wire it into a sampler's Seed override and editing one road stops re-rolling the props on every
other road. Nothing does it for you.
```

## See also

- [The Road Snapshot](/concepts/RoadSnapshot.md) — what the road nodes read, and how to keep it up to date.
- [Road Model](/concepts/RoadModel.md) — what a lane is, and what `Alpha` means across its width.
- [Road Zones](/concepts/RoadZones.md) — the zone types and tags the filters work on.
- [ZoneGraph](/integrations/ZoneGraph.md) — the other route from a MetaRoad network into runtime data.
