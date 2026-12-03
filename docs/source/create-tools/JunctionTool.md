# Junction Tool

```{note}
This is the **Junction** tile in the **Create** palette of the Meta Road editor mode
(see [The Meta Road Editor Mode](/editor-mode/MetaRoadEditorMode.md)). Free and Pro since 4.0.
```

![Junction tool active in the Create palette](/img/intersection-mode.png)

This tool builds a [junction](/concepts/Junctions.md) from the road ends you click: the junction and its inside — the
turns, the stubs, the surface — in one step, with a preview of exactly what **Accept** will leave. It also opens by
itself on a junction: after a drag that built one (a T, a slip road, a crossing) and from **Change Arms…** in
[Junction Mode](/editing/JunctionMode.md).

## Supported Junction Types

- **T-junction**, **X-junction** and more arms — road ends meeting round one point
- **On a road's body** — a T or a crossing on a road that carries on
- **Multi-lane** — roads with different lane counts on each arm; the tool matches lanes automatically

For an interchange or ramps, draw the roads with the [Draw Spline Tool](/create-tools/DrawSplineTool.md), then make
them one junction in [Junction Mode](/editing/JunctionMode.md) (**Assemble** → **Make Junction**, or **Find Junctions** →
**Create Junction**). Roundabouts: the [Roundabout Tool](/create-tools/RoundaboutTool.md) {{pro}}.

## Workflow

1. Activate the **Junction** tile in the **Create** palette. You do **not** pre-select the roads.
2. **Click the nodes** that meet: a road end, a section boundary on a road's body, or a road's body with **Space** held
   (a new cut there). Click a node again to take it off. The roads may belong to any MetaRoad actors.
3. Watch the preview, set the turn directions and the options, then **Accept**. **Cancel** builds nothing.

![Selecting road ends to build an intersection](/img/intersection-create.gif)

Where the junction goes: a junction of road ends only gets **an actor of its own** (the roads stay in theirs); one with a node on a road's body is
built in that road's actor. Tick **Into New Actor** to put it in a new actor anyway.

Road ends that meet at one point, or stand too close for the corners, are set back along their roads on Accept; the
**Ends Set Back** line in the panel says by how much.

## Turn Directions

**Right-click** a driving lane's direction marker to open the **Traffic Direction** menu and choose which movements that
entering lane allows:

- tick **Forward**, **Left**, **Right** -- any combination; all three is every legal direction;
- untick all three -- **No Entry**, the lane is closed;
- **Default** -- what the junction builds by itself.

A direction the lane cannot drive here is greyed out. A marker you set turns **yellow**. The arrows are written on **Accept**; **Cancel** takes them back.

These settings drive how MetaRoad routes lane connectivity through the junction, and feed AI navigation (ZoneGraph) so it
generates the correct traversal lanes:

![Setting per-lane turn directions from the right-click menu](/img/intersection-turn.gif)

## Properties

Options in the tool's **Details** panel:

| Property | Default | Description |
|----------|---------|-------------|
| `Forward Splines` | on | Straight-through movements between arms that face each other |
| `Turn Splines` | on | Left and right turns between neighbouring arms |
| `Arm Stubs` | on | A short road, `Forward Indent` deep, in front of every road end; off, the turns start right at the road ends |
| `Forward Indent` | 600 | Depth of those stubs, cm |
| `Arm Stub in Mouth` | on | Shown only where a road end comes into another road's side (a T with pavements): a stub in front of that end too |
| `Into New Actor` | off | Put the junction in a new actor even where a node stands on a road's body |
| `Control` | None | On a junction the tool opened on: `None`, `Uncontrolled`, `Stop`, `Yield`, `Signal` |
| `Pairing Mode` | — | Shown, not set: `Auto` (the junction's own movements) or `Exhaustive` (your arrows are the list) |

**Rebuild** rebuilds at once and keeps the tool open; **Dissolve** removes the selected junction.

## Next steps

- Edit the junction later — arrows, options, **Rebuild** — in [Junction Mode](/editing/JunctionMode.md).
- For lane-drop or merge scenarios, add asymmetric lane sections to the approach roads before running the tool
  (see [Asymmetric Lane Sections](/concepts/RoadModel.md#asymmetric-lane-sections)).
- To generate the mesh, **bake** the junction's actor (see [Baking](/baking/BakeStaticMesh.md) and
  [Spline grouping](/concepts/Workflow.md#bake-spline-grouping)).
