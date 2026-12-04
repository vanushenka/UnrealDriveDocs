# Signal Attribute

A traffic light on a lane. The key says where the light stands; the lane says which traffic it controls and in which
direction. A [Traffic Controller](/traffic/TrafficController.md) switches it through its phases.

![A crossing in Attribute mode with Signal keys on the approach lanes: a pole and a coloured head at each key, a line with an arrowhead along each lane](/img/attributes/signal-attribute-approaches.png)

## Place a signal

1. In [Attribute mode](/editing/AttributeMode.md), click **Signal** in the tree.
2. Select an approach lane and click the pin, or right-click the lane → **Create Attribute**.
3. Drag the key to where the stop line is.

Each key controls the lane from its place to the next key in the direction of traffic, or to the lane's end. The
viewport draws that stretch as a line with an arrowhead. On a lane running against the road's direction the line runs
the other way.

A signal goes on a lane, never on the center lane. Put one key on each lane the light controls.

```{video} /img/attributes/signal-attribute-place.mp4
:autoplay:
:loop:
:muted:
:playsinline:
```

## Properties

| Property | Default | What it does |
|---|---|---|
| **Kind** | **Traffic Light** | **Traffic Light**: three lamps, for vehicles. **Pedestrian Light**: two lamps |
| **ZOffset** | 500 cm | Height of the light's head above the road |
| **Country**, **Type**, **Sub Type** | empty | OpenDRIVE codes of the signal. Empty: worked out from **Kind**. Fill them only to match a given code |
| **Signal Id** | set by itself | Read-only. What a controller knows the signal by; a copied signal gets its own |

## Link it to a controller

Select the key, right-click it, and pick **Link to** *controller* in the **Traffic Signal** section. The menu lists the
controllers of the road's actor and of its junctions' actors. Every entry of that menu:
[Link signals](/traffic/TrafficController.md#link-signals).

An unlinked signal is drawn in a neutral color. A linked one takes the color of its state in the phase the controller
previews: red, red and yellow, green, yellow, or grey for off. The label beside a selected signal names its controller,
or says **unlinked**.

```{important}
A signal makes no mesh. Place the light's model yourself, or put it along the road with a
[Spline Actor](/attributes/ActorTemplateAttribute.md) attribute, and drive it from the controller's
**On Phase Changed** event.
```

## See also

- [Traffic Controller](/traffic/TrafficController.md): phases, states and the clock in a game.
- [Attributes](/concepts/Attributes.md): how keys work.
