# Preset Mode

```{note}
**Edit → Preset** in the [Meta Road mode](/editor-mode/MetaRoadEditorMode.md). Select one or more road actors first.
```

Preset mode tries build settings on the selected roads before they keep them. You pick a
[Build Preset](/profiles/BuildPreset.md) or change settings by hand, watch the built roads update, then **Apply**.

![Preset mode: the preset button and the build settings in the panel, the roads in Preview, the Apply bar at the bottom of the viewport](/img/profiles/preset-mode.png)

## What you see

The view switches to **Preview** by itself. The panel holds two things:

- **The preset button**, a star and the preset's name (**None Selected** at first). Its menu has **Apply Preset**, a
  search box over every Road Build Preset in the project, and **Manage**, with **Save As New** and **Save to Selected**.
- **The build settings** of the selected roads: **Triangulation**, **Drive Surface**, **Overlays**, **Decals**,
  **Sidewalks**, **Curbs**, **Marks**, **Lofting** {{pro}}, **Spline Meshes**, **Road Snapshot**. The search box above
  them finds a property in any section.

The **Apply** bar stands at the bottom of the viewport, where a tool shows its accept buttons.

## You want / you do

| You want | You do |
|---|---|
| Try a preset | Click the preset button, type part of its name, pick it. {kbd}`Enter` picks the only match left |
| Change one setting | Edit it in the panel. With several roads selected, it changes on all of them |
| Keep the settings on the roads | Click **Apply** |
| Drop what you tried | Leave Preset mode without **Apply** |
| Save the settings as a preset | Preset button → **Save As New** (a new asset) or **Save to Selected** (the preset you last picked) |

```{video} /img/profiles/preset-mode-apply.mp4
:autoplay:
:loop:
:muted:
:playsinline:
```

## What Apply does

Until you click **Apply**, the roads keep their own settings: only the Preview shows the new ones, and a bake uses the
roads' own. **Apply** writes the panel's settings into the selected road actors and marks them out of date. It is
greyed out while no road actor is selected.

```{important}
A road you previewed and did not apply comes back **out of date** when you leave Preset mode: the Preview built it from
settings it does not have. Rebuild it from the [out-of-date notice](/concepts/RoadSnapshot.md#keeping-it-up-to-date).
```

Saving a preset changes the asset, never a road. Applying changes the roads, never a preset.

## See also

- [Build Preset](/profiles/BuildPreset.md): the asset you apply and save here.
- [Triangulation](/baking/Triangulation.md): what the settings do.
- [Baking](/baking/BakeStaticMesh.md): the bake reads each road's applied settings.
