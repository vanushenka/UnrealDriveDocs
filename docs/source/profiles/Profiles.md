# Profiles

A profile is an asset that holds a piece of road you reuse: a lane layout, a curb's shape, a painted line. Make one in
the Content Browser: right-click → **Meta Road**, then pick its kind.

![The Content Browser's right-click menu open at Meta Road, listing the six MetaRoad asset kinds](/img/profiles/profiles-add-menu.png)

## The kinds

| Asset | Holds | Used by |
|---|---|---|
| [Road Profile](/profiles/RoadProfile.md) | A road's lanes: widths, zones, directions, attributes | [Draw Spline](/create-tools/DrawSplineTool.md), [Roundabout](/create-tools/RoundaboutTool.md), a drop onto a road |
| [Curb Profile](/profiles/CurbProfile.md) | A curb's cross-section and material | A [road zone](/concepts/RoadZones.md#curb-any-surface) |
| [Mark Profile](/profiles/MarkProfile.md) | A painted line: width, dashes, color | The [Mark attribute](/attributes/RoadMarkAttribute.md) |
| [Attribute Profile](/profiles/AttributeProfile.md) | A kind of attribute you make from a parent | The [attribute tree](/editing/AttributeMode.md) |
| [Road Polygon Profile](/profiles/PolygonProfile.md) {{pro}} | Flat shapes: arrows, stop lines, islands | The [Polygon attribute](/attributes/PolygonAttribute.md), the [Mark Spline](/create-tools/MarkSplineTool.md) |
| [Road Build Preset](/profiles/BuildPreset.md) | A road's build settings | [Preset mode](/editing/PresetMode.md) |

Double-click a profile to open it. Road, Mark and Road Polygon Profiles open in an editor with a preview. Curb
Profiles and Road Build Presets open in a Details window, Attribute Profiles in the Blueprint editor.

## The profiles MetaRoad ships

They are in the plugin's content, `/MetaRoad/MetaRoad/Profiles`. Turn on **Show Plugin Content** in the Content
Browser's settings to see them.

| Folder | Holds |
|---|---|
| `RoadProfiles` | Seven Road Profiles, from `1_Lane` to `4_Lanes+Borders`. Draw Spline starts with `2_Lanes+Borders` |
| `Marks` | Mark Profiles for solid, broken and double lines. Broken ones are spelled `broked` |
| `Curbs` | `DefaultCurb` |
| `BuildPresets` | `Default` and three UV debug presets |
| `SplineMeshes`, `Componets`, `Actors`, `Custom` | Sample Attribute Profiles |
| `Arrows`, `Lofting` {{pro}} | Road arrows; bridges and a tunnel |

```{important}
Copy a shipped profile into your project before you change it. A plugin update replaces the plugin's content, and
your changes with it.
```

## Drop a profile onto a road

Drag a profile from the Content Browser into the viewport. A Road Profile dropped on any road gives the whole road its
lanes. A Mark, Attribute or Road Polygon Profile {{pro}} goes onto a lane you selected in Section or Attribute mode:
see [Attribute Mode](/editing/AttributeMode.md#drop-an-asset-on-a-lane).

## See also

- [Section Mode](/editing/SectionMode.md): save a section's lanes as a Road Profile.
