# The Data Model

A road network is roads and junctions, kept on MetaRoad actors. The meshes, the markings and the data a game reads are
all built from them.

```{image} /img/concepts/data-model-overview.svg
:align: center
:alt: A MetaRoad actor holds roads, junctions and surface details; the meshes, the Road Snapshot and the exports are built from them
```

## What you make

| Thing | What it holds | Where you edit it |
|---|---|---|
| Road | A reference line (the road's own curve), a sideways offset and its sections | [Draw Spline Tool](/create-tools/DrawSplineTool.md), [Spline mode](/editing/SplineMode.md), [Offset mode](/editing/OffsetMode.md) |
| Section | A stretch of road with one set of lanes | [Section mode](/editing/SectionMode.md) |
| Lane | Its road zone, its width along the road, its direction | [Section mode](/editing/SectionMode.md), [Width mode](/editing/WidthMode.md) |
| Attribute | Extra data along a lane: speed, marks, signals, props | [Attribute mode](/editing/AttributeMode.md) |
| Junction | Its [seams and inside](/concepts/Junctions.md#what-a-junction-holds), its movement table, its traffic control | [Junction mode](/editing/JunctionMode.md), [Junction tool](/create-tools/JunctionTool.md) |
| Detail spline {{pro}} | A mark, a sidewalk or a crosswalk drawn on top of the roads | [Detail Splines](/concepts/DetailSplines.md) |
| MetaRoad actor | Its roads, junctions and detail splines, and the build settings of its mesh | [Actors and Grouping](/concepts/ActorsAndGrouping.md); the Details panel |

A junction joins roads at its **seams**: the lines across the lanes where it meets each road. Its **inside** is the roads
that make up the junction itself, such as the turns. They are ordinary roads, on a MetaRoad actor like any other.

```{image} /img/concepts/data-model-t-junction.svg
:align: center
:alt: A main road and a side road meeting as a T-junction, labelled road, reference line, section, lane, seam and inside
```

## What MetaRoad works out

You never store these. MetaRoad works them out from what you made:

- **The shape of a junction:** a joint, a slip road, a T-junction, a crossing or an interchange
  ([Junctions](/concepts/Junctions.md)). You never set it.
- **The inside of a built junction:** MetaRoad lays it again at once when you change an arrow or a shape option, or
  click **Reset to Default** ([states](/concepts/Junctions.md#built-assembled-not-built)).
- **The default movement table:** which lane may go where
  ([The movement table](/concepts/Junctions.md#the-movement-table)). The card shows **Movement Table: Default** until
  you or an import set lane pairs.
- **The meshes:** the **Preview** view rebuilds the road mesh as you edit. **Bake** saves the meshes as assets when you
  click it.
- **The Road Snapshot:** the built road stored as data, for PCG, ZoneGraph and games
  ([The Road Snapshot](/concepts/RoadSnapshot.md)).

## Rules worth knowing

- **Roads count only on a MetaRoad actor.** A road on any other actor is not joined and not built
  ([Roads on other actors](/concepts/ActorsAndGrouping.md#roads-on-other-actors)).
- **Only a junction joins roads.** Two road ends that touch stay apart until a junction joins them. In the editor, drag
  a road end onto another road ([Connect Roads by Dragging](/junctions/ConnectByDragging.md)). In a Blueprint or a
  script, change roads with the [Network library](/runtime/NetworkBlueprint.md): a road changed without it leaves its
  junctions behind ([Junctions](/concepts/Junctions.md#making-a-junction)).
- **A junction is kept on one actor,** even where roads of several actors meet
  ([A junction's owner actor](/concepts/ActorsAndGrouping.md#a-junctions-owner-actor)).
- **Nothing is re-joined behind your back.** A road in an unloaded World Partition cell is normal: its junction waits
  for it. A junction whose road is gone from the level stays; `meta.road.ValidateNetwork` reports it.

## See also

- [Roads](/concepts/RoadModel.md)
- [Junctions](/concepts/Junctions.md)
- [Actors and Grouping](/concepts/ActorsAndGrouping.md)
- [The Road Snapshot](/concepts/RoadSnapshot.md)
- [MR Network — MetaRoad Network Format](/spec/mrn/index.md): the file format that writes this model down
