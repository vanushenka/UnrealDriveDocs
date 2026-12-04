# Mark Profile

A Mark Profile describes a painted line: its width, its dashes and its color. The
[Mark attribute](/attributes/RoadMarkAttribute.md) paints it along a lane.

![The Mark Profile editor: a broken line in the preview, its Width, Long and Gap in Details](/img/profiles/mark-profile-editor.png)

Make one in the Content Browser (right-click → **Meta Road** → **Mark Profile**). Double-click it to open its editor.

## Properties

`Lane Mark Profiles` sets the kind of line: **Road Lane Mark Profile Solid**, **Road Lane Mark Profile Broken** or
**Road Lane Mark Profile Double**. Each kind has its own fields:

| Kind | Property | Default | What it does |
|---|---|---|---|
| Solid, Broken | `Width` | 15 cm | The line's width |
| Broken | `Long`, `Gap` | 300 cm, 450 cm | A dash and the gap after it. The build fits whole dashes to the line's length |
| Double | `Left`, `Right` | -- | The two lines, each a kind of its own |
| Double | `Gap` | 400 cm | From the center of one line to the center of the other |
| Solid, Broken | `Vertex Color` | white | The color written into the line's mesh |
| Solid, Broken | `Default Material` | -- | The line's material. A Mark key can override it |
| All | `Type` | `Solid`, `Broken`, `None` by kind | A label for your own systems: traffic, export. It changes nothing in the mesh |

```{tip}
Set `Type` to what the line means. A wrong `Type` looks right and reads wrong.
```

## See also

- [Mark Attribute](/attributes/RoadMarkAttribute.md): paint a profile on a lane, or drop one onto it.
- [Profiles](/profiles/Profiles.md): the Mark Profiles MetaRoad ships.
