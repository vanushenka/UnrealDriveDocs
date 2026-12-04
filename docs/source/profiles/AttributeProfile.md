# Attribute Profile

An Attribute Profile is an [attribute](/concepts/Attributes.md) of your own: a Blueprint based on one of MetaRoad's
attribute kinds, its parent.

![The Pick Parent Class window of a new Attribute Profile, listing MetaRoad's attribute classes by class name](/img/profiles/attribute-profile-pick-parent.png)

## Make one

1. In the Content Browser, right-click → **Meta Road** → **Attribute Profile**.
2. In **Pick Parent Class**, pick the parent by its class name (table below), then click **Select**.
3. The profile opens in the Blueprint editor. Click **Class Defaults**.
4. Set what the profile places (table below).

## The parents

| Class name | Attribute it gives | Set in **Class Defaults** |
|---|---|---|
| **RoadLaneAttributeSplineMeshDescriptor** | [Spline Mesh](/attributes/SplineMeshAttribute.md): bends a static mesh along the lane | **Static Mesh** |
| **RoadLaneAttributeComponentTemplateDescriptor** | [Spline Component](/attributes/ComponentTemplateAttribute.md): repeats a component along the lane | **Component Template** |
| **RoadLaneAttributeActorTemplateDescriptor** | [Spline Actor](/attributes/ActorTemplateAttribute.md): repeats an actor along the lane | **Actor** |
| **RoadLaneAttributeLoftingDescriptor** {{pro}} | [Lofting](/attributes/LoftingAttribute.md): sweeps a cross-section into a surface | **Items**: the cross-section's curves and materials |
| **RoadLaneAttributeGenerateDescriptor** | [Generate](/attributes/GenerateBlueprintAPI.md): builds any geometry you script in Blueprint | The **GenerateAsset** event, in the Event Graph |

## Use it

In [Attribute Mode](/editing/AttributeMode.md) it is a kind in the attribute tree, under its own name: put it on a lane as any
other kind.
Or drop the profile onto a selected lane: see [Attribute Mode](/editing/AttributeMode.md#drop-an-asset-on-a-lane).

## See also

- [Attributes](/concepts/Attributes.md): every kind and its parent.
- [Generate Attributes](/attributes/GenerateAttributes.md): build geometry along a lane.
- [Profiles](/profiles/Profiles.md): the sample Attribute Profiles MetaRoad ships.
