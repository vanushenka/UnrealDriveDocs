# Intersections and Junctions

MetaRoad does not have special types or classes that could be responsible for creating intersections or junctions. Instead, MetaRoad offers the ability to link multiple `URoadSplineComponent` together. In turn, a group of linked `URoadSplineComponent` can naturally represent an intersection or junctions.

```{note}
**Connections vs. grouping.** *Connections* (this page) wire the **lane graph** — which lane flows into which — and drive
traffic and ZoneGraph. That is a different thing from **spline grouping**, which decides *which splines bake into one
seamless mesh* (see [Bake: spline grouping](/concepts/Workflow.md#bake-spline-grouping)). A real junction needs **both**:
connect the lanes here, and keep the junction's splines in one actor + `SubGroup` so they bake as a single surface.
```

As mentioned earlier, each Road Lane has a direction. Along this direction, there is a **Lane Predecessor Connection** at the beginning and a **Lane Successor Connection** at the end. Similarly, each `URoadSplineComponent` spline also has a direction, a beginning, and an end. These beginnings and ends are a **Road Predecessor Connection** and **Road Successor Connection**.  
![Road and lane predecessor and successor connections on a spline](/img/connections.png "Road and Lane Connections")  

There are only two rules for linking:
  * **Road Successor Connection** -> **Lane Predecessor Connection** (one-to-many connection)  
    ![A Road Successor Connection linking to Lane Predecessor Connections](/img/predecessor-to-successor.png) 
  * **Road Predecessor Connection** -> **Lane Successor Connection** (one-to-many connection)  
    ![A Road Predecessor Connection linking to Lane Successor Connections](/img/successor-to-predecessor.png)

These two rules are sufficient to model any intersections or interchanges, even the most complex ones.  
![A complex junction modeled from several linked road splines](/img/junction.png)  

## The interior of a junction

The area a junction's linked splines enclose is **paved as a surface of its own**, not left as a gap the lanes
cover. It takes the Zone Type named by `Island Zone Type` in the Drive Surface build settings — **`Undirected`** by
default — so it gets its own material slot and its own texture frame rather than inheriting whichever lane happened
to be nearest.

That has three consequences worth knowing: assign a material to `Undirected` in
[Project Settings](/concepts/RoadZones.md#zone-types-project-wide) or the interior comes out unassigned; the
interior can carry its own [decal](/baking/Decals.md) via `Include Junction Interior`; and the
[rut mask](/baking/Texturing.md#vertex-color) can fade wear out across it, since a junction middle has no rut
direction at all.

## See also

- [Bake: spline grouping](/concepts/Workflow.md#bake-spline-grouping) — keep a junction's splines in one actor + `SubGroup` so they bake seamlessly.
- [Intersection Tool](/create-tools/IntersectionTool.md) *(Pro)* — generate and wire a junction from road ends automatically.
- [Build a T-Junction Manually](/getting-started/QuickStartTJunctionManual.md) — a hands-on walkthrough.
