# Build Preset

A Road Build Preset holds a road's build settings, so many roads can be built the same way:
[triangulation](/baking/Triangulation.md), surface, decals, sidewalks, curbs, marks, spline meshes and the
[snapshot](/concepts/RoadSnapshot.md). You apply one in [Preset mode](/editing/PresetMode.md).

![A Road Build Preset open in its Details window: the Settings sections, Display Name and Description](/img/profiles/build-preset-details.png)

## Make one

| From | You do |
|---|---|
| A road you have set up | In [Preset mode](/editing/PresetMode.md), click the preset button → **Save As New**, and pick where to save it |
| Nothing | In the Content Browser, right-click → **Meta Road** → **Road Build Preset**. It starts with the default settings |

**Save to Selected** overwrites the preset you last picked or saved with the current settings. Both take the settings of
the first selected road. They change the asset only: save it to keep the change.

Double-click a preset to edit it in a Details window.

## Properties

| Property | Default | What it does |
|---|---|---|
| `Settings` | the default build settings | What a road takes when you apply the preset |
| `Display Name` | -- | Your notes |
| `Description` | -- | Your notes |

The preset button lists presets by their asset name, not by `Display Name`. Name the asset for what it does.

MetaRoad ships four in `/MetaRoad/MetaRoad/Profiles/BuildPresets`: `Default`, and `UV0_Debug`, `UV1_Debug`,
`UV2_Debug`, which show the [UV channels](/baking/Texturing.md#the-three-uv-channels).

Build presets an older MetaRoad kept as engine tool presets become Road Build Presets with
**Migrate Legacy Build Presets**: see [Upgrading](/introduction/Upgrading.md#check-what-may-look-different).

## See also

- [Preset Mode](/editing/PresetMode.md): try a preset on roads and apply it.
- [Triangulation](/baking/Triangulation.md): what the settings do.
- [Profiles](/profiles/Profiles.md): the other assets.
