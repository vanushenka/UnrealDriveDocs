# Tile Map Window

```{note}
**Place Actors** panel: search for **Tile Map Window**. Editor only: a packaged game does not have it.
```

A **Tile Map Window** shows a web map under the level, made of map tiles. Use it to draw roads over a real place. Its
**Import roads here** button (Details panel) brings in the roads of the area it shows: see
[OpenStreetMap Import](/integrations/OpenStreetMap.md) {{pro}} {{experimental}}.

```{figure} /img/io/tile-window-under-road.png
:alt: A Tile Map Window seen from above in Schematic: map tiles fill the ground, a road's lanes run along a street of the map

Map: © OpenStreetMap contributors
```

## Steps

1. Drag a **Tile Map Window** from **Place Actors** into the level.
2. In the **Details** panel, pick a **Source**.
3. Set **Longitude** and **Latitude** of the place. The tiles are fetched at once.
4. Set **Zoom** for the detail and **Window Size** for the area.

## Options

| Option | Default | What it does |
|---|---|---|
| **Source** | the first of the list | Where the tiles come from (see below). |
| **Use World Coordinate Space** | off | Off: the window's own position is at **Longitude** and **Latitude**. On: the level's origin is there (below). |
| **Longitude**, **Latitude** | 30.249716, 59.984076 | The place shown, in degrees. |
| **World Orign Offset** | 0, 0, 0 | With **Use World Coordinate Space**: the level point, in cm, that stands at **Longitude** and **Latitude**. |
| **Window Size** | 10 × 10 | Tiles across and down, 1 to 30. |
| **Zoom** | 18 | The map's zoom level, 1 to 24. Higher shows more detail on smaller tiles. |
| **Body Height** | 100 cm | The height of the window's collision box. |
| **Material** | `M_TileMapWindow` | The material the tiles are drawn with. |
| **UpdateGrid** | button | Lays out and fetches the tiles again. |
| **Clear Cache** | button | Deletes every fetched tile kept on disk, in `<Project>/Saved/TileCache`. Each is fetched again the next time it is shown. |

A tile has its true size at its zoom and place, so roads drawn on it keep real distances.

Each tile is a texture. A large **Window Size** at a high **Zoom** takes much video memory: 30 × 30 is 900 tiles.

## World coordinate space

To cover a large area piece by piece, lay one map under the whole level and move the window over it:

1. Tick **Use World Coordinate Space**.
2. Set **World Orign Offset** if the level point at **Longitude** and **Latitude** is not the origin.
3. Move the window. It shows the part of the map under its new position.

```{video} /img/io/tile-window-world-space.mp4
:autoplay:
:loop:
:muted:
:playsinline:
:caption: Map: © OpenStreetMap contributors
```

## Map sources

Pick a source in **Source**. The list is set in **Project Settings → Plugins → MetaRoad Editor → Tile Map Sources →
Tile Sources**. Add your own source there, or change one.

| Field | Default | What it does |
|---|---|---|
| **URL** | -- | The tile address. `{x}`, `{y}` and `{z}` become the tile's column, row and zoom (example below). Empty: no tiles. |
| **Projection** | **Web Mercator** | The source's projection: **Web Mercator** or **World Mercator**. |
| **Attribution** | empty | The credit line of the source. |
| **Max Zoom** | 19 | The largest zoom the source serves. The window's **Zoom** is not held to it. |
| **Tile Size** | 256 | A tile's size in pixels. |
| **Registration (m east, north)** | 0, 0 | How far the source's map is shifted from the real place, in meters, east and north. |

```text
https://tiles.example.com/{z}/{x}/{y}.png
```

Who reads which field: the Tile Map Window, **URL** and **Projection**; the OpenStreetMap import's map, also
**Attribution**, **Max Zoom** and **Tile Size**; [Eyes](/integrations/Eyes.md) {{pro}}, all six.

```{important}
Use a source only as its terms allow.
```

## See also

- [Visibility](/misc/Visibility.md): **Tiles Visibility** shows or hides every window's tiles.
- [OpenStreetMap Import](/integrations/OpenStreetMap.md)
- [OpenDRIVE Import and Export](/integrations/OpenDrive.md)
