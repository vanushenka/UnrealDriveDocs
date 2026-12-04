# Installation

## What it runs on

| | Free | Pro |
|---|---|---|
| Unreal Engine | 5.6, 5.7, 5.8 | 5.6, 5.7, 5.8 |
| Editor | Windows, Linux, macOS | Windows, Linux, macOS |
| A game that uses the plugin at run time | Windows, Linux, macOS | Windows, Linux, macOS |

Baked roads are plain static meshes and go to any platform the engine builds for. A game needs the plugin only to
read road data or build roads while it runs.

```{important}
Free and Pro are the same plugin, `MetaRoad`: install one of them in an engine, never both. To switch, remove the
other one first.
```

## Install and enable

1. In the Epic Games Launcher, open your **Fab Library**, find MetaRoad and click **Install to Engine**. Pick the
   engine version.
   To use it in one project only, copy the `MetaRoad` folder into the project's `Plugins` folder instead.
2. Open your project and choose **Edit → Plugins**. Search for `MetaRoad`, tick it and restart the editor.

   ![The Plugins window filtered to MetaRoad, with the plugin ticked](/img/intro/installation-plugins.png)

3. In the level editor toolbar, open the mode list and choose **Meta Road**. The mode panel opens on the left with
   the **Create**, **Edit**, **I/O** and **Misc** palettes: MetaRoad works.

   ![The level editor's mode list open, with Meta Road highlighted](/img/intro/installation-mode-list.png)

MetaRoad turns on the engine plugins it needs by itself:

| Engine plugin | Free | Pro |
|---|---|---|
| Geometry Processing, Mesh Modeling Toolset, Modeling Tools Editor Mode | Yes | Yes |
| ZoneGraph, Engine Asset Definitions | Yes | Yes |
| Procedural Content Generation Framework (PCG), and its Geometry Script Interop | -- | Yes |
| Python Editor Script Plugin | -- | Yes |

## Sample levels

The samples are in the plugin's content, folder `MetaRoad/Samples`. In the Content Browser, turn on
**Show Plugin Content** in **Settings** to see it.

| Level | Edition | What it shows |
|---|---|---|
| `Komenda` | Free and Pro | Streets, junctions and slip roads |
| `BigRoundabout` | Pro | A large roundabout with marks, sidewalk islands and road arrows |
| `PCG` | Pro | The PCG sample graphs |

## Next steps

- [Quick Start: Your First Road](/getting-started/QuickStart.md)
- [The Meta Road Editor Mode](/editor-mode/MetaRoadEditorMode.md)
- [Pro vs Free](/introduction/ProVsFree.md)
