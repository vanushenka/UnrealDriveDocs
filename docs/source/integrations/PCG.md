# PCG {{pro}}

```{note}
Ten MetaRoad nodes: search the PCG graph palette for *road*. Seven read roads (**Spatial**); three work on a generated
mesh (**Dynamic Mesh**). Samples: the level **PCG** and 29 graphs in `/MetaRoad/MetaRoad/Samples`.
```

The nodes let Unreal's Procedural Content Generation (PCG) place content from your roads. They read the
[Road Snapshot](/concepts/RoadSnapshot.md): build the roads, no bake is needed.

![The PCG sample level in the Preview view: rows of short sample roads, each labeled with its graph, Street lights, Kerb litter and Zone furniture in front, Roadside trees behind](/img/integrations/pcg-sample-level.png)

## The nodes

| Node | Gives you |
|---|---|
| **Get Road Lane Data** | A spline per lane, to scatter along or fill |
| **Get Road Boundary** | A closed spline per built road, with its holes: take the road out of a scatter |
| **Get Road Surface** | The built road as a mesh, to scatter over |
| **Get Road Features** | Crosswalks, island fills, curb and mark lines |
| **Get Road Attribute Keys** | A point per key set in [Attribute Mode](/editing/AttributeMode.md): signs, signals |
| **Get Road Info** | A row per road: built, out of date; for choosing the roads once (below) |
| **Project To Road** | Your points, with the height, lane and road zone under each |
| **Make Road Patch Mesh** | A patch of road surface per point, as one mesh: repairs, puddles, paint |
| **Assign Road Patch Variants** | A look per patch |
| **Spawn Road Decal Mesh** | A mesh component set up to lie on the road |

To cover an area, wire **Get Road Surface → Mesh Sampler → Project To Road**. On the **Mesh Sampler**:

1. Tick **Extract Mesh From Input**: its input pin appears.
2. Pick **Poisson**. One point per triangle crowds the curb, where the triangles are finer.

**Project To Road** also gives `bOnRamp` (on a [curb cut](/attributes/CurbCutAttribute.md)) and `DistanceToCurbCut`:
use them to keep bollards off a wheelchair ramp.

```{important}
**Column names have no spaces:** `bOnRamp`, `DistanceToEdge`, `SectionIndex`. Type them exactly in a **Filter Data By
Attribute** or an expression. [The columns](#the-columns) lists what each node writes.
```

## Choosing the roads once

Eight nodes have an **Actor Selector** of their own. Set it up on one **Get Road Info** only:

1. Configure its selector to find your roads.
2. On every other road node, set **Actor Filter** to **From Input**.
3. Wire **Get Road Info** into the pin that appears: **In** on the **Get Road** nodes, **Roads** on **Project To Road**
   and **Make Road Patch Mesh**.

![One Get Road Info node driving three road nodes through their From Input pins](/img/integrations/pcg-roads-from-input.png)

To drive the others with some of the roads, filter the rows of **Get Road Info** first: `bHasSurface`, `bStale`,
`SubGroup`. Leave its **Attribute Name Prefix** empty: the other nodes read its `ActorReference` column by that name.
Instead of steps 1-3, you can also drive the **Actor Selection Tag** pin of all eight nodes from one graph parameter.

```{warning}
Keep one node on a real selector, at the top: it regenerates the graph when a road is added. Nodes fed **From Input**
miss new roads.
```

## Options

### Get Road Lane Data

| Option | Default | What it does |
|---|---|---|
| **Data Source** | **Prefer snapshot** | **Snapshot (built, strict)**: heights with curb and gutter. **Authoring (live)**: the reference line, before a build. **Prefer snapshot**: snapshot, else authoring (logged) |
| **Output Type** | **Polygon (closed)** | A loop round the lane; **Polyline (open)** at **Polyline Alpha**; **Alpha Band (closed strip)** from **Alpha Min** to **Alpha Max** |
| **Polyline Alpha** | 0.5 | Across the lane: 0 inner edge, 0.5 center, 1 outer edge |
| **Alpha Min** / **Alpha Max** | 0 / 1 | The strip's edges |
| **Orient To Traffic** | off | An open line runs the way traffic drives |
| **Zone Struct Filter** | **All** | **Driving (FRoadZoneDriving)**: flat surfaces. **Sidewalk (FRoadZoneSidewalk)**: behind a curb |
| **Zone Type Filter** | empty | [Road zones](/concepts/RoadZones.md) to accept; empty takes all |
| **Zone Tags Filter** | none | Tags a lane must carry one of (**Zone Tags**, [Section Mode](/editing/SectionMode.md)) |
| **Sub Group Filter** | empty | Only this [Sub Group](/concepts/ActorsAndGrouping.md#how-to-split); empty takes all |
| **Sub Group Filter Matches None** | off | Empty **Sub Group Filter** means "no sub group" |
| **Max Square Distance From Spline** | 5 cm² | How far a straight piece may leave the curve |
| **Min Segment Length** | 100 cm | A point at least this often, even on a straight |
| **Export User Tags** | on | The lane's own tags as columns |
| **Legacy Tags** | on | Also the string tags `<ZoneType>` and `RoadLane_<Spline>_<Section>_<Lane>` |
| **Attribute Name Prefix** | empty | Put before every column this node writes |

A lane must pass every filter.

```{tip}
Wire the `Seed` column into a sampler's **Seed**: it follows where a lane is, so editing one road leaves the props of
other roads alone.
```

### The other Get Road nodes

Each also has **Sub Group Filter**, **Sub Group Filter Matches None** and **Attribute Name Prefix**.

| Node | Option | Default | What it does |
|---|---|---|---|
| **Get Road Boundary** | **Min Area 2D** | 0 | Drop smaller outlines, in cm² |
| **Get Road Surface** | **Zone Type Filter** | empty | Only triangles of these road zones |
| | **Merge Scopes** | off | One mesh for the whole selection |
| **Get Road Features** | **Emit Fills** / **Emit Lines** / **Emit Holes** | on | Which kinds come out (`FeatureKind`) |
| | **Zone Type Filter**, **Min Area 2D** | none, 0 | As above |
| | **Resolve Height From Snapshot** | on | Heights from the built surface |
| **Get Road Attribute Keys** | **Descriptor Filter** | empty | Only these attribute types |
| | **Include Centre Line** | on | Also keys on the section's center lane |
| | **Resolve Height From Snapshot**, **Orient To Road**, **Export Key Fields** | on | Height from the built road; turn to the road; a column per key field |
| **Get Road Info** | **Warn On Stale** | off | A node warning for a road out of date, besides `bStale` |

Pins: **Get Road Boundary** and **Get Road Features** have **Holes**. On UE 5.7 and later **Get Road Boundary** also has
**Polygon**: outline and holes as one `Polygon2D`. **Get Road Surface** has **Zones**: a row per material slot, with
`MaterialId` and `ZoneType`.

### Project To Road

| Option | Default | What it does |
|---|---|---|
| **Snap To Surface** | on | Move points onto the built surface. Off only annotates |
| **Max Distance** | 5000 cm | How far from a lane's edge a point finds the road |
| **Discard Off Road** | off | Drop points with no road; else `bFound` is false |
| **Require Inside Lane** / **Require On Surface** | off | Outside every lane, or off the surface, counts as not found |
| **Orient To Road** | off | Turn points to the road's direction |
| **Orient Upright** | off | With **Orient To Road**: upright on a banked road |
| **Smooth Orientation Across Lanes** | off | With **Orient To Road**: blend across lane borders over **Orientation Blend Radius** (500 cm) |
| **Lane From Surface** | off | The lane that paved the spot, not the nearest; matters in junctions |
| **Scope Seams Are Edges** (advanced) | off | Count the joint between two roads as an edge |

`DistanceToEdge` measures to the curb. Where two roads meet, the joint is not an edge; a visible gap is.

### Make Road Patch Mesh

Needs **Use With PCG** on and a built road. Patches follow the road's camber and curb.

| Option | Default | What it does |
|---|---|---|
| **Patch Size** | 300 × 200 cm | Before the point's scale |
| **Overlap Mode** | **Cut** | **Cut**: the later cuts the earlier. **Union**: they merge. **Keep**: stacked, flickering |
| **Z Offset** | 0.2 cm | Height above the road |
| **Use Reference Z** / **Reference Z Band** | on / 200 cm | Cut only from the point's own deck: a patch under a bridge stays off it |
| **Zone Type Filter** | empty | Road zones a patch may be cut from |
| **Material** | none | The patch's own material. Empty gives the engine's default gray, not the asphalt |
| **Edge Fade Width** / **Fade Channel** | 20 cm / **Red** | Edge fade into a vertex color; 0 turns it off |
| **Min Fragment Area** (advanced) | 0.01 cm² | Drop smaller slivers |

```{important}
Set **Zone Type Filter** to the carriageway's road zones, or patches land on the sidewalk. The sample graph
`PCG_UseCase_RoadPatches_V3` takes **Driving**, **Parking**, **Shoulder**, **Marking**, **Restricted**, **Undirected**,
**Bus** and **Stop**. A patch across a curb keeps its carriageway half.
```

### Assign Road Patch Variants

| Option | Default | What it does |
|---|---|---|
| **Patch Source** | **Connected Components** | **Poly Groups** after **Make Road Patch Mesh**; after a mesh boolean (a cut), only the default works |
| **Variants** | none | The looks: **Weight** (0 never), **Color**, **Material** |
| **Write Vertex Color** | on | The variant's color, for one material that reads it |
| **Write Random To Alpha** | on | A random 0 to 1 per patch in the alpha |
| **Assign Material IDs** | off | Each patch on its variant's material slot |
| **Collapse Material IDs** | on | Every patch on slot 0; keep on with **Write Vertex Color** |
| **Seed** | -- | Change it to reshuffle the looks |

With **Connected Components**, two overlapping patches get one look, and a patch across a curb gets two. After **Make
Road Patch Mesh**, pick **Poly Groups**: one look per patch.

A patch keeps its look when others are added. **Write Vertex Color** overwrites the **Edge Fade Width** fade: use one.

### Spawn Road Decal Mesh

The engine's **Spawn Dynamic Mesh** set up for a mesh lying on a road.

| Option | Default | What it does |
|---|---|---|
| **Cast Shadow** | off | A shadow rim makes a patch look like it floats |
| **Enable Collision** | off | Collision on the mesh |
| **Receives Decals** | off | Decals land on the mesh |
| **Override Materials** | empty | Per slot. A mesh cut from the road keeps the asphalt until you set it |
| **Translucency Sort Priority** | 0 | Draw order of a translucent material |

```{warning}
Two spawners fed the same mesh onto the same target actor share one component: the last one wins. Give each its own
mesh or target actor.
```

## The columns

A filter must match these names exactly, with the node's **Attribute Name Prefix** in front. Every node that reads roads also
writes `ActorReference` and `SubGroup`.

```{dropdown} Columns by node
| Node | Columns |
|---|---|
| **Get Road Lane Data** | Per lane: `SplineRef` `SectionIndex` `LaneIndex` `ZoneType` `ZoneStruct` `ZoneTags` `bForward` `bSkipGen` `Label` `StartS` `EndS` `LaneLength` `MeanWidth` `Source` `Seed`. Per point: `SOffset` `Alpha` `ROffset` `Width` `Up` `Fwd` `ZoneTypeAtS` `MaxSpeed` `Height`. With **Export User Tags**, a column per lane tag; a tag named like a column above gets `Tag_` in front |
| **Get Road Boundary** | `BoundaryIndex` `bIsHole` `ParentIndex` `Area2D` `Perimeter` `Revision` `bStale` `Source` `Seed` |
| **Get Road Surface** | `Revision` `bStale` `Source` `NumTriangles`. On **Zones**: `MaterialId` `ZoneType` |
| **Get Road Features** | `FeatureKind` (`Fill`, `Line` or `Hole`) `ComponentRef` `bClosed` `ZoneType` `ZoneStruct` `Area2D` `Perimeter` `Source`. Per point: `SOffset` `Height` |
| **Get Road Attribute Keys** | `SplineRef` `SectionIndex` `LaneIndex` `Descriptor` `KeyIndex` `SOffset` `KeyAlpha`. With **Export Key Fields**, a column per field of the key |
| **Get Road Info** | `bHasData` `bStale` `Revision` `NumSplines` `NumLanes` `NumBoundaries` `bHasSurface` `BoundsMin` `BoundsMax` |
| **Project To Road** | `bFound` `bInsideLane` `bInsideSurface` `SplineRef` `SectionIndex` `LaneIndex` `SOffset` `ROffset` `Alpha` `Width` `ZoneType` `ZoneStruct` `bForward` `Height` `Distance2D` `Fwd` `DistanceToEdge` `bOnRamp` `DistanceToCurbCut`. Filled only where the road keeps its surface (**Use With PCG**): `bOnEmittedSurface` `SurfaceZoneType` `SurfaceNormal` `Slope` |
```

## See also

- [The Road Snapshot](/concepts/RoadSnapshot.md)
- [Roads](/concepts/RoadModel.md): what `Alpha` means across a lane.
- [Road Zones and Zone Types](/concepts/RoadZones.md)
- [Zone Graph](/integrations/ZoneGraph.md)
