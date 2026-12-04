# Upgrading from 3.x

Open a 3.x project in 4.0 and keep every road link. Do the steps below for each level that holds roads, in this order.
What changed: [What's New in 4.0](/introduction/WhatsNew.md).

```{important}
Opening a 3.x level in the 4.0 editor changes it at once: its road links become junctions. No command takes this back.
Back up the project, or commit it to version control, before you open it.
```

## Upgrade a level

1. **Back up the project.**

2. **Open the level in the 4.0 editor.** Its road links become junctions, and the level is marked modified. The Output
   Log gets `MRMIGRATE` lines with the counts.

3. **World Partition: load every cell that holds roads.** A link to a road in a cell that is not loaded waits for that
   cell. If you save first, that link is lost; the Output Log warns with an `MRMIGRATE` line.

4. **Convert roads that are not on MetaRoad actors.** MetaRoad ignores them: they are not joined and not built. The
   viewport notice counts them. Click **Convert** in the notice, or right-click the actors and choose **Convert to
   MetaRoad Actor**. One {kbd}`Ctrl+Z` undoes it. Do this before you save: until then, the links of these roads are kept
   only in memory.

   ![The viewport notice "3 roads not on MetaRoad actors -- not joined, not built" with its Convert button](/img/intro/upgrading-convert-notice.png)

   A Blueprint actor is refused: set its parent class to MetaRoad (**Class Settings > Parent Class**). An actor of
   another class is refused too: move its roads with **Attach To**. See
   [Actors and Grouping](/concepts/ActorsAndGrouping.md#roads-on-other-actors).

5. **Confirm the 3.x junctions.** A junction built in 3.x opens as plain roads: nothing rebuilds them. Select a MetaRoad
   actor, click **Edit → Junction**, then **Find Junctions**. The 3.x junctions are drawn dashed orange. Click
   **Create All N** to make them all junctions in one undo step, or confirm them one by one
   ([Find Junctions and Assemble](/junctions/FindAndAssemble.md)).

   ![Find Junctions in a level made in 3.x: suggested junctions dashed orange in the viewport, the panel with Create All](/img/intro/upgrading-find-junctions.png)

6. **Check the network.** Type `meta.road.ValidateNetwork` in the console. The Output Log gets one `MRVALIDATE` line
   per count, then a line for each damaged place. `linksWithoutRecord` above 0 almost always means a cell is still not
   loaded: go back to step 3.

7. **Save the level.** Until you do, the 3.x roads get new ids on every load, so an exported `.mrn` file differs from
   one load to the next.

```{important}
**Cook only levels saved in 4.0.** A cook does not upgrade a level. A 3.x level not saved in the 4.0 editor fails the
cook, with an `MRMIGRATE cooking` error for each road that still holds a 3.x link.
```

## Check what may look different

- **Polygon stamps on one-way roads** {{pro}}. On a one-way road whose lanes all lie on one side of its line, the
  sidewalk, shoulder or parking lane on the far side now runs the way that side's traffic flows. A
  [Polygon](/attributes/PolygonAttribute.md) stamp on such a lane turns 180°: check them.
- **Build presets made before MetaRoad 3.0**, stored as engine tool presets. Run the Blueprint node
  **Migrate Legacy Build Presets** (**MetaRoad > Utils**) once, from an Editor Utility Blueprint, or in Python:
  `unreal.MetaRoadBlueprintLibrary.migrate_legacy_build_presets()`. It makes a Road Build Preset asset
  `<Label>_Migrated` for each old preset; the old presets stay.

## Blueprint and C++

Old Blueprint nodes and C++ calls keep working in 4.x. A deprecated one warns and names what replaces it.

| 3.x | 4.0 |
|---|---|
| **Update Magic Transform** | **Sync Joints Of** (**MetaRoad > Network > Road**) |
| **Set Road Spline Point Type** with the **Update Spline** pin | **Set Road Spline Point Type**, no pin: it refuses a type that leaves a road end facing no way |
| **Road Connection**, **Lane Connection** (types) | No longer Blueprint types: read the actor's **Junctions** and the **MetaRoad > Network** nodes |
| C++: a road edit updated its joints by itself | Call the matching operation of `Network/Operations/RoadOperations.h` after the edit; the Blueprint nodes do it for you |

Every C++ change is listed in the [Release Notes](/reference/ReleaseNotes.md#blueprint-and-c). The C++ calls:
[C++ API](/reference/CPP_API.md); the Blueprint nodes: [The Network Blueprint Library](/runtime/NetworkBlueprint.md).

## See also

- [What's New in 4.0](/introduction/WhatsNew.md)
- [Find Junctions and Assemble](/junctions/FindAndAssemble.md)
- [Actors and Grouping](/concepts/ActorsAndGrouping.md)
