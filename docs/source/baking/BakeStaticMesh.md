# Bake

```{note}
**Meta Road** mode → **Create** palette → **Bake**, the last tile. Free and Pro.
```

The **Preview** view builds the road mesh live and saves it nowhere. **Bake** saves that mesh into the level. You get
static mesh assets in the Content Browser and one generated actor per MetaRoad actor.

```{figure} /img/bake/bake-static-mesh-panel.png
:alt: The Bake panel: the Generated Assets settings above the Bake Selected, Bake All, Clear Selected and Clear All buttons

1 **Generated Assets**, 2 **Bake Selected**, 3 **Bake All**, 4 **Clear Selected**, 5 **Clear All**.
```

## How to bake

1. Select the MetaRoad actors to bake. Select none to bake them all.
2. Click **Bake**.
3. Check the **Generated Assets** settings above the buttons (see below). The defaults suit a first bake; the settings
   are kept for you between sessions.
4. Click **Bake Selected** or **Bake All**.
5. Wait for the **Baking Road Meshes** notification. Its **Cancel** stops the bake and keeps the previous result.
6. Read the result: **Bake complete**, **Bake completed with warnings** or **Bake completed with errors**. The last two
   show a count of actors and an **Open Log** link.
7. Save the level and the new assets.

When the bake completes, the **Meta Road** mode closes, so you see the baked meshes. Generated actors are hidden while
the mode is on.

![The baked road in the level from three-quarter view, the Meta Road mode off](/img/start/quick-start-result.png)

## What is written

| What | Where |
|---|---|
| Generated actor `<actor label>_Gen` | The current level, at the MetaRoad actor's transform, with its World Partition settings: runtime grid, HLOD layer, spatial loading, data layers |
| Its mesh components | One or more per layer the build settings switch on, for each **Sub Group** of the actor ([Actors and Grouping](/concepts/ActorsAndGrouping.md#how-to-split)). A layer with nothing to build, such as **Sidewalks** on roads without sidewalks, adds none |
| Static mesh assets | The folder the **Generated Assets** settings resolve |
| **Last Generated Actor** | Set on the MetaRoad actor (Details → **Meta Road**) |
| The road snapshot | Stored on the MetaRoad actor: [The Road Snapshot](/concepts/RoadSnapshot.md) |

```{figure} /img/bake/bake-static-mesh-outliner.png
:alt: The Outliner with a MetaRoad actor and its generated actor, the Details panel listing the generated actor's mesh components: SM_RoadSurface_0 and SM_RoadDecals_0 to SM_RoadDecals_2

1 the MetaRoad actor, 2 its generated actor, 3 a mesh component of the generated actor.
```

The layers are the sections of the actor's **Build Settings** ([where to open them](/baking/Triangulation.md#where-to-find-these-settings)):
**Drive Surface**, [Overlays](/baking/Overlays.md), [Decals](/baking/Decals.md), **Sidewalks**, **Curbs**, **Marks**,
**Lofting** {{pro}}, **Spline Meshes** and **Road Snapshot** (data, no mesh).

## Baking again

Edit the roads, then bake again. With **Replace on Regenerate** on (Details → **Meta Road**, default on), the bake first
removes the actor's previous generated actor and the mesh assets it made. Meshes you assigned through an attribute stay.
With it off, the old output stays beside the new.

**Clear Selected** and **Clear All** remove the generated actors and their assets and make nothing new. They ignore
**Replace on Regenerate**.

## Generated Assets

| Option | Default | What it does |
|---|---|---|
| **Generation Location** | **World Relative** | The root folder. **World Relative**: the current level's folder. **Global**: `/Game`. **Current Asset Browser Path**: the folder open in the Content Browser (`/Game` if none) |
| **Generation Mode** | **Auto Generate But Do Not Autosave** | **Auto Generate And Autosave** saves each asset at once. **Interactive Prompt To Save** asks for a folder once per bake; cancel it to cancel the bake |
| **Auto Generated Asset Path** | `_GENERATED` | Sub-folder under the root. Empty writes into the root |
| **Store Unsaved Level Assets In Top Level Game Folder** | on | **World Relative** only: a level never saved writes into `/Game` instead of `/Temp` |
| **Use Per User Autogen Subfolder** | on | Adds a sub-folder named after you, so people baking one level do not collide |
| **Autogen Subfolder User Name Override** | your OS user name | The name of that sub-folder |
| **Append Random String To Name** | on | Adds a short random suffix to each asset's name. Every bake makes new names |
| **Clean Strategy** | **Permanent Delete** | What a re-bake or **Clear** does with the old assets: **Permanent Delete** deletes them, **Move To Trash** moves them into a `_Trash` folder beside them |

With **Current Asset Browser Path**, the assets go straight into that folder: **Auto Generated Asset Path**, **Use Per
User Autogen Subfolder** and **Autogen Subfolder User Name Override** are hidden.

```{important}
With **Permanent Delete**, {kbd}`Ctrl+Z` after a re-bake or **Clear** brings the old generated actor back with empty
meshes, and the undo history from before the bake is gone. **Move To Trash** keeps everything undoable. The `_Trash`
folder is never emptied for you.
```

## See also

- [Triangulation](/baking/Triangulation.md)
- [Texturing](/baking/Texturing.md)
- [Preset Mode](/editing/PresetMode.md)
- [FBX Export](/baking/FbxExport.md)
- [Runtime Build](/baking/RuntimeBuild.md)
