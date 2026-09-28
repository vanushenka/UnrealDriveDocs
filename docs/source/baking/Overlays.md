# Overlays and Surface Mode

Paint on a road is not the road. **Surface Mode** says how deeply a filled surface takes part in the road body,
and the **Overlays** layer is what builds the surfaces that take no part in it at all — crosswalk stripes,
chevron islands, stamped arrows — by cutting them out of the *finished* road and laying them just above it.

<!-- ![The same crosswalk in the three surface modes, wireframe: Surface and Inlay split the lane edges under the stripes, Overlay leaves them whole](/img/surface-modes-wireframe.png) -->

## Surface Mode

One axis, three steps — each step is one step less "part of the road".

| Mode | The surface… | Use it for |
|------|--------------|------------|
| `Surface` | is the road body here: it is woven into the road mesh and **sets the height** of every vertex it shares with its neighbours | carriageway, pavement, a refuge island, a raised platform |
| `Inlay` | is set flush **into** the body — still woven in, but never a source of height | a stop line that must follow the asphalt exactly without embossing a crease under itself |
| `Overlay` | is laid **on top**: it never enters the road mesh, so it splits no lane edge and adds no vertex — and may therefore cross a kerb, a lane seam or a zone boundary freely | crosswalks, arrows, hatching, chevrons |

```{tip}
`Overlay` is the cheaper one, and the difference is not small: on the test map that ships with the plugin,
moving the markings out of the road mesh took it from **397 vertices / 581 triangles to 321 / 429**. Weaving a
zebra into the lanes it crosses costs a vertex at every intersection of every stripe with every lane edge.
```

### Where it is set

Surface Mode belongs to whatever *produces* the surface, not to its Zone Type — so one road can hold painted
arrows and a raised platform that share a Zone Type and still behave differently.

| Producer | Where | Default |
|----------|-------|---------|
| [Crosswalk](/create-tools/DrawCrosswalkTool.md) | `Surface Mode` on the component | `Overlay` |
| [Mark spline](/create-tools/MarkSplineTool.md) — chevrons | `Surface Mode` in the Chevron Profile group | `Overlay` |
| [Mark spline](/create-tools/MarkSplineTool.md) — looped zone fill | `Surface Mode` in the **Looped Road Zone** group | `Surface` |
| A closed **road** spline's fill | `Surface Mode` in the **Looped Road Zone** group | `Surface` |
| [Polygon Profile](/profiles/PolygonProfile.md) shapes — stamps and the [Polygon attribute](/attributes/PolygonAttribute.md) | `Surface Mode` on the polygon entry, in the asset | `Overlay` |
| A Blueprint fill (`IRoadFeatureInterface`) | `Surface Mode` on its `FRoadPolygonData` | `Surface` |
| Lanes and sidewalk splines | — always the road body | `Surface` |

## The Overlays layer

The settings are the **Overlays** section of the road's
[build settings](/baking/Triangulation.md#where-to-find-these-settings). It bakes into its own mesh
(`RoadOverlays`), separate from the road surface.

| Property | Default | Meaning |
|----------|---------|---------|
| `Build` | on | Off = no overlay mesh at all. The fills are still absent from the road surface — that is what the mode means, not what this switch does |
| `Override Materials` | *(empty)* | Replace a Zone Type's mesh material for this road's overlays only |
| `Z Offset` | 0.2 cm | How far the overlay is lifted, along world Z. Enough to beat z-fighting and no more: a lift throws a hard shadow off its own edge — 2 cm gives a 23 cm dark rim at a 5° sun |
| `Overlap Mode` | `Cut` | Where two overlays cover the same ground: `Cut` keeps the topmost, `Union` merges them into one piece, `Keep` leaves them coincident (only safe when they cannot really overlap) |
| `Zone Type Filter` | *(empty = any)* | Zone types an overlay may be laid on. It **cuts** rather than rejects — a stripe straddling a kerb keeps its carriageway half and loses the pavement one |
| `Collision` | — | Baked into the overlay mesh. Overlays usually want it off |

## When Overlay is not possible

Two cases cannot be stamped, and both fall back to `Inlay` with a warning in the build log rather than
disappearing:

- **A looped zone fill.** Its outline is sampled from the spline while the road is being built and never
  becomes a standalone shape, so there is nothing to hand the stamp.
- **A fill in a sub-group with no road spline.** A stamp is cut out of the road surface under it; a sub-group
  holding only a mark spline builds no road surface, so there is nothing to cut from. Put the fill in the same
  sub-group as the road to get a real overlay.

```{important}
**Breaking change in 3.3.0.** `Is Decal` is gone from Zone Types, and there is **no migration** — see
[Road Zones](/concepts/RoadZones.md#surface-mode-replaces-is-decal) for the two places existing content changes.
Baked roads also gain a `RoadOverlays` mesh: markings that used to be part of `RoadSurface` now live there, so
check any material assignment made by slot index, and any PCG graph filtering on `Marking` in the surface's
zone types.
```

## See also

- [Road Zones and Zone Types](/concepts/RoadZones.md) — what a surface is *paved with*, which is the other question.
- [Decals](/baking/Decals.md) — a **different** layer, despite the name.
- [Triangulation](/baking/Triangulation.md) — the settings every layer shares.
