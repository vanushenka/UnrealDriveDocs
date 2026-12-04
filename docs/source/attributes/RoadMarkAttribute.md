# Mark Attribute

Paints a line along the lane's outer edge, the edge away from the center lane, from each key to the next. On the center
lane it paints the center marking.

![A road in Preview with a solid center marking that turns broken at a second Mark key](/img/attributes/road-mark-attribute-solid-to-broken.png)

## Where it goes

Any lane, the center lane too.

## Properties

| Property | Default | What it does |
|---|---|---|
| **Profile Source** | **Use Preset** | **Use Preset**: the line comes from a [Mark Profile](/profiles/MarkProfile.md). **Use Custom**: you set the line on this key |
| **Profile** | `solid_150` | The Mark Profile (with **Use Preset**). **None** leaves the stretch unpainted until the next key |
| **Override Material** | off | Paint this stretch in another material than the profile's (with **Use Preset**) |
| **Custom Profile** | -- | The line's type, width, dashes and color (with **Use Custom**) |

Neighboring keys and sections with the same profile and material make one line. Its dashes fit the whole length.

## Drop a profile on a lane

Select the lanes, then drag a Mark Profile from the Content Browser onto one of them
([Attribute Mode](/editing/AttributeMode.md#drop-an-asset-on-a-lane)).

```{video} /img/attributes/road-mark-attribute-drop-profile.mp4
:autoplay:
:loop:
:muted:
:playsinline:
```

```{important}
A dropped profile replaces every Mark key the lane had. To change one stretch only, select its key and pick the
**Profile** in the **Selection** panel.
```

## See also

- [Mark Profile](/profiles/MarkProfile.md): the asset that describes a line.
- [Attribute Mode](/editing/AttributeMode.md): add the attribute and its keys.
- [Attributes](/concepts/Attributes.md): how keys work.
