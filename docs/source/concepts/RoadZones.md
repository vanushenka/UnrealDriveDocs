# Road Zones and Zone Types

Every road surface in MetaRoad is built from **zones**. There are two levels:

- a **Zone Type** — a *named surface category* (Driving, Sidewalk, Tram, Marking, …) defined **once for the whole
  project**;
- a **Road Zone** — an *instance* that assigns a Zone Type to a **specific surface** (a lane, or a closed-loop fill),
  with optional per-surface overrides.

## Zone Types (project-wide)

A **Zone Type** defines what a surface *is* and how it looks when baked. Zone Types are registered project-wide in
**Project Settings → Plugins → Meta Road → Road Zone Types** (`UMetaRoadSettings::RoadZoneTypes` — a map of name →
details).

MetaRoad ships a built-in set — **Driving, Sidewalk, Shoulder, Border, Stop, Median, Parking, Biking, Restricted,
Marking, Tram, Rail, Bus, Undirected** — and you can add your own.

![The built-in Road Zone Types listed in Project Settings](/img/zone-types.png)

**Undirected** is a driveable surface that names no direction of travel — a junction's filled interior, a forecourt,
a parking area. It is what the interior of a junction takes by default (`Island Zone Type` in the road's Drive
Surface settings), and it has a material slot of its own, so the interior can be textured separately from the lanes
that enter it. Give it a **Decal Material** if the [decal layer](/baking/Decals.md) should cover junctions too.

<!-- ![A junction whose interior is textured with the Undirected zone type's own material](/img/undirected-junction.png) -->

Each Zone Type stores:

| Property | Meaning |
|----------|---------|
| **Mesh Material** | Default material applied to this surface when [baking](/baking/BakeStaticMesh.md) |
| **Decal Material** | Default decal material — leave empty and no decal is built for this type |
| **Material Priority** | Where surfaces overlap, the triangle takes the material with the **highest** priority |
| **Editor Color** / **Editor Material** | Color and preview material used only in the editor (Schematic view) |
| **Description** | Free-text note |
| **Override UV Density** / **UV Density** | Give this zone type its own texture density instead of the road-wide [Default UV Density](/baking/Texturing.md#uv-density) — e.g. finer paving on sidewalks than on asphalt. Absolute (UV per cm), it *replaces* the default rather than scaling it |

![Zone types shown on a road](/img/lane-types.png)

### Surface Mode replaces Is Decal

**Is Decal** used to live here, on the Zone Type. It is gone: whether a surface *defines the road's shape* is a
property of the **surface**, not of what it is paved with — the same `Marking` zone can be a painted arrow on
asphalt and a raised refuge island, and one flag on the type could not say both. It is now
[Surface Mode](/baking/Overlays.md#surface-mode), set by whatever produces the surface, and it has three steps
rather than two: `Overlay` additionally keeps the fill out of the road mesh entirely.

```{important}
**Breaking change in 3.3.0 — there is no migration.** Two things move in existing content:

- a **looped zone fill** typed `Marking` — an arrow or a hatched area painted on asphalt — loads as `Surface`
  and starts setting height, embossing a crease under itself. Set it to `Inlay` or `Overlay` by hand. It cannot
  default the other way: the same field fills refuge islands and pedestrian platforms, which really are ground.
  This is the `Surface Mode` in the **Looped Road Zone** group, and it is the same field on a
  [mark spline](/create-tools/MarkSplineTool.md#looped-zone-fill) and on a **closed road spline** — check both.
- a **lane** typed `Marking` (or a [Road Zone attribute](/attributes/RoadZoneAttribute.md) span naming it) is now
  always `Surface`. A lane *is* the road surface where it lies.

Crosswalks, mark-spline chevrons and stamps, and Polygon-attribute fills are unaffected — they default to
`Overlay`, which is how they already behaved.
```

## Road Zones (per surface)

A **Road Zone** is a Zone Type *in use* on a concrete surface. It references a **Zone Type** and may **override** that
type's defaults for this one surface:

| Property | Meaning |
|----------|---------|
| **Zone Type** | Which Zone Type this surface uses |
| **Override Material** | Use a custom material instead of the Zone Type's default |
| **Override Decal** | Use a custom decal material instead of the default |
| **Override Priority** | Use a custom material priority instead of the default |
| **Override UV Density** | Use a custom texture density for this one surface. Wins over the Zone Type's UV Density, which in turn wins over the road-wide Default UV Density |

### Curb (any surface)

Every Road Zone can grow a curb along its edges — set a **Curb Profile** and tick the edges you want.

| Property | Meaning |
|----------|---------|
| **Inside Curb** / **Outside Curb** | Build the curb on the inner / outer edge of the surface |
| **Begin Curb** / **End Curb** (+ cap curves) | Round off the start / end of the surface with the given curve and run the curb around it |
| **Curb Profile** | The [Curb Profile](/profiles/CurbProfile.md) asset defining the curb's cross-section |
| **Override Curb Material** | Use a custom curb material instead of the profile's default |

The curb's top sits at the surface it belongs to, and the profile hangs **downward** from there — so where that
surface sits decides what you see:

- on a **Sidewalk**, the top is at kerb level and the profile falls to the carriageway — the familiar kerb;
- on a **Driving** zone, the top is flush with the lane and the profile falls below it — the edge of the road slab,
  for a bridge deck, an elevated carriageway or a road edge over open ground.

```{note}
A driving-zone curb hangs *below* the road, so terrain fitted to the road hides it. Narrow the flattened band with a
negative **Landscape Side Offset**, or switch the fit off, to see it.
```

<!-- ![The same curb profile on a sidewalk and on a driving lane](/img/curb-sidewalk-vs-driving.png) -->

Only **Sidewalk** and **Driving** surfaces are drawn at all, so only they can carry a visible curb.

### Driving and Sidewalk zones

A Road Zone comes in two kinds, matching the two surface families. Both bake all of their zones into a **single mesh**
(with per-zone material IDs).

**Driving** (`FRoadZoneDriving`) — a drivable surface: a normal lane, shoulder, bike, bus, or tram lane. It adds one
option on top of the shared Road Zone fields:

| Property | Meaning |
|----------|---------|
| **Invert UV0** | Flip the U texture coordinate of this lane's surface |

**Sidewalk** (`FRoadZoneSidewalk`) — a raised pedestrian surface. Besides the shared Road Zone fields it adds:

| Property | Meaning |
|----------|---------|
| **Default Height** | Sidewalk height (cm); can be varied along the lane by the [Sidewalk Height attribute](/attributes/SidewalkHeightAttribute.md) |

Its Inside and Outside curbs are **on by default**; on every other kind of zone they start off.

## Where Road Zones are used

- **Per lane** — every road lane carries a Road Zone, edited in its **Selection** panel in
  [Section Mode](/editing/SectionMode.md) (the *Road Zone* / *Zone Type* rows).
- **Per stretch of a lane** — the [Road Zone attribute](/attributes/RoadZoneAttribute.md) overrides the shared
  Road Zone fields (Zone Type, material, priority, UV density) between two keys along a lane. It cannot change
  the *kind* (Driving ↔ Sidewalk) or the **curb** — either still needs a new lane section.
- **Closed-loop fill** — a closed spline fills its outline with a Road Zone via **`LoopedRoadZone`** — used for refuge
  islands, pedestrian crossings, and arrow markings. See
  [Closed Loop Spline](/concepts/ClosedLoopSpline.md).

## How the material is resolved

When baking, a surface's material is chosen in this order:

1. the **Zone Type**'s default *Mesh Material*;
2. overridden by the **Road Zone**'s *Override Material*, if set;
3. where surfaces overlap, the one with the higher **Material Priority** wins.

See [Baking → Mesh Lane Materials](/baking/Texturing.md#lane-materials) for the baking side.

## See also

- [The Road Model](/concepts/RoadModel.md#road-lanes) — how lanes (which carry Road Zones) fit into a road.
- [Road Zone Attribute](/attributes/RoadZoneAttribute.md) — vary a Road Zone along one lane.
- [Closed-Loop Splines](/concepts/ClosedLoopSpline.md) — closed-loop fills that use a `LoopedRoadZone`.
- [Baking](/baking/BakeStaticMesh.md) — how zones are baked into meshes and materials.
