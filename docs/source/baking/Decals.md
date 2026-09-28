# Decals

The **Decals** layer is a thin copy of the road surface lifted a few centimetres above it, carrying the **Decal
Material** of each [Zone Type](/concepts/RoadZones.md#zone-types-project-wide) — ruts, tire tracks, wear. It bakes
into its own mesh (`RoadDecals`), so the surface itself is untouched. A zone type with no Decal Material builds no
decal.

The settings are the **Decals** section of the road's
[build settings](/baking/Triangulation.md#where-to-find-these-settings).

```{note}
**Not the [Overlays](/baking/Overlays.md) layer**, despite the name. Decals lift a *copy of the road surface*
and are driven by a Zone Type's **Decal Material** — you author no shape. Overlays build a *shape you drew*
(a crosswalk, an arrow) that was kept out of the road mesh. The two are independent and can both be on.
```

<!-- ![A junction with the decal layer on: tire tracks following each lane, two tracks where two roads cross](/img/decals-junction.png) -->

## Decal

| Property | Default | Meaning |
|----------|---------|---------|
| `Build` | on | Off = no decal mesh at all |
| `Override Materials` | *(empty)* | Replace a zone type's decal material for this road only |
| `Include Junction Interior` | off | Also lay a decal over the filled interior of a junction. It takes the decal material of the interior's zone type (`Island Zone Type` on the Drive Surface, `Undirected` by default) — give that type a Decal Material or nothing is built |
| `Decal Offset` | 3 cm | How far above the road the decal sits. Just enough to avoid z-fighting; too much and it floats at a grazing angle |
| `Collision` | — | Baked into the decal mesh. Decals usually want it off |

## Overlap budget

Where lanes merge, fork and cross, several decals land on the same ground, and each is drawn in full — a junction
stacking eight deep costs eight rut materials per pixel. The budget caps that.

| Property | Default | Meaning |
|----------|---------|---------|
| `Limit Overlapping Decals` | on | Stop emitting a decal where too many already cover the same ground, dropping the least important lanes first |
| `Max Overlapping Decals` | 2 | How many decals may cover one triangle. `2` or `3` in practice |
| `Decal Cut Fade Radius` | 300 cm | How far a decal that lost ground to the cap fades out before it stops |
| `Restore Short Cuts` / `Min Cut Length` | on / 1500 cm | Give back any cut shorter than this and exceed the cap there — a hole of a few metres in a rut reads as a defect, the extra triangles do not |
| `Keep Tails At Joints` / `Tail Length` | on / 2000 cm | **Cap of 1 only.** Let one rut leave every joint in every direction, for this far, so a rut does not begin from nothing a few metres past the fork |
| `Whole Width Only` | on | **Cap of 1 only.** Draw a lane only where it has nearly its whole width, so a fan of near-parallel lanes does not leave needle-thin strips |

```{tip}
The build logs a **`decal overlap`** line for every road — how many decals cover each triangle, and what a cap
of 2 and of 3 would save. Read it before changing the cap either way: a plain road stacks nothing and pays
nothing.
```

## Vertex color

Two decals over one spot composite darker than one. The layer writes each decal's **share** into a vertex-color
component — `1` where it is alone, `1/N` where N ruts coincide, `0` where the budget cut it away — so the material
can multiply its opacity by it and N stacked copies come back to a single decal's strength.

| Property | Default | Meaning |
|----------|---------|---------|
| `Compute Overlap Vertex Color` | on | Write the share |
| `Overlap Vertex Color Component` | Red | Where it goes. Red matches the drive surface's rut mask, so on every MetaRoad mesh **R is the strength of the wear layer** |
| `Overlap Vertex Color Default` / `At Seam` | 1 / 0 | The share where a decal is alone, and where it is fully shared. Leave them unless you want overlaps deliberately lighter or heavier than a single decal |
| `Kinship At Ends` / `End Kinship Radius` | on / 300 cm | Near a decal's own end, share only with the decals meeting it at that joint |
| `Dim On Lane Width` + `Overlap Lane Width Min` / `Max` / `Falloff` | on / 300 / 450 / 150 cm | Fade the decal on lanes narrower or wider than the band its texture was authored for — the same rule as the surface's [rut mask](/baking/Texturing.md#vertex-color) |

The **Diagnostics** switches (`Dim On Overlap`, `Dim On Kin Overlap`, `Dim On Stranger Overlap`, `Dim At Cuts`,
`Average Across Triangles`) stay on; switch one off only to find out which rule a dark patch belongs to.

In the material, use the share as a plain multiply: `Opacity × VertexColor.R`. The shipped decal master material does.

## Rut identity

When are two ruts *one* rut? Both the budget and the share ask the same two rules:

| Property | Default | Meaning |
|----------|---------|---------|
| `Rut Coincidence By Track Width` / `Rut Track Width` | on / 50 cm | Two ruts closer than one wheel track are one rut and divide the strength; further apart they are two |
| `Rut Coincidence By Angle` / `Rut Crossing Angle` | on / 20° | Lanes crossing at more than this never divide each other — two tire tracks that cross *are* darker where they meet |

## See also

- [Road Zones and Zone Types](/concepts/RoadZones.md) — where the Decal Material of a zone type lives.
- [Overlays and Surface Mode](/baking/Overlays.md) — the other lifted layer, and how the two differ.
- [Texturing](/baking/Texturing.md#vertex-color) — the drive surface's own vertex-color masks.
- [Triangulation](/baking/Triangulation.md) — the settings every layer shares.
