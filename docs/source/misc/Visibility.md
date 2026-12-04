# Visibility

```{note}
**Misc → Visibility** in the [Meta Road mode](/editor-mode/MetaRoadEditorMode.md).
```

The **Visibility** panel sets what the editor draws. It changes the viewport only, never the baked meshes.

![The Visibility panel with its options under Meta Road and Debug](/img/editor/visibility-panel.png)

| Option | Default | What it does |
|---|---|---|
| **Tiles Visibility** | on | Shows the map tiles of [Tile Map Window](/integrations/TileWindow.md) actors. It is on again each time the editor starts. |
| **Road Always Visible** | off | Draws every road and every [detail spline](/concepts/DetailSplines.md) while the mode is off. See below. |
| **Draw Boundaries** | off | In **Preview**, draws the outline of each previewed road's surface over the mesh. |
| **Show Wireframe** | off | In **Preview**, shows the preview mesh as wireframe. |

**Road Always Visible**, **Draw Boundaries** and **Show Wireframe** are kept between sessions, for you only: they are
not shared with your team.

To hide one road, select it and right-click it in the **Spline**, **Section** or **Offset** edit mode: **Hide**. The same
menu has **Unhide All**: it shows again every hidden road, on every actor of the level.

## Road always visible

Outside the Meta Road mode, the level viewport draws only the roads you selected; inside the mode it draws them all.
Turn on **Road Always Visible** to keep the whole network on screen while you use other Unreal tools, such as placing
props or painting landscape. It works in the level viewport only.

```{figure} /img/editor/visibility-road-always-visible.png
:alt: The same T-junction with the Meta Road mode off and nothing selected: on the left Road Always Visible off, no road drawn; on the right on, every road drawn

Left: **Road Always Visible** off. Right: on.
```

```{tip}
**Road Always Visible** does not stop roads from disappearing at a distance. If they vanish as you zoom out, see
[Performance](/misc/Performance.md): its thresholds are in **Project Settings → Plugins → MetaRoad Editor → Performance**.
```

## See also

- [The Meta Road Editor Mode](/editor-mode/MetaRoadEditorMode.md)
- [Performance](/misc/Performance.md)
- [Tile Map Window](/integrations/TileWindow.md)
- [Detail Splines](/concepts/DetailSplines.md)
