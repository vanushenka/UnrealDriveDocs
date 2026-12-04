# Road Polygon Profile {{pro}}

A Road Polygon Profile holds flat closed shapes, such as a road arrow, a stop line or an island, with holes if
you need them.

![The Road Polygon Profile editor with a turn arrow on the 2D canvas](/img/profiles/polygon-profile-editor.png)

## Make one

1. In the Content Browser, right-click → **Meta Road** → **Road Polygon Profile**.
2. Double-click it to open the 2D canvas.

## The canvas

| You want | You do |
|---|---|
| Pick the shape to edit | Click its fill or outline: the others dim |
| Edit points | Drag a point or a tangent. Drag a rectangle or {kbd}`Ctrl`+click to select several; arrow keys nudge them, {kbd}`Delete` deletes them |
| Add or delete a point | Right-click the outline → **Add Point Here**; right-click a point → **Delete Point** |
| Change a point's curve | Right-click it → **Interpolation Mode** |
| Add, copy or delete a shape | Right-click → **Add Polygon**, **Copy Polygon**, **Paste Polygon**, **Delete Polygon**; or {kbd}`Ctrl+C`, {kbd}`Ctrl+V` |

## Holes

```{video} /img/profiles/polygon-profile-add-hole.mp4
:autoplay:
:loop:
:muted:
:playsinline:
```

| Right-click on | Entry |
|---|---|
| A shape's fill | **Add Hole in Polygon N** (a square hole), **Paste as Hole in Polygon N** |
| A shape inside another | **Make Hole of Polygon N**: it becomes a hole of the one around it |
| A hole | **Detach Hole**: it becomes a shape again |

N is the shape's number, counted from 0. A hole takes its shape's properties and cannot have holes of its own.

## Properties of a shape

| Property | Default | What it does |
|---|---|---|
| **Road Zone** | -- | The shape's [zone](/concepts/RoadZones.md): its material and color |
| **Texture** | -- | How the texture lies on the shape: see [Texturing](/baking/Texturing.md#per-shape-texture-group) |
| **Surface Mode** | **Overlay** | How deep the shape sits in the road: see [Surface Mode](/concepts/RoadZones.md#surface-mode) |
| **Chord Tolerance** | 2 cm | How far a curved outline may stray from the straight segments that draw it. Lower: smoother, more vertices |

## Use it

Place the shapes on a lane with the [Polygon Attribute](/attributes/PolygonAttribute.md), or at a spacing along a
spline with the [Mark Spline Tool](/create-tools/MarkSplineTool.md).

## Traps

- A hole must lie inside its shape and not overlap another hole; **Make Hole of** appears only then. A hole that
  breaks this later is left out of the mesh with a warning: the shape is solid there.

## See also

- [Profiles](/profiles/Profiles.md): the arrows MetaRoad ships.
