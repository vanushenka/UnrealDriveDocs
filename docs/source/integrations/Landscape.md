# Landscape {{pro}}

A MetaRoad actor can flatten and paint a Landscape under its roads, the way Unreal's
[Landscape Splines](https://dev.epicgames.com/documentation/en-us/unreal-engine/landscape-splines-in-unreal-engine) do.
The terrain follows as you edit. A closed [detail spline](/concepts/DetailSplines.md), a Sidewalk or a closed Mark
spline, flattens the area it encloses.

```{video} /img/integrations/landscape-follow-road.mp4
:autoplay:
:loop:
:muted:
:playsinline:
```

## Set it up

1. Select the Landscape and open **Landscape Mode → Edit Layers**. Create a layer and pick the class
   **Landscape Edit Layer Road Splines**. The layer is named `RoadSplines`.
2. Select the MetaRoad actor. In **Details → Landscape**, set **Landscape** to your Landscape.
3. Edit a road: the terrain under it follows.

![The Landscape Edit Layers list with the RoadSplines layer, and the Landscape group of a MetaRoad actor with its Landscape set](/img/integrations/landscape-setup.png)

If the terrain ever looks out of step with the roads, press **Landscape Layer → Rebuild** in the same group. It clears
the road layer and draws it again from every road in the level. **Update Splines** in the layer's right-click menu does
the same.

```{warning}
**Under World Partition, only loaded roads draw.** A redraw clears whole landscape components, so a road in an unloaded
cell that touches them loses its cut. The Output Log says how many roads were not loaded. Load those regions and press
**Rebuild**.
```

## Fit Mode

| **Fit Mode** | The terrain fits | It updates |
|---|---|---|
| **Splines** (default) | A ribbon from each road's lane widths, plus the inside of each closed detail spline | Live, as you drag |
| **Generated Mesh** | The built road surface from the [Road Snapshot](/concepts/RoadSnapshot.md): junction seams, the [Cross Section](/attributes/CrossSectionAttribute.md) gutter and ground snapping match the mesh | When the road is built: the Preview, a Bake or **Update** |

**Generated Mesh** keeps the road's surface in the snapshot and saves it with the level. It ignores
**Landscape Resolution** and reads a negative **Landscape Side Offset** as 0.

## The options

The **Landscape** group of a MetaRoad actor holds the defaults for every spline on it. Each road spline and detail spline
has the same options with a checkbox beside each: tick it to override the value for that spline.

| Option | Default | What it does |
|---|---|---|
| **Fit Mode** | **Splines** | See above. Actor only |
| **Landscape** | none | The Landscape to deform and paint. Empty: this actor leaves the terrain alone. Actor only |
| **Landscape Blend Mode** | **Default** | Where splines overlap. **Default**: the project setting (below). **Maximum**: the higher one wins, so joined roads close up. **Legacy**: blends like an engine landscape spline and always wins over **Maximum** |
| **Landscape Layer Name** | none | The paint layer written under the spline. None paints nothing |
| **Landscape Layer Factor** | 1.0 | Width of the paint's fade, as a fraction (0 to 1) of **Landscape Side Falloff**. 0 stops the paint at the flat area's edge |
| **Landscape Side Falloff** | 1000 cm | How far the terrain eases back to its own shape beside the road |
| **Landscape Side Offset** | 0 cm | Signed. Positive widens the flat band past the outer lanes; negative narrows it, for example to leave a verge alone |
| **Landscape Resolution** | 512 cm | Sampling step along the spline. Lower follows tight curves better and updates slower |
| **Landscape Offset** | 50 cm | How far below the road surface the terrain sits |

**Project Settings → Plugins → MetaRoad Editor → Landscape → Landscape Blend Mode** (default **Maximum**) is what
**Default** means.

To vary the fit along a road, add a [Landscape attribute](/attributes/LandscapeAttribute.md) to the section's center
line. Its keys override **Landscape Layer Factor**, **Landscape Side Falloff**, **Landscape Side Offset** and
**Landscape Offset** and blend between keys.

## Paint

Create the paint layers of your Landscape material as usual
([Landscape Paint Mode](https://dev.epicgames.com/documentation/en-us/unreal-engine/landscape-paint-mode-in-unreal-engine)),
then type one of them into **Landscape Layer Name**. The ground under the road is painted with it.

![A road on a Landscape with its verge painted by the layer named in Landscape Layer Name](/img/integrations/landscape-paint.png)

## Detail splines

A Sidewalk or a Mark spline uses the actor's Landscape and defaults too, and has its own **Update Landscape** button.

```{important}
**Only a closed loop touches the terrain.** An open detail spline neither flattens nor paints. A Sidewalk is always
closed; for a Mark spline, turn on **Closed Loop**, or draw it closed with the
[Mark Spline tool](/create-tools/MarkSplineTool.md).
```

| | Road spline | Detail spline |
|---|---|---|
| Flattens | A ribbon along the lane edges | The area inside the loop, at the height of its points, plus a falloff skirt outside |
| **Landscape Side Offset** | Moves the two edges apart or together | Grows or shrinks the whole area. Shrunk past the island's narrowest part, the fill is dropped: raise it back toward 0 |
| **Landscape Resolution** | The sampling step | The longest chord only; the loop is sampled by its **Chord Tolerance (cm²)** in the **Magnetic** group |
| Varies along its length | With a Landscape attribute | No |

Roads and detail splines share one layer and blend by **Landscape Blend Mode**, as two roads do. Deleting a spline
erases its imprint.

## See also

- [Detail Splines](/concepts/DetailSplines.md): Sidewalks and Mark splines.
- [Landscape attribute](/attributes/LandscapeAttribute.md): vary the fit along a road.
- [The Road Snapshot](/concepts/RoadSnapshot.md): what **Generated Mesh** reads.
- [Zone Graph](/integrations/ZoneGraph.md): another use of the built roads.
