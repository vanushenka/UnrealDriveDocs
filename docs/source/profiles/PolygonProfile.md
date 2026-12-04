# Road Polygon Profile {{pro}}

A Road Polygon Profile holds flat closed shapes: a road arrow, a stop line, an island. The
[Polygon attribute](/attributes/PolygonAttribute.md) places them on a lane; the
[Mark Spline](/create-tools/MarkSplineTool.md) stamps them along a spline. A shape may have holes cut out of it.

![The Road Polygon Profile editor: a turn arrow drawn on the 2D canvas, one shape active and the others dimmed, Details on the right](/img/profiles/polygon-profile-editor.png)

Make one in the Content Browser (right-click → **Meta Road** → **Road Polygon Profile**). Double-click it to open the
2D canvas.

## The canvas

| You want | You do |
|---|---|
| Move a point or a tangent | Drag it |
| Select several points | Drag a rectangle on empty canvas, or {kbd}`Ctrl`+click |
| Nudge or delete the selected points | Arrow keys; {kbd}`Delete` |
| Add or remove a point | Right-click the outline → **Add Point Here**; right-click a point → **Delete Point** |
| Change a point's curve | Right-click it → **Interpolation Mode** |
| Add, copy, paste, delete a shape | Right-click → **Add Polygon**, **Copy Polygon**, **Paste Polygon**, **Delete Polygon**; or {kbd}`Ctrl+C`, {kbd}`Ctrl+V` |
| Pick the shape to edit | Click its fill or outline |
| Pan, zoom | Drag with the middle or right mouse button; the wheel |

## Holes

```{video} /img/profiles/polygon-profile-add-hole.mp4
:autoplay:
:loop:
:muted:
:playsinline:
```

| Right-click on | Entry | What it does |
|---|---|---|
| A shape's fill | **Add Hole in Polygon N** | Cuts a new square hole there |
| A shape's fill | **Paste as Hole in Polygon N** | Pastes the copied shape as a hole |
| A shape inside another | **Make Hole of Polygon N** | Turns the shape into a hole of the one around it |
| A hole | **Detach Hole** | Turns the hole back into a shape |

A hole has no properties of its own: it takes its shape's. Holes go one level deep.

```{important}
A hole must lie wholly inside its shape and must not overlap another hole. **Make Hole of** is offered only where it
does. A hole that breaks this later is left out of the mesh with a warning, and the shape is solid there.
```

## Properties of a shape

| Property | Default | What it does |
|---|---|---|
| `Road Zone` | -- | The shape's [zone](/concepts/RoadZones.md): its material and color |
| `Texture` | -- | `Angle` (deg), `Scale` (times the road's UV density) and `Shift` (cm): see [Texturing](/baking/Texturing.md#per-shape-texture-group) |
| `Surface Mode` | `Overlay` | Laid on the road. `Inlay` sets it into the surface; `Surface` makes it ground. See [Surface Mode](/baking/Overlays.md#surface-mode) |
| `Chord Tolerance` | 2 cm | How far a curved outline may stray from its straight segments. Lower is smoother, with more vertices |

## See also

- [Polygon Attribute](/attributes/PolygonAttribute.md): place a shape on a lane.
- [Mark Spline Tool](/create-tools/MarkSplineTool.md): stamp shapes along a spline.
- [Profiles](/profiles/Profiles.md): the arrows MetaRoad ships.
