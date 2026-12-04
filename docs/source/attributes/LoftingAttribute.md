# Lofting Attribute {{pro}}

Sweeps a 2D cross-section along a lane into one continuous mesh: bridge decks and their parapets, tunnels, retaining
walls, the underside of a raised ramp.

![A cross-section drawn in the road's sideways and up plane, swept along the lane into one surface](/img/attributes/lofting-cross-section.svg)

**Lofting** is a parent: you place a profile made from it. In the Content Browser choose **Meta Road → Attribute
Profile** and pick **RoadLaneAttributeLoftingDescriptor** in **Pick Parent Class**. Draw its cross-section in its editor;
the profile appears in the [attribute tree](/editing/AttributeMode.md) under its own name. A lane can carry several
Lofting profiles, each its own mesh: a deck and a tunnel, for example.

The result is one mesh with no joints. Keys change it along the way: they move, scale and roll the cross-section and
blend between keys, as for [Generate Attributes](/attributes/GenerateAttributes.md#key-fields). Lofting has no
**Length Of Segment**.

## The cross-section editor

Double-click the profile to open it.

![The Lofting Descriptor Editor: the Viewport canvas with a deck and two parapet curves, the Details tab and the Selected Curve tab](/img/attributes/lofting-editor.png)

| You want | You do |
|---|---|
| Move a point or a tangent handle | Drag it |
| Add a point | Right-click the curve: **Add Point Here** |
| Delete a point, change its interpolation | Right-click the point: **Delete Point**, **Interpolation Mode** |
| Add or delete a curve | Right-click: **Add Curve**, **Delete Curve** |
| Close a curve into a tube | Right-click it: **Closed** |
| Zoom, pan | Scroll; drag with the middle or right mouse button |
| Bring in a shape | **SVG** above the canvas: the closed paths of an SVG file become curves |

## A curve's properties

Each curve is one strip of the mesh with its own material. Its properties are in the **Selected Curve** tab.

| Property | Default | What it does |
|---|---|---|
| **Coordinate System** | **Relative (Normalized)** | **Relative (Normalized)**: X and Y run from -1 to 1 and stretch with the lane. X = -1 is the lane's left edge, X = 1 its right edge, Y = 1 half the lane's width. **Absolute (cm)**: X is the distance from the reference line, Y the height above the road, in cm. |
| **Material** | none | The material of this curve's strip. |
| **Chord Tolerance** | 2 | How far in cm the mesh may stray from the curve. Smaller is smoother. |
| **UV Scale** | 1, 1 | Texture tiling: X across the cross-section, Y along the road. |
| **Flip Normals** | off | Turns the faces inside out. |
| **Generate Caps** | on | Closes the ends of a closed curve. |

An open curve makes a shell, such as a deck or a wall; a closed curve makes a tube.

A key's **Override Height**, ticked, fixes the height Y = 1 stands for, in cm (500 by default), instead of half the
lane's width.

```{tip}
An **Absolute (cm)** curve ignores the keys: **Alignment**, **Scale**, **Offset**, **Roll** and the width overrides
change nothing. Use **Relative (Normalized)** for a shape that must follow the keys.
```

## Samples

`/MetaRoad/MetaRoad/Profiles/Lofting` holds **TunnelSample1**, **BridgeSample1** and **BridgeSample2**. Place one, or
open it to see how its curves are built.

![The three sample profiles built on a road: a tunnel and two bridge decks](/img/attributes/lofting-samples.png)

## See also

- [Generate Attributes](/attributes/GenerateAttributes.md): the key fields Lofting shares.
- [Attribute Profile](/profiles/AttributeProfile.md): make a profile.
- [Attribute mode](/editing/AttributeMode.md): add it to a lane and place keys.
