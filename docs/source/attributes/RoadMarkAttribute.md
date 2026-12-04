# Mark Attribute

Paints a line along the lane's outer edge, the edge away from the center line. On the center lane it paints the center
line. Each key sets the line from its place to the next key, so one lane can go from solid to broken and back.

![A road in Preview with a solid center line that turns broken at a second Mark key](/img/attributes/road-mark-attribute-solid-to-broken.png)

## Properties

| Property | Default | What it does |
|---|---|---|
| **Profile Source** | **Use Preset** | **Use Preset**: the line comes from a [Mark Profile](/profiles/MarkProfile.md) asset. **Use Custom**: you set the line on this key |
| **Profile** | `solid_150` | The Mark Profile (with **Use Preset**). **None** paints no line until the next key |
| **Override Material** | off | Paint this stretch in another material than the profile's (with **Use Preset**) |
| **Custom Profile** | -- | The line's type, width, dashes and color (with **Use Custom**) |

Lines of neighbouring keys and sections with the same profile and material join into one line, its dashes fitted to
the whole length. Any lane can take the attribute.

## Drop a profile on a lane

Select the lanes in Section or Attribute mode, then drag a Mark Profile from the Content Browser onto one of them.
Each selected lane gets one Mark key at its start with that profile.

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
