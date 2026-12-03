# Zone Graph {{pro}}

[ZoneGraph](https://dev.epicgames.com/community/learning/tutorials/qz6r/unreal-engine-zonegraph-quick-start-guide) is Unreal Engine's zone-based navigation graph used by MassAI and crowd simulation systems. MetaRoad can populate ZoneGraph lanes directly from road lane data, so AI agents can path-find along roads, tram lines, sidewalks, or any other lane type without manual zone shape placement. To use this feature you need the **Pro** edition of MetaRoad plus the **ZoneGraph** and **MassAI** plugins enabled in your project.

`ZoneGraphData` is built via the **Build -> Build ZoneGraph** menu, just like the standard [ZoneShape](https://dev.epicgames.com/community/learning/tutorials/qz6r/unreal-engine-zonegraph-quick-start-guide) approach. This will generate one `ZoneGraphData` actor for each level, which will contain navigation data for the corresponding level:  
![The Build ZoneGraph item in the Build menu](/img/zone-graph-build.png)  

It is convenient to view the visualization of the constructed `ZoneGraphData` by activating the **Navigation** flag:  
![The generated ZoneGraph lanes visualized with the Navigation debug flag](/img/zone-graph-view-debug.png)  

## What it reads

ZoneGraph is fed from each road actor's **[Road Snapshot](/concepts/RoadSnapshot.md)** — the lane lines and outer
contours of the **built** road. No bake is needed: the live Preview, a Bake or the **Update** button all refresh it.

A road takes part when **Use With ZoneGraph** is on (**Details → Snapshot**, on by default). An out-of-date road is
still exported, with a warning in the log — clear the
[out-of-date notice](/concepts/RoadSnapshot.md#keeping-it-up-to-date) before building ZoneGraph so the lanes match
the road you see. A road at `Surface Storage = Transient Rebuild On Demand` is the exception: until it is rebuilt
this session it has no contours, so it exports **no zones at all** while still reporting merely "out of date".

```{warning}
**Under World Partition, load every region before you build.** The export replaces the whole world's graph, so a
build with regions unloaded would silently delete the lanes it cannot see. It now refuses instead — and the only
sign is a line in the Output Log, not a dialog. The refusal counts *every* unloaded road, including ones with
**Use With ZoneGraph** off, so one decorative path in an unloaded cell blocks the whole city. There is one
`ZoneGraphData` for the whole partitioned world, not one per cell.
```

```{tip}
Every failure of this export is otherwise silent, so **read the Output Log for the `ZoneGraph export` line**. It
reports, per `ZoneGraphData`, how many zones and lanes went out and — the two worth acting on — how many
**unmapped gaps** a lane lost its middle to, and how many **closed lanes** there are, where a ring road's lane
closes on itself and traffic ends at the seam.
```

The export produces nothing at all — no `ZoneGraphData` actor is even spawned — when every road in the level has
**Use With ZoneGraph** off, so a mesh-only project gets no stray actor. It also skips as a no-op if nothing has
changed since the last build.

<!-- ![The Snapshot category of a road actor, with Use With ZoneGraph ticked and the status Up to date](/img/zone-graph-snapshot.png) -->

## Which lanes

**Edit → Project Settings → Plugins → Meta Road Editor → ZoneGraph → Lane To Zone Graph** maps each
[Zone Type](/concepts/RoadZones.md#zone-types-project-wide) to the ZoneGraph tags its lanes receive. A zone type
not in the map exports nothing — **`Undirected` ships unmapped on purpose**, since a ZoneGraph lane is directed, so
a lane retyped `Undirected` disappears from the graph. A lane's own **Zone Tags**
([Section Mode](/editing/SectionMode.md)) are added on top, and a zone's tags are the union of its lanes'.  
![The Lane To Zone Graph map in the Meta Road Editor project settings](/img/zone-graph-settings.png)  

The example below shows that a **ZoneGraph** section with **Tag** = Tram was generated for the tram lane:  
![A ZoneGraph section tagged Tram generated for the tram lane](/img/zone-graph-settings2.png)  

### A lane that changes type along its length

A [RoadZone attribute](/attributes/RoadZoneAttribute.md) key makes a stretch of a lane a different zone type — a
parking bay along a driving lane, say. That stretch becomes **its own ZoneGraph lane**, with the tags its own type
maps to:

| On the road | In ZoneGraph |
|---|---|
| Driving lane, Parking from S 1500 | two lanes: Driving up to 1500, Parking after it |
| ...with **Parking** not in the map | one lane, ending at S 1500 — the rest is a gap |
| ...a stretch under ~10 cm | ignored; too short to be a lane |

**Whether traffic continues across the join is decided by the tags, not by the road.** Two lanes connect only when
their tag masks share a bit — the same rule the engine's own builder uses. So give the two types an overlapping
mask when an agent should drive straight through:

```
Driving  ->  Driving
Parking  ->  Driving | Parking
```

With disjoint masks the two stretches are exported and drawn, but nothing paths from one into the other.

## Hand-placed ZoneShapes

The two coexist. A MetaRoad lane connects to a `ZoneShape` lane whose end is within **2 cm** of it, and the link is
written from **both** sides, so an agent can move into the shape's lane as well as out of it. The shape keeps every
link it already had. Engine lanes are never used as connection *sources* — MetaRoad connects into them, not the
other way round.

## Two more settings

Both in **Project Settings → Plugins → Meta Road Editor → ZoneGraph**, beside `Lane To Zone Graph`:

| Setting | Default | Meaning |
|---------|---------|---------|
| `Call Zone Graph Data Build Done` | on | Notify the engine that the graph is finished, so systems that cache it refresh |

```{warning}
Leave the engine's own **Build Zone Graph While Editing** off on a level with MetaRoad roads. This export stores a
hash the engine can never match, so with that setting on every dirty tick rebuilds every `ZoneGraphData` and the
editor crawls.
```

## See also

- [The Road Snapshot](/concepts/RoadSnapshot.md) — what ZoneGraph reads, and how to keep it up to date.
- [Road Zones and Zone Types](/concepts/RoadZones.md) — the types the lane map is keyed on.
- [Landscape](/integrations/Landscape.md) — another Pro integration driven from road data.

