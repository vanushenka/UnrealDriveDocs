# Attributes

An attribute adds data or geometry along a lane: a speed limit, a painted line, a guardrail, a bridge deck. Every kind
works the same way: a row of keys placed along the lane, each key holding a value.

![One lane carrying three attributes, Speed, Mark and a guardrail, each a row of keys along the lane](/img/concepts/attributes-tracks.svg)

You add and edit attributes in [Attribute mode](/editing/AttributeMode.md).

## How an attribute works

| Part | What it is |
|---|---|
| Attribute | One kind on one lane, such as **Speed** on the right lane. A lane holds many kinds at once, one of each. |
| Key | A place along the lane where the value is set. Its **SOffset** is the distance in cm from where the lane starts. |
| Value | What the key holds: a number, a mark profile, a mesh and its spacing. Each kind has its own fields. |

A new attribute starts with one key at the lane's start. Right-click the lane and choose **Add Key** to add more; drag a
key along the lane.

Between two keys a value is either held or blended:

![Stepped keys hold their value until the next key; interpolated keys blend smoothly into the next](/img/concepts/attributes-stepped-interpolated.svg)

- **Stepped:** the value holds until the next key. Most kinds work this way, such as **Speed** and **Mark**.
- **Interpolated:** the value blends into the next key's. **Cross Section**, **Sidewalk Height**, **Landscape** and the
  [kinds you make from a parent](#kinds-you-make-from-a-parent) work this way.

## Data or geometry

| An attribute makes | Kinds | You get it |
|---|---|---|
| Data | **Speed**, **Signal**, your own kinds | Read by PCG (**Get Road Attribute Keys** {{pro}}), a [Traffic Controller](/traffic/TrafficController.md) or your own code |
| Geometry | **Mark**, **Polygon**, the generate kinds, **Lofting** | Built into the road mesh, or placed along the lane as meshes and actors |
| A changed surface | **Road Zone**, **Cross Section**, **Sidewalk Height**, **Curb Cut** | The road surface itself changes over the stretch |
| A changed landscape | **Landscape** | The Unreal landscape is shaped along the road |

## The kinds

The labels are as the attribute tree shows them.

| Kind | What it does | Where it goes |
|---|---|---|
| [Speed](/attributes/SpeedAttribute.md) | The speed limit along the lane, in m/s (**Max Speed**) | Any lane |
| [Signal](/attributes/SignalAttribute.md) | A traffic light on the lane, switched by a [Traffic Controller](/traffic/TrafficController.md) | A lane, not the center lane |
| [Mark](/attributes/RoadMarkAttribute.md) | Painted lines: the center marking, edge lines, dashes | Any lane |
| [Road Zone](/attributes/RoadZoneAttribute.md) | Another surface type, material or texture density over a stretch | A lane, not the center lane |
| [Cross Section](/attributes/CrossSectionAttribute.md) | Lowers the driving surface toward its edges, so water drains | The center lane only |
| [Sidewalk Height](/attributes/SidewalkHeightAttribute.md) | Raises or lowers the sidewalk, for ramps and slopes | A sidewalk lane |
| [Curb Cut](/attributes/CurbCutAttribute.md) {{pro}} | Drops the curb at a crossing or a driveway | A sidewalk lane |
| [Polygon](/attributes/PolygonAttribute.md) {{pro}} | Stamps a shape on the road: stop lines, arrows, hatching | Any lane |
| [Landscape](/attributes/LandscapeAttribute.md) {{pro}} | Shapes the landscape along the road | The center lane only |

On a closed road whose middle is sidewalk, **Sidewalk Height** and **Curb Cut** go on its center lane.

### Kinds you make from a parent

These kinds need a profile first: a parent is not in the tree itself. Make an **Attribute Profile** of one (Content
Browser → **Meta Road**) and set its mesh or actor; the profile then appears in the tree under its own name.

| Parent | What a profile of it does |
|---|---|
| [Spline Mesh](/attributes/SplineMeshAttribute.md) | Bends a static mesh along the lane: guardrails, barriers, curbs |
| [Spline Component](/attributes/ComponentTemplateAttribute.md) | Repeats a component along the lane: cones, posts |
| [Spline Actor](/attributes/ActorTemplateAttribute.md) | Repeats an actor along the lane: lamp posts, power lines |
| [Lofting](/attributes/LoftingAttribute.md) {{pro}} | Sweeps a 2D cross-section into a surface: bridges, tunnels, walls |
| [Generate](/attributes/GenerateBlueprintAPI.md) | Anything: you build the geometry in its **GenerateAsset** event, in Blueprint |

See [Generate Attributes](/attributes/GenerateAttributes.md) for how these place geometry on the road surface.

## Extending attributes

To add your own kind, make an [Attribute Profile](/profiles/AttributeProfile.md). For your own geometry, use a profile
of **Generate** in Blueprint; for a new value type in C++, see the [C++ API](/reference/CPP_API.md).

## The attribute tree

In [Attribute mode](/editing/AttributeMode.md) the tree lists every kind, with a search box. The pin column sets or
removes a kind on the selected lanes.

```{figure} /img/concepts/attributes-tree.png
:alt: The Attribute mode panel: the searchable attribute tree with its pin, Attribute and Type columns

1 **Search attributes...**, 2 the pin column, 3 **Attribute**, 4 **Type**.
```

## See also

- [Attribute Mode](/editing/AttributeMode.md): add, key and edit attributes.
- [Roads](/concepts/RoadModel.md): the lanes that carry attributes.
- [Attribute Profile](/profiles/AttributeProfile.md): make and pre-set a kind.
