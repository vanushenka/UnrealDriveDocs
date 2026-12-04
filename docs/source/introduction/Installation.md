# Installation

## What it runs on

MetaRoad runs on Unreal Engine 5.6, 5.7 and 5.8, on Windows, Linux and macOS: in the editor, and in a game that uses
the plugin at run time. Free and Pro run on the same.

Baked roads are plain static meshes and go to any platform the engine builds for. A game needs the plugin only to
read road data or build roads while it runs.

```{important}
Free and Pro are the same plugin, `MetaRoad`: install one of them in an engine, never both. To switch, remove the
other one first.
```

## Install and enable

1. In the Epic Games Launcher, open your **Fab Library** and find MetaRoad.
2. Click **Install to Engine** and pick the engine version.
3. Open your project and choose **Edit → Plugins**. Search for `MetaRoad` and tick it.

   ![The Plugins window filtered to MetaRoad, with the plugin ticked](/img/intro/installation-plugins.png)

4. Restart the editor.
5. In the level editor toolbar, open the mode list and choose **Meta Road**. The mode panel opens on the left with
   the **Create**, **Edit**, **I/O** and **Misc** palettes ([The Meta Road Editor Mode](/editor-mode/MetaRoadEditorMode.md)).
   MetaRoad is ready.

   ![The level editor's mode list open, with Meta Road highlighted](/img/intro/installation-mode-list.png)

To use MetaRoad in one project only, copy the `MetaRoad` folder into the project's `Plugins` folder instead of steps
1 and 2.

MetaRoad turns on the engine plugins it needs by itself: Geometry Processing, Mesh Modeling Toolset, Modeling Tools
Editor Mode, ZoneGraph and Engine Asset Definitions. Pro also turns on Procedural Content Generation Framework (PCG)
with its Geometry Script Interop, and Python Editor Script Plugin. MetaRoad's own Zone Graph integration is Pro.

## Sample levels

The samples are in the plugin's content, folder `MetaRoad/Samples`. In the Content Browser, open **Settings** and turn
on **Show Plugin Content** to see it.

| Level | Edition | What it shows |
|---|---|---|
| `Komenda` | Free and Pro | Streets, junctions and slip roads |
| `BigRoundabout` | Pro | A large roundabout with marks, sidewalk islands and road arrows |
| `PCG` | Pro | The PCG sample graphs |

## Next steps

- [Quick Start: Your First Road](/getting-started/QuickStart.md)
- [The Meta Road Editor Mode](/editor-mode/MetaRoadEditorMode.md)
- [Pro vs Free](/introduction/ProVsFree.md)
