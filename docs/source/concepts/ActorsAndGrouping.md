# Actors and Grouping

A MetaRoad actor holds roads, junctions, detail splines and the build settings of its mesh. It is the only actor
MetaRoad reads.

```{image} /img/concepts/actors-and-grouping-split.svg
:align: center
:alt: A small network split into four tinted MetaRoad actors: two road actors, a junction actor and an interchange actor
```

## How to split

A MetaRoad actor builds one mesh for each **Sub Group**, a setting in the **Details** of a road: roads with the same
Sub Group share one mesh. **Bake** makes one generated actor per MetaRoad actor
([Bake](/baking/BakeStaticMesh.md)).

| Put in one actor | Why |
|---|---|
| A road, or roads joined end to end along one street | They rebuild and bake as one mesh |
| One junction's inside | It copies, streams and deletes as one thing; the roads that meet there stay where you put them |
| One interchange | The same, for all its ramps |
| One level of a crossing at two heights | In one actor and sub group the two levels fuse into one surface: give each level its own actor or **Sub Group** |

Do not put a whole network in one actor: one huge mesh is hard to cull, LOD and collide. Where two actors' roads meet,
the split does not show.

MetaRoad keeps this split when it builds a junction:

| You build | The junction goes into |
|---|---|
| A junction of road ends | An actor of its own |
| A T-junction or a slip road | The actor of the road it joins |
| A crossing of one actor's roads | That actor |
| A crossing of two actors' roads | An actor of its own. Each road is cut in two; its far half moves into a new actor with the old actor's settings and Outliner folder |
| Any, with **Into New Actor** in the [Junction tool](/create-tools/JunctionTool.md) | A new actor |

## Where a new road goes

**Draw Spline** and **Roundabout** {{pro}} end with two buttons in the viewport bar:

| Button | The new road goes into |
|---|---|
| **Create New Actor** | A new MetaRoad actor |
| **Add to Selected Actor** | The selected MetaRoad actor |

To move a road later, right-click it and choose **Attach To**.

## Roads on other actors

A road on any other actor is ignored: not joined, not suggested, not built. The viewport notice
"N roads not on MetaRoad actors -- not joined, not built" counts them; its **Convert** button moves them onto MetaRoad
actors. **Convert to MetaRoad Actor** is also in three other places: the actor's right-click menu (section
**MetaRoad**), the road's right-click menu, and the mode panel while such an actor is selected.

- Each plain actor's roads move, unchanged, into a new MetaRoad actor with the same label. One {kbd}`Ctrl+Z` undoes it.
- A Blueprint actor is refused: set its parent class to MetaRoad (**Class Settings > Parent Class**).
- An actor of another class is refused: move its roads with **Attach To**.

## A junction's owner actor

A junction is kept on one actor, its owner, even where roads of several actors meet. MetaRoad picks it:

| Junction | Owner actor |
|---|---|
| With an inside | The actor of its inside |
| A T-junction or a slip road with nothing inside | The actor of the road it joins |
| Two road ends joined | The actor of one of the two roads |

When those roads move to another actor, the junction follows them.

Junction mode lists the junctions of the selected actor. A junction kept on another actor is edited there:
**Select Owner Actor**, on its card or its right-click menu, selects that actor. **Technical Details** shows the owner
as **Stored On**.

## See also

- [The Data Model](/concepts/DataModel.md)
- [Junctions](/concepts/Junctions.md)
- [The MetaRoad Workflow](/concepts/Workflow.md)
- [Junction Tool](/create-tools/JunctionTool.md)
- [Bake](/baking/BakeStaticMesh.md)
