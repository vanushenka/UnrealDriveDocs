# Road Profile

A Road Profile holds a road's lanes: their widths, zones, directions and attributes. A new road takes them from the
**Draw Profile** of [Draw Spline](/create-tools/DrawSplineTool.md#options) or the
[Roundabout Tool](/create-tools/RoundaboutTool.md).

![The Road Profile editor: a lane selected in the preview, its properties in Details, the Edit / Preview switch in the toolbar](/img/profiles/road-profile-editor.png)

Make one in the Content Browser (right-click → **Meta Road** → **Road Profile**), or save a road's section as one with
**Create Profile** in [Section mode](/editing/SectionMode.md). Double-click it to open its editor.

## The editor

| You want | You do |
|---|---|
| See the lanes, or the built road | Switch the toolbar's view between **Edit** and **Preview** |
| Add, delete or turn a lane | Right-click a lane: **Add Lane to Left**, **Add Lane to Right**, **Delete Lane**, **Reverse Direction** |
| Change a lane | Click it and edit it in **Details** |
| Try build settings on the preview | In **Preview**, pick a [Road Build Preset](/profiles/BuildPreset.md) in the toolbar. The profile keeps none |

## Properties

| Property | Default | What it does |
|---|---|---|
| `Left`, `Right` | -- | The lanes on each side of the center line |
| `Center Attributes` | -- | Attributes of the center lane |
| `Direction` | `Right Hand` | Which side traffic keeps to |

Each lane:

| Property | Default | What it does |
|---|---|---|
| `Width` | 375 cm | The lane's width |
| `Road Zone` | -- | Its [zone](/concepts/RoadZones.md): driving, sidewalk and others |
| `Attributes` | -- | Its [attributes](/concepts/Attributes.md) |
| `Direction` | `Default` | `Invert` turns the lane against its side's traffic |
| `Skip Procedural Generation` | off | Build no mesh for this lane |
| `Decal Priority` | 0.5 | Which decals win where lanes overlap |

```{important}
Dropping a Road Profile onto a road replaces the lanes of the whole road. Where a junction stands on the road's side,
the drop is refused.
```

## See also

- [Profiles](/profiles/Profiles.md): every kind, and the ones MetaRoad ships.
- [Section Mode](/editing/SectionMode.md): edit a road's lanes in place.
