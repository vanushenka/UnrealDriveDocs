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
| Road | A reference line (the road's own curve), an offset and its sections | [Draw Spline](/create-tools/DrawSplineTool.md), [Spline mode](/editing/SplineMode.md), [Offset mode](/editing/OffsetMode.md) |
| Section | A stretch of road with one set of lanes | [Section mode](/editing/SectionMode.md) |
| Lane | Its road zone, its width along the road, its direction | [Section mode](/editing/SectionMode.md), [Width mode](/editing/WidthMode.md) |
| Attribute | Extra data along a lane: speed, marks, signals, props | [Attribute mode](/editing/AttributeMode.md) |
| Junction | Its seams, its inside, its movement table, its traffic control | [Junction mode](/editing/JunctionMode.md), [Junction tool](/create-tools/JunctionTool.md) |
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

- **The shape of a junction:** a joint, a slip road, a T-junction, a crossing or an interchange. It is read from the
  roads that meet there, and the Junction List names it. You never set it.
- **The inside of a built junction:** laid again at once when you change the junction: an arrow, a shape option,
  **Reset to Default**.
- **The default movement table:** which lane may go where. It holds until you or an import set lane pairs; the junction
  card shows **Movement Table: Default** until then.
- **The meshes:** the **Preview** view rebuilds the road mesh as you edit. **Bake** saves the meshes as assets when you
  click it.
- **The Road Snapshot:** the built road stored as data, for PCG, ZoneGraph and games. It is written by the preview,
  by a bake or by **Update**; an edit marks it **Out of date** until then.

## Rules worth knowing

- **Roads count only on a MetaRoad actor.** A road on any other actor is not joined and not built. The viewport notice
  "N roads not on MetaRoad actors -- not joined, not built" has a **Convert** button
  ([Roads on other actors](/concepts/ActorsAndGrouping.md#roads-on-other-actors)).
- **Only a junction joins roads.** Two road ends that touch stay apart until a junction joins them. In the editor, drag
  a road end onto another road's end or side ([Connect Roads by Dragging](/junctions/ConnectByDragging.md)). From a Blueprint or a script, add and change
  roads with the [Network library](/runtime/NetworkBlueprint.md): a road changed around it leaves its junctions as they
  were.
- **A junction is kept on one actor,** even where roads of several actors meet. Junction mode lists the junctions of the
  selected actor; for one kept elsewhere, **Select Owner Actor** takes you there.
- **Nothing is re-joined behind your back.** A road in a World Partition cell that is not loaded is normal: its junction
  waits for it. A junction that names a road no longer in the level keeps that name; `meta.road.ValidateNetwork` reports
  it.

## See also

- [Roads](/concepts/RoadModel.md)
- [Junctions](/concepts/Junctions.md)
- [Actors and Grouping](/concepts/ActorsAndGrouping.md)
- [Road Snapshot](/concepts/RoadSnapshot.md)
- [MR Network specification](/spec/mrn/index.md): the file format that writes this model down
