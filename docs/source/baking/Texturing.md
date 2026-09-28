# Texturing

How materials and texture coordinates land on the generated road surface: which material a lane gets, what the
three UV channels are for, and how to control texture density.

## Lane materials

Every road lane has a `Lane Type`, and each type carries a `Default Material` set in **Project Settings**.

![The Lane Type property shown on a selected road lane](/img/lane-type.png)

![The Default Material assigned to a Lane Type in Project Settings](/img/lane-type-material.png)

The material is resolved in this order, first one set wins:

1. `Override Material` on the selected lane's [Road Zone](/concepts/RoadZones.md#road-zones-per-surface), edited
   in [Section Mode](/editing/SectionMode.md#selecting-a-lane):  
   ![Overriding the default lane material on a selected road lane](/img/lane-type-material-override.png)
2. Override in the road's [build settings](/baking/Triangulation.md#where-to-find-these-settings), per mesh layer:  
   ![The Lane Type material override in the road's Build Settings](/img/lane-material-build-settings.png)
3. `Default Material` of the [Lane Type](/concepts/RoadZones.md#zone-types-project-wide)
   ![The Default Material assigned to a Lane Type in Project Settings](/img/lane-type-material.png)

## The three UV channels

| Channel | Runs across | Good for |
|---------|-------------|----------|
| **UV0** | a single **lane**, normalized | ruts, tram tracks, wheel-path wear |
| **UV1** | the **whole road**, normalized | patches, repairs, puddles |
| **UV2** | the surface at a **uniform real-world density** | asphalt, dirt, detail textures that must keep their size everywhere |

![The UV0 per-lane and UV1 left/right texture-coordinate channels on the road surface](/img/TexCoords.png)

UV0 and UV1 are normalized, so their density follows the road's width — that is the point of those channels. UV2
is the one that keeps a constant texel size.

To visualize them, apply the **`UV0_Debug`**, **`UV1_Debug`** or **`UV2_Debug`** [Build Preset](/profiles/BuildPreset.md)
from the **Apply Preset** section in [Preset Mode](/editing/PresetMode.md). Each forces a debug material over every
Zone Type's own, so the channel it names is the only thing you see.

![The UV debug presets visualizing the texture-coordinate channels](/img/debug-tex-coords.png)

## UV density

**Default UV Density** (in the [Triangulation](/baking/Triangulation.md) settings) sets the density of the whole
generated surface in **UV units per centimetre**. The default `0.003` means one tile per about 333 cm; halving it
doubles every tile everywhere.

It drives UV2 of the road lanes, **all** UV channels of the filled shapes — [closed-loop
fills](/concepts/ClosedLoopSpline.md), [crosswalks](/create-tools/DrawCrosswalkTool.md), [chevrons and island
fills](/create-tools/MarkSplineTool.md), sidewalk-spline surfaces, [polygon-profile](/profiles/PolygonProfile.md)
shapes — and the along-the-stripe coordinate of markings. Curbs and lofted cross-sections have their own scales
and are unaffected.

### Per-zone overrides

Two levels can replace the road-wide default, first one set wins:

1. **One surface** — `Override UV Density` on its [Road Zone](/concepts/RoadZones.md#road-zones-per-surface).
2. **A whole zone type** — `Override UV Density` on the
   [Zone Type](/concepts/RoadZones.md#zone-types-project-wide), to give every sidewalk a finer paving texture
   than the asphalt, for example.

Both are **absolute** densities that replace the default rather than scaling it; a shape's own `Texture > Scale`
still multiplies on top of whichever wins.

```{note}
Editing a Zone Type in Project Settings does **not** rebuild the road — press **Update** in the Meta Road panel,
or re-bake. The same is true of its material and priority.
```

Giving two zones different densities deliberately cuts the tiling at their shared edge: `Driving` and `Marking`
both bake into `RoadSurface` and share one UV space. That is usually what you want, and it is why the density is
one number by default.

## Per-shape Texture group

Every shape that produces a filled surface — crosswalk, chevron, closed-loop fill, sidewalk-spline surface,
polygon-profile shape — carries the same **Texture** group:

| Property | Default | Meaning |
|----------|---------|---------|
| `Angle` | 0° | Rotation of the texture about the shape's center |
| `Scale` | 1.0 | **Multiplier** on the UV density: `1.0` = the same density as the road surface |
| `Shift` | (0, 0) | Offset in **world centimetres**, along world X/Y |

`Shift` slides the texture across the ground by exactly that many centimetres and stays put when the density or
`Scale` changes, so use it to line a pattern up with a physical feature. Each shape keeps its own texture origin,
so neighbouring shapes tile independently.

```{warning}
**Changed in 3.1.** Filled shapes used to normalize the texture to their own bounding box, so `Scale = 1.0` meant
"one tile across this shape" whatever its size. They now use the global density instead, so **existing crosswalks,
chevrons, islands, sidewalk fills and polygon shapes change appearance** and may need `Scale` re-tuned — roughly by
`bbox_cm × Default UV Density`. The former `Texture Angle` / `Texture Scale` properties were also merged into this
group without redirects, so their saved values reset to the defaults on the first load.
```

## Vertex color

UV0 and UV1 both **break** somewhere — UV0 where two lanes disagree, UV1 where a spline ends — and a rut or a patch
texture read across a break tears. The drive surface writes two **masks** into its vertex color so the material can
fade the texture out exactly there:

![Vertex color removing texture artifacts at seams where road spline components meet](/img/VertexColor2.gif)

| Mask | Fades | For | Default component |
|------|-------|-----|-------------------|
| **Rut mask** (UV0) | Where two surfaces disagree about UV0 — roads crossing, a lane-count change, lanes of different width — and over every world-mapped fill cut into the road | ruts, tram tracks, wheel-path wear | **Red** |
| **Patch mask** (UV1) | At the start and end of every spline, and over those same fills. Not at the curb, not at a section joint | patches, repairs, puddles | **Blue** (off by default) |

```{warning}
**Upgrading from 3.2: these masks come back at their defaults.** The settings moved into the two groups below,
and a property redirect cannot follow a property into a group — so a road or a [Build Preset](/profiles/BuildPreset.md)
saved before 3.3 loads every value here as if it had never been touched, silently. `Base Vertex Color` (was
`Default Vertex Color`) resets too, and `Edge Vertex Color` is gone. Note down what you tuned before you upgrade.
```

Both are in the **Drive Surface → Vertex Color** build settings, each as one expandable group — **Rut** and
**Patch** — with the same five rows: `Compute`, the `Component` it writes, the `Value` away from a break and the
one `At Seam`, and a `Smooth Radius` — the width of the fade **on the ground**, 200 cm for ruts and 1000 cm for
patches. Swap the two values to invert a mask. **Rut** adds the sources that seed it:

| Property (under **Rut**) | Default | Meaning |
|----------|---------|---------|
| `Seam Extent` | `Overlap Area` | Mask the whole region two roads share, or only the **lines** where one road's edge crosses the other (`Seam Lines`) — leaving the rut running through the junction |
| `Seam Ignore Below` / `Full Above` | 0.1 / 0.5 | How much two surfaces must disagree before the seam is masked at all, and where it is masked in full. A 90° crossing measures 1.0, a shallow merge much less |
| `Lane Width Min` / `Max` / `Falloff` | 300 / 450 / 150 cm | The lane widths the rut texture was authored for. Narrower or wider lanes are faded, since UV0 stretches with the lane; the narrow end also covers the tip of every taper |
| `Road Edge Strength` | 0 | Darken the outer edge of the road too, so wear fades toward the curb. Off, because the edge is not a break — turn it up for the look |
| `Mask Junction Interior` + `Strength` / `Fade Radius` | off, 1 / 500 cm | Fade the rut out over the **middle of a junction** — the filled area that belongs to no lane, where there is no rut direction at all. The radius is the halo around it, and is its own so softening a junction does not smear every lane seam |

Two settings sit outside both groups because they serve both: `Planar Fill Mask Strength` (1 — how fully a
world-mapped fill is masked; lower it to let a faint rut carry across one) and `Base Vertex Color` (white — what
the components no mask writes to are filled with).

```{note}
A fill only seeds these masks when it is cut **into** the road — `Surface Mode` = `Surface` or `Inlay`. Crosswalks,
chevrons and Polygon stamps default to [`Overlay`](/baking/Overlays.md), which is stamped on top and never enters
the surface, so `Planar Fill Mask Strength` does nothing to them.

The two masks also cannot share a component: point one at the other's and it moves itself to the first free one.
```

<!-- ![The rut mask visualized on a junction: red fading to black along the seams where the two roads cross](/img/vertex-color-rut-mask.png) -->

```{tip}
Read the masks as plain multipliers in your material — `VertexColor.R` for the rut texture, `.B` for the patch.
The [decal layer](/baking/Decals.md#vertex-color) writes its overlap share into **R** as well, so on every MetaRoad
mesh, R is the strength of the wear layer.
```

## See also

- [Baking](/baking/BakeStaticMesh.md) — running a bake and where the generated assets go.
- [Triangulation](/baking/Triangulation.md) — where `Default UV Density` and the per-channel scales live.
- [Decals](/baking/Decals.md) — the decal layer and its overlap share.
- [Road Zones](/concepts/RoadZones.md) — the zones that can override the density.
