# Spline Mode

```{note}
This is the **Spline** tile in the **Edit** palette of the Meta Road editor mode
(see [The Meta Road Editor Mode](/editor-mode/MetaRoadEditorMode.md)). Unlike the other edit sub-modes, the spline
editor is **also available outside the Meta Road mode** — just select an `AMetaRoad` in the level.
```

![Spline sub-mode active in the Meta Road palette](/img/spline-mode2.png)

**Spline Mode** lets you edit a `URoadSplineComponent` like an ordinary Unreal spline — create and delete nodes and
edit tangents. This is the editing mode for the [Road Reference Line](/concepts/RoadModel.md#road-reference-line). The
spline is drawn pink in this mode.

![Editing a road spline's nodes and tangents in the viewport](/img/spline-edit.gif)

## Selection

In the **Details** panel, the **Selection** group edits the selected **spline node**:

![The Details Selection group for a selected spline node](/img/spline-selection.png)

## Arc node

You can also assign a node the **Arc** type for circular-arc segments:

![Setting a spline node to the Arc type for a circular segment](/img/spline-arc.gif)

## Connections

You manage the road's endpoint connections in this mode (see
[Intersections and Junctions](/concepts/Junctions.md)):

![Editing a road's endpoint connections in Spline Mode](/img/spline-conn.gif)

### Starting a road from a lane

With a road selected, hold **Space**: white arrows mark the lanes a new road can start from, also inside a built junction
(see [Drawing inside a junction](/create-tools/DrawSplineTool.md#drawing-inside-a-junction)). Click one to draw from it.

### Ending a road on a section boundary

A road end let go on another road's body **snaps onto a section boundary** (or the near side's own lane-section
boundary) when it is let go within **20 screen pixels** of it — a slip road, an entry, or a T whose axis meets the
boundary. A marker shows the boundary while you hold the end over it, and the status line says
"on the section boundary at S=…". A crossing over a boundary is allowed and does not snap.

<!-- ![A slip road let go near a 3 -> 2 lane step, snapping onto the section boundary](/img/slip-road-boundary-snap.gif) -->

- **To land near a boundary but not on it**, zoom in: the snap distance is in pixels, so it shrinks in the world.
- **A deceleration or acceleration lane** is a staircase of lane counts: split the section where the ramp meets the
  road and add (or delete) the outer lane in one piece ([Section Mode](/editing/SectionMode.md#adding-and-removing-lanes)),
  then drop the ramp's end on that boundary — it takes the lane that ends (exit) or begins (entry) there.
- A boundary another junction already stands on does not snap; let go right on it and the landing is refused.
- If the ramp lands where the road loses a lane it does not take (or gains one it does not feed), the status line says
  "the host's lane N ends here — nothing continues it": add or delete that lane so every lane has a way.

## See also

- [Road Reference Line](/concepts/RoadModel.md#road-reference-line) — the data this mode edits.
- [Intersections and Junctions](/concepts/Junctions.md) — the endpoint connections you wire here.
- [Draw Spline Tool](/create-tools/DrawSplineTool.md) — create new road splines.
