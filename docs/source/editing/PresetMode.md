# Preset Mode

```{note}
**Edit → Preset** in the [Meta Road mode](/editor-mode/MetaRoadEditorMode.md). Select one or more road actors first.
```

Preset mode tries build settings on the selected roads before they keep them. Pick a
[Road Build Preset](/profiles/BuildPreset.md) or change settings by hand, and watch the roads update. Then click
**Apply**.

```{figure} /img/profiles/preset-mode.png
:alt: Preset mode with the preset button and the build settings in the panel

1 the preset button, 2 the build settings' search box, 3 **Apply**.
```

## What you see

The view switches to **Preview** by itself. The panel holds two things:

- **The preset button**, the preset icon and the preset's name (**None Selected** at first). Its menu:

  | In the menu | What it does |
  |---|---|
  | **Apply Preset** | A search box over every Road Build Preset in the project. Pick one to try it on the roads |
  | **Manage → Save As New** | Saves the panel's settings as a new preset asset, where you pick |
  | **Manage → Save to Selected** | Overwrites the preset you last picked or saved with the panel's settings |

  With several roads selected, a save takes the first road's settings. Save the preset asset to keep the change.
- **The build settings** of the selected roads: **Triangulation**, **Drive Surface**, **Overlays**, **Decals**,
  **Sidewalks**, **Curbs**, **Marks**, **Lofting** {{pro}}, **Spline Meshes**, **Road Snapshot**. The search box above
  them finds a property in any section.

The **Apply** bar is at the bottom of the viewport, where tools show **Accept** and **Cancel**.

## You want / you do

| You want | You do |
|---|---|
| Try a preset | Click the preset button, type part of its name, pick it. {kbd}`Enter` picks the only match left |
| Change one setting | Edit it in the panel. With several roads selected, it changes on all of them |
| Keep the settings on the roads | Click **Apply** |
| Drop what you tried | Leave Preset mode without **Apply** |
| Save the settings as a preset | Preset button → **Save As New** or **Save to Selected** |

```{video} /img/profiles/preset-mode-apply.mp4
:autoplay:
:loop:
:muted:
:playsinline:
```

## What Apply does

Until you click **Apply**, the roads keep their own settings: only the Preview shows the new ones, and a bake uses the
roads' own. **Apply** writes the panel's settings into the selected road actors. They then show as out of date until
you rebuild them from the [out-of-date notice](/concepts/RoadSnapshot.md#keeping-it-up-to-date). **Apply** is grayed
out while no road actor is selected.

```{important}
A road you previewed and did not apply also comes back **out of date** when you leave Preset mode: the Preview built it
from settings it does not have. Rebuild it from the same notice.
```

Saving a preset changes the asset, never a road. Applying changes the roads, never a preset.

## See also

- [Road Build Preset](/profiles/BuildPreset.md): the asset you apply and save here.
- [Triangulation](/baking/Triangulation.md): the mesh settings.
- [Bake](/baking/BakeStaticMesh.md): the bake reads each road's applied settings.
- [Profiles](/profiles/Profiles.md): the presets MetaRoad ships.
