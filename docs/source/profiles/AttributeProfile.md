# Attribute Profile

An Attribute Profile is a kind of [attribute](/concepts/Attributes.md) you make yourself: a Blueprint made from a parent
attribute class. It appears in the [attribute tree](/editing/AttributeMode.md) under its own name, with no change to
the plugin.

![The Pick Parent Class window of a new Attribute Profile, listing Spline Mesh, Spline Component, Spline Actor, Lofting and Generate](/img/profiles/attribute-profile-pick-parent.png)

## Make one

1. In the Content Browser, right-click → **Meta Road** → **Attribute Profile**.
2. In **Pick Parent Class**, pick the parent. The usual ones:

   | Parent | A profile of it |
   |---|---|
   | [Spline Mesh](/attributes/SplineMeshAttribute.md) | Bends a static mesh along the lane |
   | [Spline Component](/attributes/ComponentTemplateAttribute.md) | Repeats a component along the lane |
   | [Spline Actor](/attributes/ActorTemplateAttribute.md) | Repeats an actor along the lane |
   | [Lofting](/attributes/LoftingAttribute.md) {{pro}} | Sweeps a cross-section into a surface |
   | [Generate](/attributes/GenerateBlueprintAPI.md) | Builds any geometry in its **GenerateAsset** event |

3. Open the profile and set what it places: the mesh, the component or the actor.

Drop the profile onto a selected lane to add it there: see
[Attribute Mode](/editing/AttributeMode.md#drop-an-asset-on-a-lane).

## See also

- [Attributes](/concepts/Attributes.md): every kind, and the parents.
- [Generate Attributes](/attributes/GenerateAttributes.md): how these place geometry on the road.
