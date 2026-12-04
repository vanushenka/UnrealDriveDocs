# Texturing

How a built road takes its textures: its three UV channels, how often a texture repeats, and the vertex-color masks
that hide texture breaks.

## Lane materials

A surface takes the **Mesh Material** of its zone type, unless the actor or the lane overrides it:
[Triangulation](/baking/Triangulation.md#output-and-materials). Where surfaces overlap, the higher **Material Priority**
wins ([Road Zones](/concepts/RoadZones.md#zone-types-project-wide)).

## The three UV channels

| Channel | The texture runs | For |
|---|---|---|
| **UV0** | once across each lane | ruts, tram tracks, wheel-path wear |
| **UV1** | once across the whole road | patches, repairs, puddles |
| **UV2** | at one real-world size | asphalt, dirt, detail that must keep its size |

![The mouth of a junction close up, three times side by side: left to right under the UV0_Debug, UV1_Debug and UV2_Debug build presets](/img/bake/texturing-uv-channels.png)

UV0 and UV1 stretch with the road's width. UV2 does not.

To see a channel, open [Preset Mode](/editing/PresetMode.md) and pick the **UV0_Debug**, **UV1_Debug** or **UV2_Debug**
[Road Build Preset](/profiles/BuildPreset.md) from **Apply Preset**.

## UV density

| **UV** group (**Triangulation**) | Default | What it does |
|---|---|---|
| **Default UV Density** | 0.003 | Texture repeats per cm: one repeat per about 333 cm. Halve it to make every repeat twice as large |
| **UV0 Scale** | 0.0025 | UV0's density along the road |
| **UV1 Scale** | 0.001 | UV1's density along the road |
| **UV Wrap Period** | 13 | Repeats along a road before the count starts over, which keeps long roads precise. A line shows across the road where it starts over: raise it |

**Default UV Density** sets UV2 on lanes and every UV channel on filled shapes (listed under
**Per-shape Texture group** below). Curbs and lofted shapes have their own scales.

Two overrides replace it: **UV Density** on a zone type, and **Override UV Density** on one surface's road zone, which
wins ([Road Zones](/concepts/RoadZones.md#zone-types-project-wide)). Zones of different density do not match their
texture across their shared edge.

## Per-shape Texture group

Crosswalks, chevrons, closed-road fills, sidewalk fills and polygon stamps carry one **Texture** group:

| Property | Default | What it does |
|---|---|---|
| **Angle** | 0° | Turns the texture about the shape's center |
| **Scale** | 1.0 | Multiplies the density: `1.0` is the road surface's, `2.0` twice as many repeats |
| **Shift** | (0, 0) | Slides the texture along world X and Y, in cm. It stays put when the density changes |

## Vertex color

A texture breaks where two lanes disagree (UV0) and where a road ends (UV1). The drive surface writes two masks into
its vertex color: use them in the material to fade the texture out at the breaks.

![A junction with the rut mask shown: red along the lanes, fading to black where the two roads cross](/img/bake/texturing-rut-mask.png)

They are in the **Drive Surface** section, **Vertex Color** group: **Rut** and **Patch**, each with the same five rows.

| Property | **Rut** (UV0) | **Patch** (UV1) | What it does |
|---|---|---|---|
| **Compute** | on | off | Write this mask |
| **Component** | **Red** | **Blue** | The vertex-color channel it writes |
| **Value** / **At Seam** | 1 / 0 | 1 / 0 | The value away from a break, and at one. Swap them to invert the mask |
| **Smooth Radius** | 200 cm | 1000 cm | The width of the fade on the ground |

The rut mask fades where roads cross or merge, on lanes too narrow or wide, and over filled shapes. The patch mask fades
at every road's start and end and over filled shapes.

| Property (**Rut** only) | Default | What it does |
|---|---|---|
| **Seam Extent** | **Overlap Area** | Mask the whole area two roads share, or only the lines where one road's edge crosses the other (**Seam Lines**) |
| **Seam Ignore Below** / **Seam Full Above** | 0.1 / 0.5 | How much two surfaces must disagree before the mask starts, and where it is full. A right-angle crossing is 1 |
| **Lane Width Min** / **Max** / **Falloff** | 300 / 450 / 150 cm | Lanes outside this band fade, since UV0 stretches with the lane |
| **Road Edge Strength** | 0 | Darken the road's outer edge too, so wear fades toward the curb |
| **Mask Junction Interior** | off | Fade the rut over a junction's inside. With it: **Junction Interior Strength** 1, **Junction Interior Fade Radius** 500 cm |

Two rows serve both masks: **Planar Fill Mask Strength** (1: how fully filled shapes are masked; lower it to let a faint
rut cross one) and **Base Vertex Color** (white: what fills the channels no mask writes).

A filled shape masks only when it is cut into the road: **Surface Mode** **Surface** or **Inlay**. **Overlay** shapes
lie on top ([Overlays](/baking/Overlays.md)). If both masks are set to one channel, the patch mask moves to the next
free one.

```{tip}
With the default channels, multiply the rut texture by `VertexColor.R` and the patch texture by `VertexColor.B`. The
[decal layer](/baking/Decals.md#vertex-color) writes its own share into **R** too.
```

## See also

- [Road Zones and Zone Types](/concepts/RoadZones.md)
- [Triangulation](/baking/Triangulation.md)
- [Decals](/baking/Decals.md)
- [Bake](/baking/BakeStaticMesh.md)
