# Draw Crosswalk Tool {{pro}}

```{note}
**Meta Road** mode → **Create** → **Crosswalk**. Pro only. The tile is gray until one MetaRoad actor with a road is
selected; its tooltip says why after "Not now:".
```

Draw a striped crossing across a road in one drag. The crossing is a component of the selected MetaRoad actor and is
built into the road's mesh.

```{video} /img/details/crosswalk-drag.mp4
:autoplay:
:loop:
:muted:
:playsinline:
```

## Steps

1. Select the MetaRoad actor and click **Crosswalk**.
2. Press at one side of the road and drag across it. The stripes follow the mouse.
3. Release. The crossing is placed and selected. The tool ends: there is no **Accept**.
4. For the next crossing, click **Crosswalk** again.

{kbd}`Ctrl+Z` takes the last crossing away. To change a crossing later, select it, click the handle at either end
and move it with the gizmo, or edit it in the Details panel.

## Options

The tool's options are the defaults of each new crossing. In the crossing's Details they sit under **Crosswalk**, with
three more. The drag sets the crossing's length; its width is measured across the drag.

| Option | Default | What it does |
|---|---|---|
| **Start Width** | 300 | Width of the crossing where you pressed, cm |
| **End Width** | 300 | Width where you released, cm. Between the ends the width changes evenly |
| **Stripe Length** | 40 | Length of one stripe along the crossing, cm |
| **Stripe Interval** | 40 | Gap between stripes, cm |
| **Rotation** | 0 | Turns each stripe about its center, -45° to 45° |
| **Rectangular Stripes** | off | On: each stripe is a rectangle. Off: it follows the change of width |
| **Road Zone** | Marking | The [zone](/concepts/RoadZones.md) of the stripes, and so their material |
| **End Pos** | -- | Details only: where the far end lies, measured from the start (where you pressed) |
| **Texture** | -- | Details only: [UV angle, scale and shift](/baking/Texturing.md#per-shape-texture-group) of the stripes |
| **Surface Mode** | `Overlay` | Details only: the stripes are painted on the road surface; no lane is changed ([Surface Mode](/baking/Overlays.md#surface-mode)) |

**World Objects**, **Ground Plane** (off here) and **Click Offset** set where the drag lands:
[Detail Splines](/concepts/DetailSplines.md#where-clicks-land).

## Traps

- A crossing does not follow the road: move or reshape the road, then move the crossing's handles to match.
- With **Ground Plane** off, pressing on empty space starts no crossing.

## See also

- [Detail Splines](/concepts/DetailSplines.md)
- [Overlays and Surface Mode](/baking/Overlays.md)
- [Road Zones and Zone Types](/concepts/RoadZones.md)
