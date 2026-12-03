# Intersections and Junctions

Every place where roads meet is a **junction**, kept on a MetaRoad actor: two road ends joined, a slip road, a T, a
crossing, a whole interchange. It is one kind of object for all of them — what it is follows from its shape, and the
roads themselves stay plain roads.

<!-- ![Junction Mode over three junctions: two road ends joined, a T on a road's body, a crossing](/img/junction-kinds.png) -->

## What a junction holds

| | |
|---|---|
| **Seams** | the lines where it meets its roads: a road end, or a section boundary on a road's body |
| **Inside** | the roads that are the junction: the turns and stubs the solver built, or ramps you drew. Two road ends joined have none |
| **Movements** | which lane may drive into which — set with the lane arrows |
| **Control** | `None`, `Uncontrolled`, `Stop`, `Yield`, `Signal` |
| **Build options** | how the inside is built: `Forward Splines`, `Turn Splines`, `Arm Stubs`, `Forward Indent` |

You see and edit all of it in [Junction Mode](/editing/JunctionMode.md); the actor's Details list its junctions
under **Network → Junctions**.

Without arrows a junction drives what it builds by itself: straight on, the turn to the kerb from the outermost lane,
the far turn from the innermost. Traffic, ZoneGraph and the exporters read the lanes' connections from the junctions.

## Making a junction

| You do | You get |
|--------|---------|
| Drag a road end onto another road's end ([Spline Mode](/editing/SplineMode.md)) | two ends joined: the road goes on as the other road |
| Let a road end go on another road's body with **Space** held | a slip road or a T — or, dragged across the road, a crossing — built for you |
| Drag or draw a road across a road of another actor | both cut where they cross, into a junction in an actor of its own |
| Click road ends with the [Junction Tool](/create-tools/JunctionTool.md) | a junction of those ends, with a preview first |
| Hold the seams round roads you drew, in [Junction Mode](/editing/JunctionMode.md) → **Assemble** → **Make Junction** (or **Find Junctions** → **Create Junction**) | one junction of them: ramps, an interchange |
| Call the **MetaRoad → Network** nodes in Blueprint or C++ | the same in a running game — see [Building Roads at Runtime](/baking/RuntimeBuild.md) |

<!-- ![Dragging a road end onto a road's body with Space held, landing as a T](/img/junction-drag-t.gif) -->

**Where it lives.** A built junction of road ends gets an actor of its own; a junction on a road's body (a slip road,
a T) lives in that road's actor; two road ends joined stay with their roads. Roads, junctions and interchanges each in their own actor keeps them easy to copy, stream
and bake (see [Bake: spline grouping](/concepts/Workflow.md#bake-spline-grouping)).

```{important}
**A 3.x level** is converted when you first open it in 4.0: every connection becomes a junction, and the level is
marked modified — save it. There is no way back, so back the project up first. Open and save every 3.x level in the
4.0 editor before you cook it: a level cooked without that has no junctions in the game.
```

## The interior of a junction

The area a junction's roads enclose is **paved as a surface of its own**, not left as a gap the lanes
cover. It takes the Zone Type named by `Island Zone Type` in the Drive Surface build settings — **`Undirected`** by
default — so it gets its own material slot and its own texture frame rather than inheriting whichever lane happened
to be nearest.

That has three consequences worth knowing: assign a material to `Undirected` in
[Project Settings](/concepts/RoadZones.md#zone-types-project-wide) or the interior comes out unassigned; the
interior can carry its own [decal](/baking/Decals.md) via `Include Junction Interior`; and the
[rut mask](/baking/Texturing.md#vertex-color) can fade wear out across it, since a junction middle has no rut
direction at all.

## See also

- [Junction Mode](/editing/JunctionMode.md) — select a junction, set its arrows, control and shape, or Dissolve it.
- [Junction Tool](/create-tools/JunctionTool.md) — build a junction from road ends.
- [Bake: spline grouping](/concepts/Workflow.md#bake-spline-grouping) — how a junction's roads bake into one surface.
