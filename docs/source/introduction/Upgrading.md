# Upgrading from 3.x

Open a 3.x project in 4.0 and keep every road link. Do the steps below for each level that holds roads, in this order.
What changed: [What's New in 4.0](/introduction/WhatsNew.md).

```{important}
Opening a 3.x level in the 4.0 editor changes it at once: its road links become junctions. No command takes this back.
```

## Upgrade a level

1. **Back up the project**, or commit it to version control.

2. **Open the level in the 4.0 editor.** Its road links become junctions, and the level is marked modified. The Output
   Log gets `MRMIGRATE` lines with the counts.

3. **World Partition: load every cell that holds roads.** A road link in a cell that is not loaded is upgraded only
   when the cell loads. If you save before that, the link is lost; the Output Log warns with an `MRMIGRATE` line.

4. **Find roads that are not on MetaRoad actors.** MetaRoad ignores them: they are not joined and not built. The
   viewport notice counts them.

   ![The viewport notice "3 roads not on MetaRoad actors -- not joined, not built" with its Convert button](/img/intro/upgrading-convert-notice.png)

5. **Convert them before you save.** Click **Convert** in the notice, or right-click the actors and choose **Convert to
   MetaRoad Actor**. One {kbd}`Ctrl+Z` undoes it. Until you convert them, these roads' links exist only in memory.

   Refused? A Blueprint actor needs its parent class set to MetaRoad (**Class Settings > Parent Class**). From an actor
   of another class, move the roads with **Attach To**
   ([Actors and Grouping](/concepts/ActorsAndGrouping.md#roads-on-other-actors)).

6. **Find the 3.x junctions.** A junction built in 3.x opens as plain roads. Select one MetaRoad actor, click
   **Edit → Junction**, then **Find Junctions**. With several actors selected, the panel has no **Find Junctions**.
   The panel counts the suggested junctions of the whole level; the viewport draws dashed orange only those on the
   selected actor's roads.

   ![Find Junctions in a level made in 3.x: up close, a dashed orange box where the selected actor's road meets another actor's road; the panel with 20 suggested junctions in the level and Create All 20](/img/intro/upgrading-find-junctions.png)

7. **Confirm them.** Click **Create All N** to make every suggestion of the level a junction in one undo step, or
   confirm them one by one
   ([Find Junctions and Assemble](/junctions/FindAndAssemble.md)).

   ![The same spot after Create All: the dashed suggestion is now a junction with its seams drawn, and the panel lists the selected actor's junctions](/img/intro/upgrading-create-all.png)

8. **Check the network.** Type `meta.road.ValidateNetwork` in the console. The Output Log gets one `MRVALIDATE` line
   per count, then a line for each damaged place. `linksWithoutRecord` (road links that did not become junctions) above
   0 almost always means a cell is still not loaded: go back to step 3.

9. **Save the level.** Until you save, an exported `.mrn` file differs from one load to the next.

```{important}
**Cook only levels saved in 4.0.** A cook does not upgrade a level. A 3.x level not saved in the 4.0 editor fails the
cook, with an `MRMIGRATE cooking` error for each road that still holds a 3.x link.
```

## Check what may look different

- **One-way roads with every lane on one side of the reference line.** There, a sidewalk, shoulder, border or parking
  lane on the far side now runs the way that side's traffic flows:
  - A [Polygon](/attributes/PolygonAttribute.md) stamp {{pro}} on such a lane turns 180°: check them.
  - A PCG graph that reads the lane's direction reads the new one.
  - Spline meshes, components and actors placed along the lane stay where they were.
- **Build presets made before MetaRoad 3.0** (engine tool presets) need one migration. Run the Blueprint node
  **Migrate Legacy Build Presets** (**MetaRoad > Utils**) once from an Editor Utility Blueprint, or run
  `unreal.MetaRoadBlueprintLibrary.migrate_legacy_build_presets()` in Python. Each old preset gets a Road Build Preset
  asset `<Label>_Migrated`; the old presets stay.

## Blueprint and C++

Deprecated Blueprint nodes and C++ calls keep working in 4.x; each warns and names what replaces it. Two exceptions no
longer work: the types **Road Connection** and **Lane Connection**, and the C++ names listed below the table.

| 3.x | 4.0 |
|---|---|
| **Update Magic Transform** | **Sync Joints Of** (**MetaRoad > Network > Road**) |
| **Set Road Spline Point Type** with the **Update Spline** pin | **Set Road Spline Point Type**, no pin: it refuses a type that would leave a road end with no direction |
| **Road Connection**, **Lane Connection** (types) | No longer Blueprint types: read the actor's **Junctions** and the **MetaRoad > Network** nodes |
| C++: a road edit updated its joints by itself | Call the matching operation of `Network/Operations/RoadOperations.h` after the edit; the Blueprint nodes do it for you |

These C++ names were renamed with a `_DEPRECATED` suffix (a class: a `DEPRECATED_` prefix), so code that names them no
longer compiles, and the compiler does not say what replaces them. Old levels still load them.

| Old name | Use instead |
|---|---|
| `FRoadLaneSection::Left`, `Right` | `FRoadLaneSection::LeftSide`, `RightSide` (`FRoadLaneSide`); to replace a road's lanes, `ReplaceLayout` |
| `FRoadLaneSection::Side`, `ERoadLaneSectionSide` | A section always spans the whole road; one side's stretch is a side section. The side: `ERoadSide` |
| `PredecessorConnection`, `SuccessorConnection` (of a road and of a lane); `URoadConnection`, `ULaneConnection` | Junctions: `AMetaRoad::GetJunctions()`, `FRoadJunction`; edits through the network's functions |
| `FRoadLayout::bDontCreateLaneConnections` | Nothing: the flag has no effect |
| `FMetaTrafficSignalLink::Spline`, `SplineName` | `RoadId` |

Every C++ change: [Release Notes](/reference/ReleaseNotes.md#blueprint-and-c). The nodes:
[The Network Blueprint Library](/runtime/NetworkBlueprint.md).

## See also

- [What's New in 4.0](/introduction/WhatsNew.md)
- [Find Junctions and Assemble](/junctions/FindAndAssemble.md)
- [Actors and Grouping](/concepts/ActorsAndGrouping.md)
