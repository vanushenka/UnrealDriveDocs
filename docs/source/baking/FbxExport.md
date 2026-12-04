# FBX Export

```{note}
**I/O → Export → FBX** in the [Meta Road mode](/editor-mode/MetaRoadEditorMode.md).
```

**FBX Export** writes the road meshes of MetaRoad actors to `.fbx` files, for other 3D programs and engines.

![The Export FBX window with its Source, Output, Content, FBX Format and After Export options](/img/io/fbx-export-window.png)

## Steps

1. To export baked meshes, bake first: **Create → Bake**. Or set **Mesh Source** to **From scratch (in RAM)**.
2. Click **I/O → Export → FBX**. The **Export FBX** window opens.
3. Set the options.
4. Click **Export Selected** (the selected MetaRoad actors) or **Export All** (every MetaRoad actor in the level).

A notification shows the progress, with **Cancel**. At the end it counts the files written and the actors skipped, with
**Show in Explorer**.

The buttons are greyed while a bake or another export runs, and once the Meta Road mode is closed.

## Options

| Option | Default | What it does |
|---|---|---|
| **Mesh Source** | **Generated assets** | **Generated assets**: the meshes **Bake** made. **From scratch (in RAM)**: builds the meshes in memory; the level and the Content Browser stay as they are. |
| **Output Directory** | `<Project>/Saved/Export/FBX` | The folder the files go to. |
| **File Layout** | **One file per road** | **One file per road**: a file per MetaRoad actor. **Single combined file**: everything in one file. **One file per mesh**: a file per mesh component. |
| **Combined File Name** | `MetaRoadExport` | The file name for **Single combined file**. |
| **File Name Prefix** | empty | Put before every file name. |
| **Overwrite Existing** | on | Off: a file that exists is skipped. |
| **Export Static Meshes** | on | Include the static meshes. |
| **Export Spline Meshes** | on | Include the spline meshes. |
| **Pivot** | **Centered at road origin** | **Centered at road origin**: each file around its actor's origin. **Keep world position**: the level's coordinates. |
| **Fbx Version** | **FBX 2013** | The FBX version written, 2013 to 2020. |
| **Export as Text** | off | Text FBX instead of binary: larger, for debugging. |
| **Force Front XAxis** | off | X forward instead of -Y. |
| **Export Vertex Color** | on | Write vertex colours. |
| **Export LOD** | off | Write the meshes' levels of detail. |
| **Export Collision** | off | Write collision, for static meshes. |
| **Open Folder After Export** | on | Shows the folder when the export ends. |

## What the file holds

| | |
|---|---|
| Units | Centimetres, as in Unreal |
| Axes | Z up, -Y forward (X with **Force Front XAxis**) |
| Materials | One per material slot, with the name of the material in Unreal |
| File names | `<Prefix><actor label>.fbx`; `<Prefix><actor label>_<component>.fbx` for **One file per mesh**; `<Prefix><Combined File Name>.fbx` |

Two files of one export never share a name: the second gets `_2`, the next `_3`.

```{important}
With **Generated assets**, a MetaRoad actor that was never baked is skipped. Bake it, or use **From scratch (in RAM)**.
```

**Single combined file** keeps every mesh at its world position, whatever **Pivot** says, so the roads keep their layout.

## See also

- [Bake](/baking/BakeStaticMesh.md)
- [MR Network (MRN)](/io/MRN.md)
- [The Meta Road Editor Mode](/editor-mode/MetaRoadEditorMode.md)
