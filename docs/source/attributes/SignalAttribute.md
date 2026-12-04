# Signal Attribute

A traffic light on a lane, switched through its phases by a [Traffic Controller](/traffic/TrafficController.md). The
key says where the light stands; the lane says which traffic it controls.

![A crossing in Attribute mode with a Signal key on each lane that leads into it: a pole, a colored head and a line with an arrowhead](/img/attributes/signal-attribute-approaches.png)

## Where it goes

A lane, not the center lane. Put one key on each lane the light controls.

## Properties

| Property | Default | What it does |
|---|---|---|
| **Kind** | **Traffic Light** | **Traffic Light**: three lamps, for vehicles. **Pedestrian Light**: two lamps |
| **ZOffset** | 500 cm | Height of the light's head above the road |
| **Country**, **Type**, **Sub Type** | empty | The signal's [OpenDRIVE](/integrations/OpenDrive.md) codes. Empty: they follow **Kind**. Fill them only to match a given code |
| **Signal Id** | set by itself | Read-only. The name a controller knows the signal by; a copied signal gets its own |

## Place and link a signal

1. In [Attribute Mode](/editing/AttributeMode.md), click **Signal** in the tree.
2. Select a lane that leads into the junction and click the pin, or right-click the lane → **Create Attribute**.
3. Drag the key to where the stop line is.
4. Right-click the key and pick **Link to** *controller* in the **Traffic Signal** section. All the menu's entries:
   [Link signals](/traffic/TrafficController.md#link-signals).

```{video} /img/attributes/signal-attribute-place.mp4
:autoplay:
:loop:
:muted:
:playsinline:
```

A key controls the lane from its place to the next key, or to the lane's end, in the direction of traffic. The viewport
draws that stretch as a line with an arrowhead.

A linked signal shows the color of its state in the previewed phase; an unlinked one is drawn in a neutral color. The
label beside a selected signal names its controller, or says **unlinked**.

```{important}
A signal makes no mesh. Place the light's model yourself, or put it along the road with a
[Spline Actor](/attributes/ActorTemplateAttribute.md) attribute, and drive it from the controller's
**On Phase Changed** event.
```

## See also

- [Traffic Controller](/traffic/TrafficController.md): phases, states and the clock in a game.
- [Attributes](/concepts/Attributes.md): how keys work.
