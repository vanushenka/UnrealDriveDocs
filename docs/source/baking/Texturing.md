# Texturing

Which material each surface of a built road gets, its three UV channels, texture density, and the vertex-color masks
that hide texture seams.

## Lane materials

A surface takes the **Mesh Material** of its road zone's type, from **Project Settings → Plugins → MetaRoad → Road Zone
Types**. Two overrides win over it, the narrower first:

1. **Override Material** on the surface's road zone, for one lane: the lane's **Road Zone** in
   [Section Mode](/editing/SectionMode.md).
2. **Override Materials** in the actor's build settings, **Triangulation** section, for every surface of a zone type in
   this actor: see [Triangulation](/baking/Triangulation.md#output-and-materials).

Where surfaces overlap, the zone type with the higher **Material Priority** takes the triangle:
[Road Zones](/concepts/RoadZones.md#how-the-material-is-chosen).

```{note}
Editing a zone type in Project Settings rebuilds nothing. Rebuild the preview, or bake again.
```

## The three UV channels

| Channel | Runs across | For |
|---|---|---|
| **UV0** | one lane, 0 to 1 | ruts, tram tracks, wheel-path wear |
| **UV1** | the whole road, 0 to 1 | patches, repairs, puddles |
| **UV2** | the surface at one real-world density | asphalt, dirt, detail that must keep its size |

![Three copies of a junction under the UV0_Debug, UV1_Debug and UV2_Debug build presets](/img/bake/texturing-uv-channels.png)

UV0 and UV1 stretch with the road's width; UV2 does not. To see a channel, apply the **UV0_Debug**, **UV1_Debug** or
**UV2_Debug** [Build Preset](/profiles/BuildPreset.md) from the **Apply Preset** menu in
[Preset Mode](/editing/PresetMode.md).

## UV density

| Property (**Triangulation**, **UV**) | Default | What it does |
|---|---|---|
| `Default UV Density` | 0.003 | UV units per cm for the whole surface: one tile per about 333 cm. Halve it to double every tile |
| `UV0 Scale` | 0.0025 | UV0's density along the road |
| `UV1 Scale` | 0.001 | UV1's density along the road |
| `UV Wrap Period` | 13 | Tiles the along-the-road coordinate runs before it wraps, so long roads keep precise UVs. A seam shows at the wrap: raise it |

`Default UV Density` drives UV2 of the lanes and every UV channel of filled shapes: closed-road fills, crosswalks,
chevrons, sidewalk fills and polygon stamps. Curbs and lofted shapes have their own scales.

Two overrides replace it, the narrower first: **Override UV Density** on a surface's road zone, and **UV Density** on a
zone type ([Road Zones](/concepts/RoadZones.md#zone-types-project-wide)). Two zones of different density do not tile
across their shared edge.

## Per-shape Texture group

Crosswalks, chevrons, closed-road fills, sidewalk fills and polygon stamps carry one **Texture** group:

| Property | Default | What it does |
|---|---|---|
| `Angle` | 0° | Turns the texture about the shape's center |
| `Scale` | 1.0 | Multiplies the density: `1.0` is the road surface's, `2.0` twice as many tiles |
| `Shift` | (0, 0) | Slides the texture along world X and Y, in cm. It stays put when the density changes |

## Vertex color

UV0 breaks where two lanes disagree, UV1 where a road ends, and a texture tears there. The drive surface writes two
masks into its vertex color, so the material can fade the texture out at the breaks.

![A junction with the rut mask shown: red along the lanes, fading to black where the two roads cross](/img/bake/texturing-rut-mask.png)

They are in the **Drive Surface** section, **Vertex Color** group: **Rut** and **Patch**, each with the same five rows.

| Property | **Rut** (UV0) | **Patch** (UV1) | What it does |
|---|---|---|---|
| `Compute` | on | off | Write this mask |
| `Component` | **Red** | **Blue** | The vertex-color channel it writes |
| `Value` / `At Seam` | 1 / 0 | 1 / 0 | The value away from a break, and at one. Swap them to invert the mask |
| `Smooth Radius` | 200 cm | 1000 cm | The width of the fade on the ground |

The rut mask fades where roads cross or merge, on lanes too narrow or wide, and over filled shapes. The patch mask fades
at every road's start and end and over filled shapes.

| Property (**Rut** only) | Default | What it does |
|---|---|---|
| `Seam Extent` | **Overlap Area** | Mask the whole area two roads share, or only the lines where one road's edge crosses the other (**Seam Lines**) |
| `Seam Ignore Below` / `Seam Full Above` | 0.1 / 0.5 | How much two surfaces must disagree before the mask starts, and where it is full. A right-angle crossing is 1 |
| `Lane Width Min` / `Max` / `Falloff` | 300 / 450 / 150 cm | Lanes outside this band fade, since UV0 stretches with the lane |
| `Road Edge Strength` | 0 | Darken the road's outer edge too, so wear fades toward the curb |
| `Mask Junction Interior` | off | Fade the rut over a junction's middle. With it: `Junction Interior Strength` 1, `Junction Interior Fade Radius` 500 cm |

Two rows serve both masks: `Planar Fill Mask Strength` (1: how fully filled shapes are masked; lower it to let a faint
rut cross one) and `Base Vertex Color` (white: what fills the channels no mask writes).

A filled shape masks only when it is cut into the road: **Surface Mode** **Surface** or **Inlay**. **Overlay** shapes
lie on top ([Overlays](/baking/Overlays.md)). If both masks are set to one channel, the patch mask moves to the next
free one.

```{tip}
Use the masks as plain multipliers: `VertexColor.R` for the rut texture, `VertexColor.B` for the patch. The
[decal layer](/baking/Decals.md#vertex-color) writes its share into **R** too, so on every MetaRoad mesh R is the
strength of the wear layer.
```

## See also

- [Road Zones and Zone Types](/concepts/RoadZones.md)
- [Triangulation](/baking/Triangulation.md)
- [Decals](/baking/Decals.md)
- [Baking (Mesh Generation)](/baking/BakeStaticMesh.md)
