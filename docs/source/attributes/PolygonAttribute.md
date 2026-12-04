# Polygon Attribute {{pro}}

Stamps a flat shape onto the road at one spot: stop lines, arrows, give-way triangles, hatching, bus-stop boxes.

![A turn arrow and a give-way triangle stamped on a lane, each at its own key](/img/attributes/polygon-stamps.png)

## Where it goes

Any lane, the center lane too.

## Properties

Each key places one copy of a [Road Polygon Profile](/profiles/PolygonProfile.md), the asset that holds the outline and
its road zone. A key is a stamp, not a stretch: the shape stands at its key and does not run on to the next one. It
follows the road's slopes, along and across.

| Property | Default | What it does |
|---|---|---|
| **Profile** | none | The Road Polygon Profile stamped at this key |
| **Alpha** | 0.5 | Where across the lane the stamp stands: 0 the inner edge, 0.5 the middle, 1 the outer edge. Drag the key sideways to set it |
| **Alpha** on the center lane | 0.5 | Where across the road: 0 the left edge, 0.5 the reference line, 1 the right edge |

Whether the stamp lies on top of the road (**Overlay**, the default) or is woven into it is each polygon's **Surface Mode**, set in the profile: see
[Surface Mode](/concepts/RoadZones.md#surface-mode). The profile's [holes](/profiles/PolygonProfile.md#holes) are cut
out of the stamp.

## Stamp by dropping

Select a lane and drag a Road Polygon Profile onto it: a new stamp lands where you release
([Attribute Mode](/editing/AttributeMode.md#drop-an-asset-on-a-lane)).

```{video} /img/attributes/polygon-drag-drop.mp4
:autoplay:
:loop:
:muted:
:playsinline:
```

## See also

- [Road Polygon Profile](/profiles/PolygonProfile.md): draw the shapes this attribute stamps.
- [Attribute Mode](/editing/AttributeMode.md): add and edit keys along a lane.
- [Attributes](/concepts/Attributes.md): how attributes work.
