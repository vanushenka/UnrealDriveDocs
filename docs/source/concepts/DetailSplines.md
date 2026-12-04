# Detail Splines

A detail spline adds a marking or a sidewalk island on top of the roads of a MetaRoad actor. It has no lanes and
belongs to no junction: it only adds geometry, built into the same mesh as the roads.

![A road actor with a chevron island, stamped arrows, a sidewalk island and a crosswalk drawn on its roads](/img/details/detail-splines-overview.png)

## The three kinds {{pro}}

| Kind | Draws | Shape | Tool |
|---|---|---|---|
| Mark spline | A painted line, chevron islands, stamped shapes such as arrows, a fill or a hatch inside a closed loop | An open or closed curve | [Mark Spline Tool](/create-tools/MarkSplineTool.md) |
| Sidewalk spline | A raised island of sidewalk with a curb round its edge | Always a closed curve | [Sidewalk Spline Tool](/create-tools/SidewalkSplineTool.md) |
| Crosswalk | Stripes across a road | A straight strip with a handle at each end; it does not follow the road | [Draw Crosswalk Tool](/create-tools/DrawCrosswalkTool.md) |

Each is drawn on the one selected MetaRoad actor that holds a road, and becomes a component of that actor. The rest
of this page is about mark and sidewalk splines.

## Selecting and editing points

A spline shows its points only while it is selected. Click its stripe, fill or outline, then a point or a segment.

Right-click a point or a segment:

| Entry | On | What it does |
|---|---|---|
| **Spline Point Type** | a point | **Linear**, **Constant**, or a curve: **Auto** (smooth), **Aligned** (smooth, each tangent its own length), **Broken** (a corner) |
| **Magnetic Segment** | a point, a segment | The segment follows the road. On a point: the segment leaving it |
| **Unlink** | a point | The point stops following the road and moves freely |
| **Add Spline Point Here** | a segment | Adds a point at the cursor |
| **Delete Spline Point**, **Duplicate Spline Point** | a point | As on any spline |
| **Closed Loop** | both | Closes or opens the spline |

A linked point is always **Broken**: the road sets its tangents, so **Auto** and **Aligned** are grey.

## Linking points to the road

A linked point sticks to the road: edit the road, and the point moves with it.

```{video} /img/details/detail-splines-link.mp4
:autoplay:
:loop:
:muted:
:playsinline:
```

1. Select one point.
2. Drag it with the move gizmo. The actor's lane corners, road points and other detail splines' points light up.
3. Drop it on one. It snaps to the nearest within **Link Snap Radius Pixels** (20 px, Project Settings), drawn bold.
   Dropped elsewhere, the point stays unlinked.

Where lane corners meet at one spot, move the cursor toward the lane you mean until its corner turns bold. A corner
another point already holds is not offered.

### Magnetic segments

A **Magnetic Segment** follows the road between two linked ends: along a lane edge, or across the road at a lane's
start or end. Unlinked points between the ends slide along that line; a linked point in the middle splits the
stretch in two. Where the ends lie on no common line, the segment stays an ordinary curve.

![A sidewalk island whose magnetic segments, drawn as green dashes, follow a lane edge between two linked points](/img/details/detail-splines-magnetic.png)

| In the viewport | Means |
|---|---|
| Green dashed segment | **Magnetic Segment** is on |
| Green dot on a point | The point is linked |
| Red dot on a point | The point's link names a road or point that is gone |

### The panel

Select points and open **Selected Points** > **Point Settings** in the Details panel:

| Row | What it does |
|---|---|
| **Node Link** | What the point is linked to: a name, `None`, `Multiple`, or `Stale — target missing` in red |
| **Break Link** | Unlinks; the point stays where it is |
| **Magnetic Segment** | As in the menu |
| **Tangent Mode** | **Auto**, **Aligned** or **Broken** for every selected point |

Each kind's own point settings follow in the same group (see its tool's page).

## Settings of every detail spline

| Setting | Default | What it does |
|---|---|---|
| **Sub Group** | empty | The actor's mesh it is built into: give it its roads' **Sub Group** ([Actors and Grouping](/concepts/ActorsAndGrouping.md#how-to-split)) |
| **Chord Tolerance (cm²)** | 1.0 | How near the mesh keeps to the curve: 1.0 is within 1 cm. Lower is smoother, with more vertices |

A closed spline flattens the [Landscape](/integrations/Landscape.md#detail-splines) under the area it encloses; an
open one leaves the landscape alone.

```{important}
Dragging several points moves none if one of them is linked. Unlink it first, or drag it alone.
```

## See also

- [Mark Spline Tool](/create-tools/MarkSplineTool.md)
- [Sidewalk Spline Tool](/create-tools/SidewalkSplineTool.md)
- [Draw Crosswalk Tool](/create-tools/DrawCrosswalkTool.md)
- [Overlays and Surface Mode](/baking/Overlays.md)
