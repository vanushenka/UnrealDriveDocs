# Detail Splines

A detail spline adds a marking or a sidewalk island on top of the roads of a MetaRoad actor. It has no lanes and
belongs to no junction: it only adds geometry, built into the same mesh as the roads.

![A road actor with a chevron island, stamped arrows, a sidewalk island and a crosswalk drawn on its roads](/img/details/detail-splines-overview.png)

## The three kinds {{pro}}

| Kind | Draws | Shape | Tool |
|---|---|---|---|
| Mark spline | Painted lines; chevron islands (V-shaped stripes where lanes split or merge); stamped shapes such as arrows; a fill or a pattern of lines inside a closed loop | An open or closed curve | [Mark Spline Tool](/create-tools/MarkSplineTool.md) |
| Sidewalk spline | A raised island of sidewalk with a curb around its edge | Always a closed curve | [Sidewalk Spline Tool](/create-tools/SidewalkSplineTool.md) |
| Crosswalk | Stripes across a road | A straight strip with a handle at each end; it does not follow the road | [Draw Crosswalk Tool](/create-tools/DrawCrosswalkTool.md) |

Select one MetaRoad actor that holds a road, then draw. The new spline becomes a component of that actor. The rest
of this page is about mark and sidewalk splines.

## Where clicks land

The three tools share these options:

| Option | Default | What it does |
|---|---|---|
| **World Objects** | on | Clicks land on objects in the level |
| **Ground Plane** | on; off in the Crosswalk tool | Where nothing is hit, clicks land on the plane through the world's origin |
| **Click Offset** | 5 | Height of the points above the surface hit, cm |

## Selecting and editing points

A spline shows its points only while it is selected. Click its stripe, fill or outline to select it. Then click a
point or a segment.

A point linked to a road's point sits on it, and a click there picks the road's point. Click about 12 px beside it to
pick the detail spline's point.

Right-click a point or a segment:

| Entry | On | What it does |
|---|---|---|
| **Spline Point Type** | a point | **Linear**, **Constant** (a step), or a curve: **Auto** (smooth), **Aligned** (smooth; the point's two handles keep their own lengths), **Broken** (a corner) |
| **Magnetic Segment** | a point, a segment | The segment follows the road ([Magnetic segments](#magnetic-segments)). On a point: the segment leaving it |
| **Unlink** | a point | The point stops following the road and moves freely |
| **Add Spline Point Here** | a segment | Adds a point at the cursor |
| **Delete Spline Point**, **Duplicate Spline Point** | a point | As on any spline |
| **Closed Loop** | both | Closes or opens the spline |

A linked point is always **Broken**: the road sets its tangents, so **Auto** and **Aligned** are gray.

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
3. Drop it on one. The nearest one within **Link Snap Radius Pixels** (20 px, Project Settings) turns bold, and the
   point snaps to it. Dropped elsewhere, the point stays unlinked.

Where lane corners meet at one spot, move the cursor toward the lane you mean until its corner turns bold. Not
offered: a corner another point of the same spline holds, and the points of this spline or of a spline linked to it.
{kbd}`Alt`-drag does not link: it copies the point, as on any spline, and the copy is unlinked.

### Magnetic segments

A **Magnetic Segment** follows the road between two linked ends: along a lane edge, or across the road at a lane's
start or end. Unlinked points between the ends slide along that line. A linked point in the middle splits the segment
in two. If the ends share no line, the segment stays an ordinary curve.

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
| **Sub Group** | empty | Which mesh of the actor it is built into. Use the **Sub Group** of the roads it lies on ([Actors and Grouping](/concepts/ActorsAndGrouping.md#how-to-split)) |
| **Chord Tolerance (cm²)** | 1.0 | How closely the mesh follows the curve, as a squared distance: 1.0 is within 1 cm. Lower is smoother and heavier |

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
