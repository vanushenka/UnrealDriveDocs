# Polygon Attribute {{pro}}

Stamps a flat shape onto the road at one spot: stop lines, arrows, give-way triangles, hatching, bus-stop boxes.

![A turn arrow and a stop line stamped on a lane, each at its own key](/img/attributes/polygon-stamps.png)

Each key places one copy of a [Road Polygon Profile](/profiles/PolygonProfile.md), the asset that holds the outline and
its road zone. A key is a stamp, not a stretch: the shape stands at its key and does not run on to the next one. The
shape follows the road's slopes and crossfall. It goes on any lane and on the center lane.

## Properties

| Property | Default | What it does |
|---|---|---|
| **Profile** | none | The Road Polygon Profile stamped at this key. |
| **Alpha** | 0.5 | Where across the lane the stamp stands: 0 the inner edge, 0.5 the middle, 1 the outer edge. On the center lane it spans the road: 0 the left edge, 0.5 the reference line, 1 the right edge. Drag the key sideways in the viewport to set it. |

Whether the shape lies on top of the road (**Overlay**, the default) or is woven into it is the profile's **Surface
Mode**, set on each of its polygons: see [Surface Mode](/baking/Overlays.md#surface-mode). A profile's [holes](/profiles/PolygonProfile.md#holes)
are cut out of the stamp.

To add a stamp fast, select a lane and drag a Road Polygon Profile from the Content Browser onto it: a new key lands
where you release, and the lane's other stamps stay.

```{video} /img/attributes/polygon-drag-drop.mp4
:autoplay:
:loop:
:muted:
:playsinline:
```

## See also

- [Road Polygon Profile](/profiles/PolygonProfile.md): draw the shapes this attribute stamps.
- [Attribute mode](/editing/AttributeMode.md): add and edit keys along a lane.
- [Attributes](/concepts/Attributes.md): how attributes work.
