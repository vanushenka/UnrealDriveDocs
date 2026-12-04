# Road Build Preset

A Road Build Preset stores a road's build settings, so many roads can be built the same way.

![A Road Build Preset open in its Details window](/img/profiles/build-preset-details.png)

## Make one

- From a road: in [Preset Mode](/editing/PresetMode.md), click the preset button → **Save As New**, and pick where to
  save it.
- Empty: in the Content Browser, right-click → **Meta Road** → **Road Build Preset**. It starts with the default
  settings.

Double-click a preset to edit it in a Details window. Save the asset to keep a change.

## Properties

| Property | Default | What it does |
|---|---|---|
| The groups **Triangulation** to **Road Snapshot** | the default build settings | What a road takes when you apply the preset, group by group |
| **Road Build Preset → Display Name**, **Description** | -- | Your notes |

## Use it

Select road actors, open [Preset Mode](/editing/PresetMode.md), pick the preset, then click **Apply**.

## Traps

- The preset button shows a preset by its asset name, not by **Display Name**. Name the asset for what it does.

## See also

- [Preset Mode](/editing/PresetMode.md): try a preset on roads, apply it, save one.
- [Triangulation](/baking/Triangulation.md): the mesh settings.
- [Upgrading from 3.x](/introduction/Upgrading.md#check-what-may-look-different): presets made before MetaRoad 3.0.
- [Profiles](/profiles/Profiles.md): the presets MetaRoad ships.
