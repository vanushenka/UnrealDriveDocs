# Actors and Grouping

A MetaRoad actor holds roads, junctions, detail splines and the build settings of its mesh. It builds one mesh for each
**Sub Group** of its roads: roads of one actor and one **Sub Group** fuse into one surface. How you split the network decides what fuses, what rebuilds when you edit, and what Unreal culls and streams as one.

```{image} /img/concepts/actors-and-grouping-units.svg
:align: center
:alt: A MetaRoad actor with two Sub Groups builds two meshes; Bake writes them into one generated actor
```

## How to split

**Each junction, and each road between junctions, in its own actor.**

```{image} /img/concepts/actors-and-grouping-split.svg
:align: center
:alt: A small network split into four tinted MetaRoad actors: two for roads, one for a junction and one for an interchange
```

Inside one actor, a **Sub Group** splits the mesh the same way: put the junctions in one **Sub Group** and the streets between them in another. The block stays unpaved only if no **Sub Group** has roads that close a loop by themselves. A street that runs whole through its junctions closes it: cut it at the junctions first with [**Cut Through Roads**](/editing/JunctionMode.md#cut-through-roads). A **Sub Group** does not make edits cheaper: any change still rebuilds every mesh of the actor.

| Put in one actor | Why |
|---|---|
| A road, or roads joined end to end along one street | They rebuild and bake as one mesh |
| One junction's inside | It copies, streams and deletes as one thing |
| One interchange | The same, for all its ramps; give its bridges their own **Sub Group** ([below](#a-bridge-over-a-road)) |

## Many junctions in one actor

```{figure} /img/concepts/actors-and-grouping-one-actor-paved.png
:alt: A block of streets with its junctions in one actor and Sub Group: the area inside the block is paved over
Do not: a whole block in one actor and **Sub Group**. The ground inside the block is paved.
```

```{figure} /img/concepts/actors-and-grouping-own-actors.png
:alt: The same block with each junction and each road between junctions in its own actor: the inside of the block stays empty
Do: each junction and each road between them in its own actor. The block stays empty; the joints do not show.
```

What one big actor costs:

- **Paving.** A mesh is cut out along the outer edge of its roads only. Where its roads close a loop, the ground inside
  is paved wherever the lanes on the inner side are driving lanes.
- **Every edit rebuilds it all.** In the **Preview**, a change to any road rebuilds every mesh of its actor; selecting
  the actor builds the whole network.
- **One mesh for Unreal.** It is culled, given collision and streamed by World Partition as one piece.
- **One triangle budget.** A large mesh runs out of it sooner: "surface densification stopped after N vertices".
- **Smoothing reaches everything.** **Smooth** bends roads of one mesh that never touch, unless **Smooth Seams Only**
  is on ([Triangulation](/baking/Triangulation.md#smoothing)).

## A bridge over a road

```{figure} /img/concepts/actors-and-grouping-bridge-one-group.png
:alt: A bridge road and the road under it in one actor and Sub Group: the lower road climbs up to the deck where they cross
Do not: the bridge and the road under it in one actor and **Sub Group**. The lower road climbs to the deck.
```

```{figure} /img/concepts/actors-and-grouping-bridge-split.png
:alt: The bridge road in its own actor: the lower road stays flat and passes under the deck
Do: the bridge in its own actor, or its own **Sub Group**. The road passes under it.
```

One mesh has one height at each point. Where the two roads cross in plan, **Overlap Strategy** keeps one of them (by
default the higher), and the other ramps to it over **Overlap Radius**
([Triangulation](/baking/Triangulation.md#overlapping-roads-and-the-ground)). Two meshes never meet, so each keeps its
height.

## Where actors meet

The split does not show. Two meshes put the same vertices on the edge they share, and each takes the other's gutter
there. Give both actors the same density settings: a neighbor at a different **Triangle Size** leaves thin triangles,
and one at **None** a gap ([Triangulation](/baking/Triangulation.md#surface-density)).

## What MetaRoad splits for you

| You do | The result goes into |
|---|---|
| **Draw Spline** or **Roundabout** {{pro}}, then **Create New Actor** or **Add to Selected Actor** | A new MetaRoad actor, or the selected one |
| Build a junction of road ends | An actor of its own |
| Build a T-junction or a slip road | The actor of the road it joins |
| Build a crossing of one actor's roads | That actor: this is how a block ends up in one actor |
| Build a crossing of two actors' roads | An actor of its own; each road's far half moves into a new actor with the old one's settings |
| Any junction, with **Into New Actor** in the [Junction tool](/create-tools/JunctionTool.md) | A new actor |
| [OpenStreetMap](/integrations/OpenStreetMap.md) import, **Grouping** left at **Actor Per Road And Junction** | An actor for every road and every junction. **Single Actor** puts the whole area in one |
| [OpenDRIVE](/integrations/OpenDrive.md) import | An actor for every road and every junction |

## Move a road to another actor or Sub Group

To another actor:

1. Right-click the road and choose **Attach To**.
2. Pick a MetaRoad actor and click **Attach To**, or click **Create New Actor**. Its junctions move with it.

To another **Sub Group**:

1. Select the road.
2. In **Details**, type a name into **Sub Group**, or pick one of the actor's names from its list. Empty is a group too.

![The Sub Group row of a road's Details with its list open, showing (none) and Deck](/img/concepts/actors-and-grouping-sub-group.png)

Detail splines and crosswalks have the same **Sub Group**: give them the one of the road they lie on.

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
- [Triangulation](/baking/Triangulation.md)
- [Junction Tool](/create-tools/JunctionTool.md)
- [Bake](/baking/BakeStaticMesh.md)
