# Profiles

Profiles and presets are assets that hold a piece of road you reuse: a lane layout, a curb's shape, a painted line,
build settings. Make one in the Content Browser: right-click → **Meta Road**, then pick its kind. Double-click it to
open it.

![The Content Browser's right-click menu open at Meta Road, listing the six MetaRoad asset kinds](/img/profiles/profiles-add-menu.png)

## The assets

| Asset | Holds | Used by | Opens in |
|---|---|---|---|
| [Road Profile](/profiles/RoadProfile.md) | A road's lanes: widths, zones, directions, attributes | [Draw Spline Tool](/create-tools/DrawSplineTool.md), [Roundabout Tool](/create-tools/RoundaboutTool.md), a drop onto a road | An editor with a preview |
| [Curb Profile](/profiles/CurbProfile.md) | A curb's cross-section and material | A [road zone](/concepts/RoadZones.md#curb-any-surface) | A Details window |
| [Mark Profile](/profiles/MarkProfile.md) | A painted line: width, dashes, color | The [Mark Attribute](/attributes/RoadMarkAttribute.md) | An editor with a preview |
| [Attribute Profile](/profiles/AttributeProfile.md) | A new kind of attribute, made from one of MetaRoad's own kinds | The attribute tree of [Attribute Mode](/editing/AttributeMode.md) | The Blueprint editor |
| [Road Polygon Profile](/profiles/PolygonProfile.md) {{pro}} | Flat shapes: arrows, stop lines, islands | The [Polygon Attribute](/attributes/PolygonAttribute.md), the [Mark Spline Tool](/create-tools/MarkSplineTool.md) | An editor with a preview |
| [Road Build Preset](/profiles/BuildPreset.md) | A road's build settings | [Preset Mode](/editing/PresetMode.md) | A Details window |

## The profiles MetaRoad ships

They are in the plugin's content, `/MetaRoad/MetaRoad/Profiles`. To see them, turn on **Show Plugin Content** in the
Content Browser's settings.

| Folder | Holds |
|---|---|
| `RoadProfiles` | Seven Road Profiles, from `1_Lane` to `4_Lanes+Borders`. Draw Spline starts with `2_Lanes+Borders` |
| `Marks` | Mark Profiles for solid, broken and double lines. Broken ones are spelled `broked` |
| `Curbs` | `DefaultCurb` |
| `BuildPresets` | `Default`, and `UV0_Debug`, `UV1_Debug`, `UV2_Debug`, which show the [UV channels](/baking/Texturing.md#the-three-uv-channels) |
| `SplineMeshes`, `Componets`, `Actors`, `Custom` | Sample Attribute Profiles. `Componets` is spelled so on disk |
| `Arrows` {{pro}} | Road arrows |
| `Lofting` {{pro}} | Bridges and a tunnel |

```{important}
Copy a shipped profile into your project before you change it. A plugin update replaces the plugin's content, and
your changes with it.
```

## Drop a profile onto a road

- A Road Profile gives the whole road its lanes: see [Section Mode](/editing/SectionMode.md).
- A Mark, Attribute or Road Polygon Profile {{pro}} goes onto a selected lane: see
  [Attribute Mode](/editing/AttributeMode.md#drop-an-asset-on-a-lane).

## See also

- [Section Mode](/editing/SectionMode.md): save a section's lanes as a Road Profile.
- [Attributes](/concepts/Attributes.md): the kinds an Attribute Profile is made from.
