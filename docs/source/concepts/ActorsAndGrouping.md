# Actors and Grouping

A MetaRoad actor holds roads, junctions, detail splines and the build settings of its mesh. It is the only actor
MetaRoad reads.

```{image} /img/concepts/actors-and-grouping-split.svg
:align: center
:alt: A small network split into four tinted MetaRoad actors: two road actors, a junction actor and an interchange actor
```

## How to split

Each MetaRoad actor is built as one mesh, one for each **Sub Group** its roads name (Details of a road).

| Put in one actor | Why |
|---|---|
| A road, or roads joined end to end along one street | They rebuild and bake as one mesh |
| One junction's inside | It copies, streams and deletes as one thing; the roads that meet there stay where you put them |
| One interchange | The same, for all its ramps |
| One level of a crossing at two heights | In one actor and sub group the two decks fuse into one surface: give each level its own actor or **Sub Group** |

Do not put a whole network in one actor: one huge mesh is hard to cull, LOD and collide. Where roads of two actors meet,
both meshes share the points along the seam, so the split does not show.

MetaRoad keeps this split when it builds a junction:

- A junction of road ends gets an actor of its own.
- A T-junction or a slip road is built into the actor of the road it joins; a crossing of one actor's roads, into that
  actor.
- A crossing of roads of two actors cuts each road in two. The far half moves into a new actor with the old actor's
  settings and Outliner folder; the junction gets an actor of its own.
- **Into New Actor** in the [Junction tool](/create-tools/JunctionTool.md) puts any junction's inside into a new actor.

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
actors. The same **Convert to MetaRoad Actor** is in the actor's right-click menu (section **MetaRoad**), the road's
right-click menu, and the mode panel while such an actor is selected.

- Each plain actor's roads move into a new MetaRoad actor of the same label, with the same ids and places. One
  {kbd}`Ctrl+Z` undoes it.
- A Blueprint actor is refused: set its parent class to MetaRoad (**Class Settings > Parent Class**).
- An actor of another class is refused: move its roads with **Attach To**.

## A junction's owner actor

A junction is kept on one actor, its owner, even where roads of several actors meet. MetaRoad picks it:

- A junction with an inside: the actor of its inside.
- A T-junction or a slip road with nothing inside: the actor of the road it joins.
- Two road ends joined: the actor of one of the two roads.

When those roads move to another actor, the junction follows them.

Junction mode lists the junctions of the selected actor. A junction kept on another actor is edited there:
**Select Owner Actor**, on its card or its right-click menu, selects that actor. **Technical Details** shows the owner
as **Stored On**.

## Why the split matters later

The split decides what rebuilds together after an edit and what bakes together: **Bake** makes one generated actor per
MetaRoad actor ([Baking](/baking/BakeStaticMesh.md)).

## See also

- [The Data Model](/concepts/DataModel.md)
- [Junctions](/concepts/Junctions.md)
- [The MetaRoad Workflow](/concepts/Workflow.md)
- [Junction Tool](/create-tools/JunctionTool.md)
- [Baking (Mesh Generation)](/baking/BakeStaticMesh.md)
