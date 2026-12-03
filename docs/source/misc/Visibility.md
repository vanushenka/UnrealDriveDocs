# Visibility

```{note}
**Misc → Visibility** in the [Meta Road mode](/editor-mode/MetaRoadEditorMode.md).
```

The **Visibility** panel sets what the editor draws. It changes the viewport only, never the baked meshes.

![The Visibility panel with its options under Meta Road and Debug](/img/editor/visibility-panel.png)

| Option | Default | What it does |
|---|---|---|
| **Tiles Visibility** | on | Shows the map tiles of [Tile Map Window](/integrations/TileWindow.md) actors. It is on again each time the editor starts. |
| **Road Always Visible** | off | Draws every road and every Mark and Sidewalk spline while the mode is off. See below. |
| **Draw Boundaries** | off | In **Preview**, draws the outline of each previewed road's surface over the mesh. |
| **Show Wireframe** | off | In **Preview**, shows the preview mesh as wireframe. |
| **Unhide All Splines** | button | Shows again every road hidden with **Hide**, on every actor of the level. |

**Road Always Visible**, **Draw Boundaries** and **Show Wireframe** are yours alone and kept between sessions.

To hide one road, select it and right-click it in the **Spline**, **Section** or **Offset** edit mode: **Hide**. The same
menu has **Unhide All**, which does what **Unhide All Splines** does.

## Road always visible

Outside the Meta Road mode, the level viewport draws only the roads you selected. Inside the mode it draws them all.
Turn on **Road Always Visible** to keep the whole network on screen while you work with other Unreal tools: placing
props, painting landscape. It has no effect inside the mode, and none outside the level viewport.

```{important}
**Road Always Visible** does not stop the distance culling. If roads disappear as you zoom out, see
[Performance](/misc/Performance.md): its thresholds are in **Project Settings → Plugins → MetaRoad Editor → Performance**.
```

## See also

- [The Meta Road Editor Mode](/editor-mode/MetaRoadEditorMode.md)
- [Performance](/misc/Performance.md)
- [Tile Map Window](/integrations/TileWindow.md)
- [Detail Splines](/concepts/DetailSplines.md)
