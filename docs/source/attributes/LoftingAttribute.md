# Lofting Attribute {{pro}}

Sweeps a cross-section you draw along a lane into one continuous mesh, with no joints: bridge decks and their
parapets, tunnels, retaining walls, the underside of a raised ramp.

![A cross-section drawn in the road's sideways and up plane, swept along the lane into one surface](/img/attributes/lofting-cross-section.svg)

## Where it goes

Any lane, the center lane too. A lane can carry several Lofting profiles, each its own mesh: a deck and a tunnel, for
example.

## Properties

Keys move, scale and roll the cross-section and blend between keys, as in
[Generate Attributes](/attributes/GenerateAttributes.md#key-fields). There is no **Length Of Segment**.

Each curve of the cross-section is one strip of the mesh with its own material. An open curve makes a shell, such as a
deck or a wall; a closed curve makes a tube. Its properties are in the editor's **Selected Curve** tab:

| Property | Default | What it does |
|---|---|---|
| **Coordinate System** | **Relative (Normalized)** | **Relative (Normalized)**: X and Y run from -1 to 1 and stretch with the lane. **Absolute (cm)**: X is the distance from the reference line, Y the height above the road, in cm |
| **Material** | none | The material of this curve's strip |
| **Chord Tolerance** | 2 | How far in cm the mesh may stray from the curve. Smaller is smoother |
| **UV Scale** | 1, 1 | Texture tiling: X across the cross-section, Y along the road |
| **Flip Normals** | off | Turns the faces inside out |
| **Generate Caps** | on | Closes the ends of a closed curve |

In **Relative (Normalized)**, X = -1 is the lane's left edge and X = 1 its right edge. Y = 1 is half the lane's width,
or, with a key's **Override Height** ticked, that height in cm (500 by default).

## Make a profile

Make an [Attribute Profile](/profiles/AttributeProfile.md) with the parent **RoadLaneAttributeLoftingDescriptor**, then
double-click it to draw its cross-section. It appears in the attribute tree under its own name.

![The Lofting Descriptor Editor: the Viewport canvas with the bridge's cross-section outline, the Details tab and the Selected Curve tab](/img/attributes/lofting-editor.png)

| You want | You do |
|---|---|
| Move a point or a tangent handle | Drag it |
| Add a point | Right-click the curve: **Add Point Here** |
| Delete a point, change its interpolation | Right-click the point: **Delete Point**, **Interpolation Mode** |
| Add or delete a curve | Right-click: **Add Curve**, **Delete Curve** |
| Close a curve into a tube | Right-click it: **Closed** |
| Zoom, pan | Scroll; drag with the middle or right mouse button |
| Bring in a shape | **SVG** above the canvas: the closed paths of an SVG file become curves |

Samples in `/MetaRoad/MetaRoad/Profiles/Lofting`: **TunnelSample1**, **BridgeSample1**, **BridgeSample2**.

![Two sample profiles built on two roads: TunnelSample1's shell over one, BridgeSample1's deck with its beams under the other](/img/attributes/lofting-samples.png)

```{tip}
An **Absolute (cm)** curve ignores the keys: **Alignment**, **Scale**, **Offset**, **Roll** and the width overrides
change nothing. Use **Relative (Normalized)** for a shape that must follow the keys.
```

## See also

- [Generate Attributes](/attributes/GenerateAttributes.md): the key fields Lofting shares.
- [Attribute Profile](/profiles/AttributeProfile.md): make a profile.
- [Attribute Mode](/editing/AttributeMode.md): add it to a lane and place keys.
