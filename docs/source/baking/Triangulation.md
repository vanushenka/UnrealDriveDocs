# Triangulation

The **Triangulation** section of an actor's build settings sets how its roads become triangles, for every mesh layer.
Each **Sub Group** of the actor is built apart with these settings: what fuses into one mesh is on
[Actors and Grouping](/concepts/ActorsAndGrouping.md).

## Where to find these settings

- Select the MetaRoad actor → **Details** → **Meta Road** → **Build Settings** → **Edit...**: the **Road Build
  Settings** window.
- Or **Edit** palette → **Preset**: the same sections beside the live **Preview**, better for tuning.

![The Road Build Settings window with the Triangulation section open](/img/bake/triangulation-build-settings.png)

## Sampling

| Property | Default | What it does |
|---|---|---|
| **Error Tolerance** | 5 cm | How far the mesh edge may stray from the true curve. Lower is smoother and costs more triangles |
| **Sidewalk Cap Error Tolerance** | 2 cm | The same for the rounded end of a sidewalk |
| **Max Segment Length** | 375 cm | The longest piece of a straight mesh edge |
| **Vertex Snap Tolerance** | 0.01 cm | Mesh points closer than this are merged into one |

The first three shape the outline along the road; they put no point inside a lane. That is **Surface density**.

![The same bend at Error Tolerance 5 cm and 1 cm in wireframe: the finer tolerance puts more points along the curve, and none inside the lanes](/img/bake/triangulation-error-tolerance.png)

(density)=
## Surface density

By default a lane is one flat strip of triangles: it cannot follow the ground, smooth out, or carry a gutter or noise.

![Three copies of a road in wireframe, top to bottom: Surface Density Mode None, Refined (Delaunay) and Aligned rows (S-R)](/img/bake/triangulation-density-modes.png)

| Property | Default | What it does |
|---|---|---|
| **Surface Density Mode** | **None** | **None**: no vertex inside a lane. **Refined (Delaunay)**: evenly sized triangles; use it wherever roads meet. **Aligned rows (S-R)**: rows along one road, about 1.66 times the vertices; thin triangles at junctions |
| **Triangle Size** | 150 cm | The target triangle size, 50 cm at least |
| **Edge Density** | off | Smaller triangles only at the road's edge, where it bends: fewer in total than a smaller **Triangle Size** |
| **Edge Triangle Size** | 50 cm | The size at that edge, below **Triangle Size** |
| **Edge Size Blend Distance** | 300 cm | How far from the edge the triangles grow back. A value too short is raised for you |

Triangles come out at or below **Triangle Size**, with no angle under 30°, except where the road forces one: roads
crossing at a shallow angle, a lane narrowing to zero. The edge of **Edge Density** is the border of the driving surface:
the curb, or the outer border where there is none. A lane line inside the carriageway is no edge, nor is a road's end.
The fine band reaches both ways, so a sidewalk beside the curb is refined too.

```{important}
**Give connected roads the same density settings.** Where they join, the coarser road gets thin triangles; the log
names it. A neighbor at **None** cannot match: a gap opens at the joint.
```

(cross-section)=
## Edge profile

Sinks the driving surface toward its edges, like a gutter. Sidewalks beyond the curb sink by the full depth, so the
curb keeps its height. Needs **Edge Profile** on, a
[Cross Section attribute](/attributes/CrossSectionAttribute.md) for the depth and width, and **Surface Density Mode**
other than **None**.

![A road cross-section sinking into a gutter at both curbs](/img/bake/triangulation-edge-profile.png)

| Property | Default | What it does |
|---|---|---|
| **Edge Profile** | off | On or off for this actor |
| **Override Edge Profile Blend Radius** | off | Off: two roads' gutters blend over the wider falloff. On: over the radius below |
| **Edge Profile Blend Radius** | 300 cm | Raise it to soften a step between two roads' gutters |
| **Lane Cuts Are Edges** | on | A lane ending mid-road gets a gutter across its cut. To avoid the cut, open the lane's **Width** from zero |

The gutter follows the edge of all the driving surface together: a lane line inside a junction stays flat, and a road's
end is a joint, not an edge. Where a road meets a road of another actor or **Sub Group**, each mesh takes the other's
gutter at the joint.

![Two roads with gutters of Depth 10 and 50 meeting at a junction, the gutters blending into each other](/img/bake/triangulation-edge-profile-blend.png)

## Surface Noise

Raises and lowers the vertices inside a lane: worn asphalt, a rutted track. Needs **Surface Density Mode** other than **None**.

| Property | Default | What it does |
|---|---|---|
| **Surface Noise** | off | On or off for this actor |
| **Surface Noise Amplitude** | 5 cm | The peak. 2-5 cm for worn asphalt, 10-20 cm for a dirt track |
| **Override Surface Noise Field** | off | Give this actor its own pattern |
| **Surface Noise Field** | -- | Its settings: **Seed** 0, **Scale** 600 cm, **Octaves** 3, **Lacunarity** 2, **Persistence** 0.5 |

One pattern serves the project, so roads that meet agree: **Project Settings → Plugins → MetaRoad → Surface
Noise**. Changing it rebuilds nothing: rebuild the preview or bake again.

```{warning}
A road with its own pattern steps against every road it touches; the build warns.
```

A different **Surface Noise Amplitude** between neighbors is not warned about: put it where a change of surface is
meant to show.

## Overlapping roads and the ground

| Property | Default | What it does |
|---|---|---|
| **Overlap Strategy** | **Use Max Z** | **Use Max Z**: the higher road wins (an overpass). **Use Min Z**: the lower wins (an underpass). **Snap to Ground**: vertices drop onto what lies below |
| **Overlap Radius** | 500 cm | How far the winning height ramps into the surface around it. `0` is a step |
| **Overlap Blend Height** | 60 cm | Surfaces closer in height are averaged into one, as at a junction. `0` switches it off |

These settings work inside one mesh. A bridge and the road under it belong in different actors or **Sub Groups**
([A bridge over a road](/concepts/ActorsAndGrouping.md#a-bridge-over-a-road)).

![A road crossing over another, side by side: on the left Use Max Z ramps the lower road up to the upper one; on the right Use Min Z dips the upper road down to the lower one](/img/bake/triangulation-overlap-strategy.png)

![The same crossing at Overlap Radius 0 and 1000 cm: on the left the lower road rises in a step, on the right in a long ramp](/img/bake/triangulation-overlap-radius.png)

| **Snap to Ground** adds | Default |
|---|---|
| **Snap Trace Channel** | **WorldStatic** |
| **Snap Trace Height Above** / **Snap Trace Depth Below** | 1000 cm / 10000 cm |
| **Snap Ground Offset**: negative sinks the road | 0 cm |
| **Snap Trace Complex**: off is faster | on |
| **Smooth After Snap** | off |

![A road draped onto hilly ground with Snap to Ground](/img/bake/triangulation-snap-to-ground.png)

```{warning}
**Snap to Ground** traces once per vertex: with a small **Triangle Size** every rebuild stalls the editor.
```

Terrain: [Landscape](/integrations/Landscape.md).

## Smoothing

| Property | Default | What it does |
|---|---|---|
| **Smooth** | on | Evens out the height inside the surface where roads of one actor and sub group meet; road edges keep their height. Needs two roads or more there and **Surface Density Mode** other than **None**. A junction's inside on an actor of its own is not smoothed against its arms |
| **Smoothness** | 0.5 | Larger is smoother |
| **Smooth Seams Only** | off | Smooth only near the joints. Off, smoothing bends the whole surface: it flattens a climb or a dip, and bends roads of one mesh that never touch |
| **Smooth Seam Radius** | 1000 cm | How far from a joint smoothing reaches; farther, the road keeps the height you drew |

![A junction where several roads meet, with Smooth off and on: the creases at the joints disappear](/img/bake/triangulation-smooth.png)

## Output and materials

| Property | Default | What it does |
|---|---|---|
| **Split By Sections** | off | One mesh component per section |
| **Merge Sections Area Threshold** | 100 m² | With the above, smaller sections join a neighbor |
| **Output Mesh Type** | **Static Mesh** | Or **Dynamic Mesh**. Static Mesh needs nothing at runtime |
| **Override Materials** | empty | Per zone type, a **Mesh Material** and a **Decal Material** for this actor |
| **Force Assign Material** | off | Has no effect |

A surface's material, the narrowest one set wins:

1. Its zone type's **Mesh Material** (**Project Settings → Plugins → MetaRoad → Road Zone Types**).
2. **Override Materials** above, for this actor.
3. Its road zone's **Override Material**, for one lane ([Section Mode](/editing/SectionMode.md)).

Overlays and sidewalks follow this order; decals: [Decals](/baking/Decals.md#materials). Editing a zone type rebuilds
nothing: rebuild the preview or bake again.

The **UV** group is on [Texturing](/baking/Texturing.md#uv-density).

## Troubleshooting

| Symptom | Fix |
|---|---|
| "surface densification stopped after N vertices" | **Triangle Size** is too small. Raise it, or split the actor |
| The mesh is coarse; draping or noise moves only its borders | **Surface Density Mode** is **None**. Set **Refined (Delaunay)** |
| The editor stalls on every edit | **Snap to Ground** with a small **Triangle Size**. Raise it |
| The gutter is one straight wedge | **Triangle Size** is not below the gutter's width. Turn on **Edge Density** |
| A step between two roads' gutters | Their **Depth** differs. Turn on **Override Edge Profile Blend Radius** and raise **Edge Profile Blend Radius** |
| "... sit deeper than every neighbour" | Two different Cross Section settings meet there. Open the attributes near the point the warning names |
| "could not trace the driving surface contour" | Roads overlap. Join them instead of laying one over the other |
| A road climbs onto a bridge above it, or a block between roads is paved | The roads share one mesh: split them ([Actors and Grouping](/concepts/ActorsAndGrouping.md)) |

## See also

- [Bake](/baking/BakeStaticMesh.md)
- [Preset Mode](/editing/PresetMode.md)
- [Road Build Preset](/profiles/BuildPreset.md)
- [Cross Section Attribute](/attributes/CrossSectionAttribute.md)
