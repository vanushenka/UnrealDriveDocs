# Zone Graph {{pro}}

MetaRoad fills Unreal's [ZoneGraph](https://dev.epicgames.com/community/learning/tutorials/qz6r/unreal-engine-zonegraph-quick-start-guide)
with the lanes of your roads and junctions. MassAI traffic and crowds then follow them; no hand-placed ZoneShapes are
needed.

![The ZoneGraph lanes of a built crossing, its roads hidden: one lane per driving lane, with turning lanes through the junction](/img/integrations/zone-graph-lanes.png)

## Build the graph

1. Enable the engine's **ZoneGraph** and **MassAI** plugins in your project.
2. Build the roads with the **Preview** or **Update** in **Details → Snapshot**. A **Bake** is not needed.
3. Choose **Build → Build ZoneGraph** in the level editor's menu.
4. Turn on the viewport's **Show → Navigation** flag to see the lanes.

Each level gets one `ZoneGraphData` actor. A World Partition world gets one for the whole world, not one per cell.

ZoneGraph reads each MetaRoad actor's [Road Snapshot](/concepts/RoadSnapshot.md). In a built junction the lanes follow
the junction's [movements](/concepts/Junctions.md#the-movement-table).

| On the MetaRoad actor (**Details → Snapshot**) | What it does to the graph |
|---|---|
| **Use With ZoneGraph** on (default) | The actor's lanes are exported |
| **Use With ZoneGraph** off | The actor exports nothing. With every actor off, no `ZoneGraphData` is made at all |
| **Status**: **Out of date** | Exported as last built, with a warning in the Output Log. Rebuild first |
| **Surface Storage**: **Transient Rebuild On Demand**, not rebuilt in this session | No lanes ([Road Snapshot](/concepts/RoadSnapshot.md#settings)) |

```{warning}
**Under World Partition, load every region before you build.** The build is refused while any MetaRoad actor is
unloaded, even one with **Use With ZoneGraph** off. The only sign is a line in the Output Log: "ZoneGraph build refused:
N road actor(s) are not loaded".
```

After each build the Output Log has one `ZoneGraph export` line per `ZoneGraphData`: the zones and lanes that went out,
the `unmapped gaps` (a road zone missing from **Lane to Zone Graph**, below) and the `closed lanes` of ring roads. Read
it when traffic behaves oddly: nothing else reports a problem.

## Which lanes, with which tags

![The Project Settings tab at MetaRoad Editor, its Zone Graph section: Lane to Zone Graph, Call Zone Graph Data Build Done and Zone Graph Link Source](/img/integrations/zone-graph-settings.png)

**Project Settings → Plugins → MetaRoad Editor → Zone Graph**:

| Option | Default | What it does |
|---|---|---|
| **Lane to Zone Graph** | **Driving** only | Gives each [road zone](/concepts/RoadZones.md#zone-types-project-wide) its ZoneGraph tags. A road zone not in the map exports nothing |
| **Call Zone Graph Data Build Done** | on | Tells the engine the graph is finished, so systems that cache it refresh |
| **Zone Graph Link Source** | **Geometry** | How lane ends are joined (list below) |

- **Geometry**: ends within 2 cm of each other are joined. Keep it unless you have checked **Channel** with **Shadow**.
- **Channel**: as the junctions' movements say.
- **Shadow**: builds as **Geometry** and prints in the Output Log (`MRZGSHADOW`) where **Channel** would differ.

By default only driving lanes are exported: add **Sidewalk**, **Bus**, **Parking** and the other road zones you need.
A lane's own **Zone Tags** ([Section Mode](/editing/SectionMode.md)) are added to its road zone's tags. Leave
**Undirected** out: a ZoneGraph lane always has a direction.

### A lane that changes type along its length

A [Road Zone Attribute](/attributes/RoadZoneAttribute.md) key gives a stretch of a lane another road zone, a parking bay
along a driving lane for example. That stretch becomes a ZoneGraph lane of its own:

| On the road | In ZoneGraph |
|---|---|
| Driving lane, **Parking** from [S](/concepts/Glossary.md) 1500 cm | Two lanes: driving up to 1500 cm, parking after it |
| ...with **Parking** not in the map | One lane ending at S 1500; the rest is a gap |
| ...a stretch shorter than about 10 cm | Ignored |

Two lanes connect only when their ZoneGraph tags overlap. For traffic to drive straight through, give the two road
zones overlapping tags: `Driving → Driving`, `Parking → Driving | Parking`.

## Hand-placed ZoneShapes

They work beside MetaRoad's lanes. A MetaRoad lane end within 2 cm of a `ZoneShape` lane end is linked to it, in both
directions. The shape keeps its own links.

```{warning}
Leave the engine's **Build Zone Graph While Editing** off on a level with MetaRoad roads. With it on, every change
rebuilds every `ZoneGraphData` and the editor slows to a crawl.
```

## See also

- [The Road Snapshot](/concepts/RoadSnapshot.md): what ZoneGraph reads, and how to keep it up to date.
- [Road Zones and Zone Types](/concepts/RoadZones.md): the zones the tag map is keyed on.
- [Junctions](/concepts/Junctions.md): movements and the movement table.
- [PCG](/integrations/PCG.md): the other way road data reaches your content.
