# PCG {{pro}}

```{note}
Ten MetaRoad nodes in the PCG graph editor's palette: search for *road*. Seven read roads and sit under **Spatial**;
three work on a generated mesh and sit under **Dynamic Mesh**. Samples, in `/MetaRoad/MetaRoad/Samples`: the level
**PCG** and 29 graphs in the folder of the same name.
```

The nodes feed Unreal's Procedural Content Generation with your roads: scatter, mask and dress from the road layout
instead of by hand. They read the [Road Snapshot](/concepts/RoadSnapshot.md), so no bake is needed.

![The PCG sample level: street lights along the sidewalks, trees beside the road, patches and puddles on the asphalt](/img/integrations/pcg-sample-level.png)

## The nodes

| Node | Gives | Use it for |
|---|---|---|
| **Get Road Lane Data** | A spline per lane | Scattering along one lane, or filling it |
| **Get Road Boundary** | A closed spline per built road, with its holes | Masking: take the road out of a landscape scatter |
| **Get Road Surface** | The built road as a mesh | Scattering over the whole paved area |
| **Get Road Features** | Crosswalks, island fills, curb and mark lines | Telling one part of the surface from another |
| **Get Road Attribute Keys** | A point per key set in [Attribute Mode](/editing/AttributeMode.md) | Signs, signals, anything you marked on the road |
| **Get Road Info** | A row per road: built or not, out of date or not | Choosing the roads once (below) |
| **Project To Road** | Your points, with the road under each | Height, lane and road zone of points you already have |
| **Make Road Patch Mesh** | A patch of the road surface per point, as one mesh | Repairs, puddles, painted areas cut from the road |
| **Assign Road Patch Variants** | The same mesh, a look per patch | Making patches differ |
| **Spawn Road Decal Mesh** | A mesh component set up to lie on the road | Putting a generated mesh onto the road |

**Get Road Surface → Mesh Sampler → Project To Road** covers an area. On the **Mesh Sampler**, tick **Extract Mesh From
Input** first: until then it has no input pin. Pick **Poisson**: one point per triangle crowds the curb, where the road's
triangles are finer.

**Project To Road** also answers `bOnRamp` (inside a [dropped curb](/attributes/CurbCutAttribute.md)) and
`DistanceToCurbCut`. Use them to keep bollards off a wheelchair ramp.

```{important}
**Column names have no spaces:** `bOnRamp`, `DistanceToEdge`, `SectionIndex`. A Filter or an attribute expression must
match them exactly. See [the columns](#the-columns).
```

## Choosing the roads once

Eight nodes have an **Actor Selector** of their own. Set it up on one **Get Road Info** only:

1. Configure its selector to find your roads.
2. On every other road node, set **Actor Filter** to **From Input**.
3. Wire **Get Road Info** into the pin that appears: **In** on the **Get Road** nodes, **Roads** on **Project To Road**
   and **Make Road Patch Mesh**.

![One Get Road Info node driving three road nodes through their From Input pins](/img/integrations/pcg-roads-from-input.png)

A **Filter Data By Attribute** on `bHasSurface` after **Get Road Info** keeps roads with no surface out of the graph.
Every selector field is also an override pin, so one graph parameter on **Actor Selection Tag** can drive all eight
nodes instead.

```{warning}
Keep one node on a real selector, at the top. That node tracks roads by class, so a road added to the level regenerates
the graph; nodes fed **From Input** track only the roads they were handed.
```

## Options

### Get Road Lane Data

| Option | Default | What it does |
|---|---|---|
| **Data Source** | **Prefer snapshot** | **Snapshot (built, strict)**: the built road, heights with the curb and the gutter. **Authoring (live)**: the reference line, works before a build, heights at the reference line. **Prefer snapshot** falls back to authoring and says so in the log |
| **Output Type** | **Polygon (closed)** | **Polygon (closed)**: a loop round the lane. **Polyline (open)**: a line along it at **Polyline Alpha**. **Alpha Band (closed strip)**: a strip between **Alpha Min** and **Alpha Max** |
| **Polyline Alpha** | 0.5 | Across the lane: 0 inner edge, 0.5 center, 1 outer edge |
| **Alpha Min** / **Alpha Max** | 0 / 1 | The strip's two edges across the lane |
| **Orient To Traffic** | off | An open line runs the way traffic drives |
| **Zone Struct Filter** | **All** | **Driving (FRoadZoneDriving)**: flat surfaces only. **Sidewalk (FRoadZoneSidewalk)**: surfaces behind a curb only |
| **Zone Type Filter** | empty | [Road zones](/concepts/RoadZones.md) to accept; empty takes all |
| **Zone Tags Filter** | none | A lane must carry one of these tags ([Section Mode](/editing/SectionMode.md), **Zone Tags**) |
| **Sub Group Filter** | empty | Only lanes of this [Sub Group](/concepts/ActorsAndGrouping.md#how-to-split); empty takes all |
| **Sub Group Filter Matches None** | off | Makes an empty **Sub Group Filter** mean "no sub group" |
| **Max Square Distance From Spline** | 5 cm² | How far a straight piece may leave the curve. Lower follows curves closer |
| **Min Segment Length** | 100 cm | A straight lane still gets a point at least this often |
| **Export User Tags** | on | Write the lane's own tags as columns |
| **Legacy Tags** | on | Also write the string tags `<ZoneType>` and `RoadLane_<Spline>_<Section>_<Lane>` |
| **Attribute Name Prefix** | empty | Put before every column this node writes |

The filters combine: a lane must pass them all. The sampling options are for PCG only; they never change the mesh.

### The other Get Road nodes

Each also has **Sub Group Filter**, **Sub Group Filter Matches None** and **Attribute Name Prefix**.

| Node | Option | Default | What it does |
|---|---|---|---|
| **Get Road Boundary** | **Min Area 2D** | 0 | Drop outlines smaller than this, in cm², such as slivers at the curb |
| **Get Road Surface** | **Zone Type Filter** | empty | Keep only triangles of these road zones |
| | **Merge Scopes** | off | One mesh for the whole selection, not one per road |
| **Get Road Features** | **Emit Fills** / **Emit Lines** / **Emit Holes** | on | Which kinds come out; `FeatureKind` says which each is |
| | **Zone Type Filter**, **Min Area 2D** | none, 0 | As above |
| | **Resolve Height From Snapshot** | on | Heights from the built surface, not the curve |
| **Get Road Attribute Keys** | **Descriptor Filter** | empty | Only keys of these attribute types |
| | **Include Centre Line** | on | Also keys on the section's center line |
| | **Resolve Height From Snapshot**, **Orient To Road**, **Export Key Fields** | on | Height from the built road; turn to the road; a column per field of the key |
| **Get Road Info** | **Warn On Stale** | off | A node warning, not only the `bStale` column, for a road out of date |

**Get Road Boundary** and **Get Road Features** have a **Holes** pin. On UE 5.7 and later **Get Road Boundary** also has
**Polygon**: the outline and its holes as one `Polygon2D`. **Get Road Surface** has a **Zones** pin: a row per material
slot, with `MaterialId` and `ZoneType`.

### Project To Road

| Option | Default | What it does |
|---|---|---|
| **Snap To Surface** | on | Move each point onto the built surface. Off only annotates it |
| **Max Distance** | 5000 cm | How far from a lane's edge a point still finds the road |
| **Discard Off Road** | off | Drop points that found no road; otherwise `bFound` is false |
| **Require Inside Lane** / **Require On Surface** | off | A point outside every lane, or off the built surface, counts as not found |
| **Orient To Road** | off | Turn each point to the road's direction |
| **Orient Upright** | off | With **Orient To Road**: keep the point upright on a banked road |
| **Smooth Orientation Across Lanes** | off | With **Orient To Road**: blend the direction across lane borders over **Orientation Blend Radius** (500 cm) |
| **Lane From Surface** | off | Report the lane that paved the spot, not the nearest. Matters in junctions and merges |
| **Scope Seams Are Edges** (advanced) | off | Count the joint between two roads as an edge for `DistanceToEdge` |

`DistanceToEdge` measures to the curb. Where two roads meet, the joint is not an edge; a visible gap is.

### Make Road Patch Mesh

The patches are made of the road's own triangles, so they follow its camber, gutter and curb step. It needs the road's
surface: keep **Use With PCG** on and build the road.

| Option | Default | What it does |
|---|---|---|
| **Patch Size** | 300 × 200 cm | Before the point's scale |
| **Overlap Mode** | **Cut** | **Cut**: the later patch cuts the earlier back. **Union**: they merge into one. **Keep**: stacked, and they flicker where they overlap |
| **Z Offset** | 0.2 cm | Height above the road. Higher throws a shadow rim |
| **Use Reference Z** / **Reference Z Band** | on / 200 cm | Cut only from the deck the point came from, so a patch under a bridge stays off the bridge |
| **Zone Type Filter** | empty | Road zones a patch may be cut from. Empty includes sidewalks |
| **Material** | none | The patch's own material |
| **Edge Fade Width** / **Fade Channel** | 20 cm / **Red** | Fade at the patch's edge into a vertex colour; 0 turns it off |
| **Min Fragment Area** (advanced) | 0.01 cm² | Drop smaller slivers |

```{important}
Set **Zone Type Filter**, or patches land on the sidewalk. The sample lists `Driving`, `Parking`, `Shoulder`, `Marking`,
`Restricted`, `Undirected`, `Bus`, `Stop`. A patch across a curb keeps its carriageway half.
```

### Assign Road Patch Variants

| Option | Default | What it does |
|---|---|---|
| **Patch Source** | **Connected Components** | How patches are told apart. Set **Poly Groups** after **Make Road Patch Mesh**; after a boolean only **Connected Components** works |
| **Variants** | none | The looks: **Weight** (0 never), **Color**, **Material** |
| **Write Vertex Color** | on | The variant's colour into the mesh, for one material that reads it |
| **Write Random To Alpha** | on | A random 0 to 1 per patch in the alpha |
| **Assign Material IDs** | off | Each patch on its variant's material slot |
| **Collapse Material IDs** | on | Every patch on slot 0. Keep it on with the colour route |
| **Seed** | -- | Change it to reshuffle the looks |

A patch keeps its look when others are added. **Write Vertex Color** overwrites the fade of **Edge Fade Width**: use one
or the other.

### Spawn Road Decal Mesh

The engine's **Spawn Dynamic Mesh** with the settings a mesh lying on a road needs.

| Option | Default | What it does |
|---|---|---|
| **Cast Shadow** | off | A shadow rim makes a patch look like it floats |
| **Enable Collision** | off | |
| **Receives Decals** | off | |
| **Override Materials** | empty | Per slot. A mesh cut from the road by a boolean has the road's asphalt until you set it |
| **Translucency Sort Priority** | 0 | Draw order for a translucent material |

```{warning}
Two spawners fed the same mesh onto the same target actor share one component: the last one wins. Give each its own
mesh or target actor.
```

## The columns

Every Get Road node also writes `ActorReference` and `SubGroup`.

| Node | Columns |
|---|---|
| **Get Road Lane Data** | per lane: `SplineRef` `SectionIndex` `LaneIndex` `ZoneType` `ZoneStruct` `ZoneTags` `bForward` `bSkipGen` `Label` `StartS` `EndS` `LaneLength` `MeanWidth` `Source` `Seed`; per point: `SOffset` `Alpha` `ROffset` `Width` `Up` `Fwd` `ZoneTypeAtS` `MaxSpeed` `Height` |
| **Get Road Boundary** | `BoundaryIndex` `bIsHole` `ParentIndex` `Area2D` `Perimeter` `Revision` `bStale` `Source` `Seed` |
| **Get Road Surface** | `Revision` `bStale` `Source` `NumTriangles`; **Zones** pin: `MaterialId` `ZoneType` |
| **Get Road Features** | `FeatureKind` (`Fill` / `Line` / `Hole`) `ComponentRef` `bClosed` `ZoneType` `ZoneStruct` `Area2D` `Perimeter` `Source`; per point `SOffset` `Height` |
| **Get Road Attribute Keys** | `SplineRef` `SectionIndex` `LaneIndex` `Descriptor` `KeyIndex` `SOffset` `KeyAlpha`, and a column per field of the key |
| **Get Road Info** | `bHasData` `bStale` `Revision` `NumSplines` `NumLanes` `NumBoundaries` `bHasSurface` `BoundsMin` `BoundsMax` |
| **Project To Road** | `bFound` `bInsideLane` `bInsideSurface` `SplineRef` `SectionIndex` `LaneIndex` `SOffset` `ROffset` `Alpha` `Width` `ZoneType` `ZoneStruct` `bForward` `Height` `Distance2D` `Fwd` `DistanceToEdge` `bOnRamp` `DistanceToCurbCut`; with the surface also `bOnEmittedSurface` `SurfaceZoneType` `SurfaceNormal` `Slope` |

```{tip}
`Seed` depends on where a lane or outline is, not on the order roads were read. Wire it into a sampler's **Seed**
override, and editing one road no longer re-rolls the props on every other road.
```

## See also

- [The Road Snapshot](/concepts/RoadSnapshot.md): what the nodes read, and how to keep it up to date.
- [Road Model](/concepts/RoadModel.md): what a lane is, and what `Alpha` means across it.
- [Road Zones](/concepts/RoadZones.md): the road zones and tags the filters use.
- [Zone Graph](/integrations/ZoneGraph.md): lanes for AI traffic.
