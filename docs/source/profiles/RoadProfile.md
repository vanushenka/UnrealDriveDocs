# Road Profile

A Road Profile holds a road's lanes, to draw new roads with: their widths, zones, directions and attributes.

![The Road Profile editor with a lane selected and its properties in Details](/img/profiles/road-profile-editor.png)

## Make one

1. In the Content Browser, right-click → **Meta Road** → **Road Profile**. Or take a road's lanes: right-click its
   section in [Section mode](/editing/SectionMode.md) → **Create Profile**.
2. Double-click the profile to open its editor.

## The editor

| You want | You do |
|---|---|
| See the built road | Switch the toolbar's view from **Edit** to **Preview** |
| Add, delete or turn a lane | Right-click a lane: **Add Lane to Left**, **Add Lane to Right**, **Delete Lane**, **Reverse Direction** |
| Change a lane | Click it and edit it in **Details** |
| Try build settings | In **Preview**, pick a [Road Build Preset](/profiles/BuildPreset.md) in the toolbar. The profile does not store them |

## Properties

| Property | Default | What it does |
|---|---|---|
| **Left**, **Right** | -- | The lanes on each side of the center lane, the line between them |
| **Center Attributes** | -- | Attributes of the center lane |
| **Direction** | **Right Hand** | Which side of the road traffic drives on |

### Each lane

| Property | Default | What it does |
|---|---|---|
| **Width** | 375 cm | The lane's width |
| **Road Zone** | -- | Its [zone](/concepts/RoadZones.md): driving, sidewalk and others |
| **Attributes** | -- | Its [attributes](/concepts/Attributes.md) |
| **Direction** | **Default** | **Invert** turns the lane against its side's traffic |
| **Skip Procedural Generation** | off | Build no mesh for this lane |
| **Decal Priority** | 0.5 | Which decals win where lanes overlap |

## Use it

- Pick it as **Draw Profile** in the [Draw Spline Tool](/create-tools/DrawSplineTool.md#options) or the
  [Roundabout Tool](/create-tools/RoundaboutTool.md).
- Drag it onto a road to replace the lanes of the whole road: see [Section Mode](/editing/SectionMode.md).

## See also

- [Section Mode](/editing/SectionMode.md): edit a road's lanes in place.
- [Profiles](/profiles/Profiles.md): where the shipped Road Profiles are.
