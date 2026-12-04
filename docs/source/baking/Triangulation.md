# Triangulation

The **Triangulation** section of a MetaRoad actor's build settings decides how its roads become triangles, for every mesh
layer.

## Where to find these settings

- Select the MetaRoad actor → **Details** → **Meta Road** → **Build Settings** → **Edit...**: the **Road Build
  Settings** window, **Triangulation** first.
- Or **Edit** palette → **Preset**: the same sections beside the live **Preview**. The better place to tune them.

![The Road Build Settings window with the Triangulation section open](/img/bake/triangulation-build-settings.png)

## Sampling

| Property | Default | What it does |
|---|---|---|
| `Error Tolerance` | 5 cm | How far an outline may stray from the curve. Lower is smoother, with more vertices |
| `Sidewalk Cap Error Tolerance` | 2 cm | The same for the rounded end of a sidewalk |
| `Max Segment Length` | 375 cm | The longest piece of a straight outline |
| `Vertex Snap Tolerance` | 0.01 cm | Points closer than this become one vertex |

(density)=
## Surface density

By default a lane is one strip of triangles with no vertex inside: nothing can drape, smooth, or carry a gutter or noise.

![Three copies of a road in wireframe: Surface Density Mode None, Refined (Delaunay) and Aligned rows (S-R)](/img/bake/triangulation-density-modes.png)

| Property | Default | What it does |
|---|---|---|
| `Surface Density Mode` | **None** | **None**: no inside vertices. **Refined (Delaunay)**: even triangles; use it wherever roads meet. **Aligned rows (S-R)**: rows along a single road, about 1.66 times the vertices; thin triangles at junctions |
| `Triangle Size` | 150 cm | The target triangle size, 50 cm at least |
| `Edge Density` | off | Finer triangles at the carriageway's edge, where it bends. Usually fewer vertices in total |
| `Edge Triangle Size` | 50 cm | The size at that edge, below `Triangle Size` |
| `Edge Size Blend Distance` | 300 cm | How far from the edge the size grows back. The panel raises a value too short |

```{important}
**Give connected roads the same density settings.** Their shared edge is built at the finer size, so the coarser road
gets thin triangles there; the log names the neighbour. A neighbour at **None** cannot be matched: the seam tears.
```

(cross-section)=
## Edge profile

A gutter: the driving surface sinks toward its edges. It needs `Edge Profile` on, a
[Cross Section attribute](/attributes/CrossSectionAttribute.md) for the depth and width, and `Surface Density Mode`
other than **None**.

![A road cross-section sinking into a gutter at both curbs](/img/bake/triangulation-edge-profile.png)

| Property | Default | What it does |
|---|---|---|
| `Edge Profile` | off | The gutter on or off for this actor |
| `Override Edge Profile Blend Radius` | off | Off: two roads' gutters blend over the widest falloff width. On: over the radius below |
| `Edge Profile Blend Radius` | 300 cm | Raise it to soften a step between two roads' gutters |
| `Lane Cuts Are Edges` | on | A lane ending mid-road gets a gutter across its cut. To avoid a cut, open the lane's **Width** from zero |

## Surface Noise

Raises and lowers the inside vertices: worn asphalt, a rutted track. Needs `Surface Density Mode` other than **None**.

| Property | Default | What it does |
|---|---|---|
| `Surface Noise` | off | On or off for this actor |
| `Surface Noise Amplitude` | 5 cm | The peak. 2-5 cm for worn asphalt, 10-20 cm for a dirt track |
| `Override Surface Noise Field` | off | Give this actor a pattern of its own |
| `Surface Noise Field` | -- | That pattern: `Seed` 0, `Scale` 600 cm, `Octaves` 3, `Lacunarity` 2, `Persistence` 0.5 |

The pattern is one for the project, in world coordinates, so roads that meet agree:
**Project Settings → Plugins → MetaRoad → Surface Noise**. Changing it rebuilds nothing: rebuild the preview or bake again.

```{warning}
A road with a pattern of its own steps against every road it touches. The build warns about it.
```

## Overlapping roads and the ground

| Property | Default | What it does |
|---|---|---|
| `Overlap Strategy` | **Use Max Z** | Where roads overlap: **Use Max Z**, the higher wins (an overpass); **Use Min Z**, the lower wins (an underpass); **Snap to Ground**, every vertex is traced down onto what lies below |
| `Overlap Radius` | 500 cm | How far the winning height ramps into the surface around it. `0` is a step |
| `Overlap Blend Height` | 60 cm | Surfaces closer than this in height are averaged: a junction is one surface. `0` switches it off |

![A road crossing over another, built with Use Max Z and with Use Min Z](/img/bake/triangulation-overlap-strategy.png)

**Snap to Ground** adds `Snap Trace Channel` (**WorldStatic**), `Snap Trace Height Above` (1000 cm), `Snap Trace Depth
Below` (10000 cm), `Snap Ground Offset` (0 cm; negative sinks the road), `Snap Trace Complex` (on; off is faster) and
`Smooth After Snap` (off).

```{warning}
**Snap to Ground** traces once per vertex. With a small `Triangle Size` every rebuild stalls the editor.
```

The terrain side of this is [Landscape](/integrations/Landscape.md).

## Smoothing

| Property | Default | What it does |
|---|---|---|
| `Smooth` | on | Smooths the height where roads meet. Needs two roads or more in one actor and sub group |
| `Smoothness` | 0.5 | Larger is smoother |
| `Smooth Seams Only` | off | Smooth only near the joints. Turn it on for roads that climb or dip |
| `Smooth Seam Radius` | 1000 cm | How far from a joint smoothing reaches |

![A junction with Smooth off and on, the creases at the joints gone](/img/bake/triangulation-smooth.png)

## Output and materials

| Property | Default | What it does |
|---|---|---|
| `Split By Sections` | off | One mesh component per section |
| `Merge Sections Area Threshold` | 100 m² | With the above, smaller sections join a neighbour |
| `Output Mesh Type` | **Static Mesh** | Or **Dynamic Mesh**. Static Mesh needs nothing at runtime |
| `Override Materials` | empty | Per zone type, a **Mesh Material** and a **Decal Material** for this actor |
| `Force Assign Material` | off | Has no effect: a lane's own **Override Material** still wins |

The **UV** group is on [Texturing](/baking/Texturing.md#uv-density).

## Troubleshooting

| Symptom | Fix |
|---|---|
| "surface densification stopped after N vertices" | `Triangle Size` is too small for this actor. Raise it, or split the actor |
| The gutter is one straight wedge | `Triangle Size` is not below the gutter's width. Turn on `Edge Density` |
| A step in the ground between two roads | Different gutter depths. Turn on `Override Edge Profile Blend Radius` and raise it |

## See also

- [Baking (Mesh Generation)](/baking/BakeStaticMesh.md)
- [Preset Mode](/editing/PresetMode.md)
- [Build Preset](/profiles/BuildPreset.md)
- [Cross Section Attribute](/attributes/CrossSectionAttribute.md)
