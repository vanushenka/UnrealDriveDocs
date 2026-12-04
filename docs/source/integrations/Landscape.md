# Landscape {{pro}}

A MetaRoad actor can flatten and paint a Landscape under its roads, the way Unreal's
[Landscape Splines](https://dev.epicgames.com/documentation/en-us/unreal-engine/landscape-splines-in-unreal-engine) do.
The terrain follows as you edit. A Sidewalk or a closed Mark spline ([detail splines](/concepts/DetailSplines.md))
flattens the area inside it.

```{video} /img/integrations/landscape-follow-road.mp4
:autoplay:
:loop:
:muted:
:playsinline:
```

## Set it up

1. Select the Landscape and open **Landscape Mode → Sculpt**. In the **Edit Layers** group, unfold the **Layers** row
   and click **+** at its right.
2. Pick the class **Landscape Edit Layer Road Splines**. The layer is named `RoadSplines`.
3. Leave Landscape Mode: it selects only Landscapes. Select the MetaRoad actor. In **Details → Landscape**, set
   **Landscape** to your Landscape.
4. Edit a road: the terrain under it follows.

![The Landscape Edit Layers list with the RoadSplines layer, and the Landscape group of a MetaRoad actor with its Landscape set](/img/integrations/landscape-setup.png)

If the terrain looks out of step with the roads, press **Landscape Layer → Rebuild** in the same group, or **Update
Splines** in the layer's right-click menu. Both redraw the terrain from every road in the level.

```{warning}
**Under World Partition, only loaded roads shape the terrain.** A redraw can take the cut away from an unloaded road
next to a loaded one. The Output Log says how many roads were not loaded: load those regions and press **Rebuild**.
```

## Fit Mode

| **Fit Mode** | The terrain fits | It updates |
|---|---|---|
| **Splines** (default) | A strip as wide as each road's lanes, plus the inside of each closed detail spline | Live, as you drag |
| **Generated Mesh** | The built road surface ([Road Snapshot](/concepts/RoadSnapshot.md)): the terrain matches the mesh, junctions and [Cross Section Attribute](/attributes/CrossSectionAttribute.md) gutters included | When the road is built: the **Preview**, a **Bake** or **Update** in **Details → Snapshot** |

**Generated Mesh** ignores **Landscape Resolution** and reads a negative **Landscape Side Offset** as 0.

## The options

The **Landscape** group of a MetaRoad actor holds the defaults for every spline on it. Each road spline and detail spline
has the same options with a checkbox beside each: tick it to override the value for that spline. **Fit Mode** and
**Landscape** are set on the actor only.

| Option | Default | What it does |
|---|---|---|
| **Fit Mode** | **Splines** | See above |
| **Landscape** | none | The Landscape to deform and paint. Empty: this actor leaves the terrain alone |
| **Landscape Blend Mode** | **Default** | Where splines overlap (list below) |
| **Landscape Layer Name** | none | The paint layer written under the spline. None paints nothing |
| **Landscape Layer Factor** | 1.0 | Width of the paint's fade, as a fraction (0 to 1) of **Landscape Side Falloff**. 0 stops the paint at the flat area's edge |
| **Landscape Side Falloff** | 1000 cm | How far the terrain eases back to its own shape beside the road |
| **Landscape Side Offset** | 0 cm | Signed. Positive widens the flat band past the outer lanes; negative narrows it, for example to leave the roadside alone. Narrowed past half the road's width, the band shrinks to a line along the middle of the road |
| **Landscape Resolution** | 512 cm | Sampling step along the spline. Lower follows tight curves better and updates slower |
| **Landscape Offset** | 50 cm | How far below the road surface the terrain sits |

- **Default**: the project's **Project Settings → Plugins → MetaRoad Editor → Landscape → Landscape Blend Mode**
  (default **Maximum**).
- **Maximum**: the higher spline wins, so joined roads close up.
- **Legacy**: blends like an engine landscape spline; always wins over **Maximum**.

To vary the fit along a road, add a [Landscape Attribute](/attributes/LandscapeAttribute.md) to the section's center
lane. Its keys override **Landscape Layer Factor**, **Landscape Side Falloff**, **Landscape Side Offset** and
**Landscape Offset** and blend between keys.

## Paint

Give each paint layer of your Landscape material a Layer Info object in **Landscape Mode → Paint → Target Layers**
([Landscape Paint Mode](https://dev.epicgames.com/documentation/en-us/unreal-engine/landscape-paint-mode-in-unreal-engine)):
a layer without one is not painted. Then type the layer's name into **Landscape Layer Name**. The ground under the road
is painted with it.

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
| Flattens | A strip along the lane edges | The area inside the loop, at the height of its points, plus the **Landscape Side Falloff** around it |
| **Landscape Side Offset** | Moves the two edges apart or together | Grows or shrinks the whole area. Shrunk past the island's narrowest part, the fill is dropped: raise it back toward 0 |
| **Landscape Resolution** | The sampling step | The longest straight piece of the loop; curves follow **Chord Tolerance (cm²)** in the **Magnetic** group |
| Varies along its length | With a Landscape attribute | No |

Roads and detail splines share one layer and blend by **Landscape Blend Mode**, as two roads do. Deleting a spline
removes its effect on the terrain.

## See also

- [Detail Splines](/concepts/DetailSplines.md): Sidewalks and Mark splines.
- [Landscape Attribute](/attributes/LandscapeAttribute.md): vary the fit along a road.
- [The Road Snapshot](/concepts/RoadSnapshot.md): what **Generated Mesh** reads.
- [Zone Graph](/integrations/ZoneGraph.md): another use of the built roads.
