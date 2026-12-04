# Traffic Controller

**Meta Traffic Controller** is a component that runs traffic lights. It links [Signal](/attributes/SignalAttribute.md)
keys and switches them through **phases**: each phase lasts a number of seconds and gives every linked signal a state.
It draws no meshes: use its **On Phase Changed** event to switch your own light meshes.

![A crossing with a selected Traffic Controller: the signal heads in the colors of the previewed phase, a line along each controlled lane](/img/junctions/traffic-controller-preview.png)

## Traffic Control and the controller

A junction's **Traffic Control** and a traffic controller are set apart. A junction with lights wants both: **Signal**
on the junction's card, and a controller that links its lights.

| | **Traffic Control** | Meta Traffic Controller |
|---|---|---|
| Says | Who has priority: **None**, **Uncontrolled**, **Stop**, **Yield**, **Signal** | Which light shows what, and for how long |
| Set in | The junction's card, [Edit a Junction](/editing/JunctionMode.md) | The component's Details |
| In a game | Data only | Runs its phases |
| [OpenDRIVE](/integrations/OpenDrive.md) export {{pro}} | **Stop**, **Yield**, **Signal**: a `<signal>` at each arm that has no Signal key; **Signal** lights get a `<controller>` | A `<controller>` with a `<control>` per linked signal; phases and settings in `<userData>`. Not exported if it links no signal of the file |
| OpenDRIVE import {{pro}} | Set from the lights and signs at each arm | Made from each `<controller>` |

## Add a controller

1. Select the actor of a road the lights stand on, or the MetaRoad actor that holds the junction.
2. In **Details**, click **Add** → **Meta Traffic Controller**.

A signal can link only to controllers on its road's actor or on the actors of that road's junctions.

## Properties

The **Traffic Controller** category:

| Property | Default | What it does |
|---|---|---|
| `Display Name` | empty | The name in menus and labels; the component's name when empty |
| `Delay` | 0 s | Extra seconds for the first phase only; later cycles run at the plain durations. Give neighboring controllers different values for a green wave |
| `Sync Reference` | none | The controller `Delay` is counted from. Exported data only: the clock in a game does not read it |
| `Auto Advance` | on | In a game, each phase lasts its duration, then the next starts; after the last, the first |
| `Controller Id` | set by itself | Read-only, under the advanced properties. The controller's identity; a copy gets its own |

## Link signals

Select the controller component itself, not only its actor, to see its signals: each a pole, a head and a line along
its lane. Right-click a head there to link it: no sub-mode is needed.

| A head drawn | Means |
|---|---|
| In its state's color in the previewed phase, on a thick line | Linked to the selected controller, or to the actor's only controller |
| Dark blue-gray, on a thin line | Linked to another controller, or maybe to one in a part of the level that is not loaded |
| Light blue, on a thin line | Not linked |

A signal on a road of another actor shows there only once it is linked: link it from its right-click menu in
**Edit → Attribute**. Dragging a head does not move it: move signals in [Attribute mode](/editing/AttributeMode.md).

```{video} /img/junctions/traffic-controller-link.mp4
:autoplay:
:loop:
:muted:
:playsinline:
```

Right-click a signal head:

| Entry | Does |
|---|---|
| **Link to** *controller* | Links the signal; it starts **Red** in every phase |
| **Unlink from** *controller* | Takes the signal off the controller |
| **Set State in Phase '…'** | Sets the signal's state in the previewed phase |
| **No Traffic Controller here** (grayed) | No controller on the road's actor or its junctions' actors |
| **Maybe linked elsewhere (not loaded)** (grayed) | A controller in a part of the level that is not loaded links it: load that part first |

Each entry is one undo step. In **Edit → Attribute** the controller draws nothing; the signal's right-click menu there
has the same entries.

Links follow the road: a road cut in two by **Split Spline** or a junction build keeps its lights' links, and a light
on another actor's road is driven too. To copy a controller, copy its actor together with the roads of its lights; a
controller copied without those roads drives none. A road copied alone keeps none: the original keeps its links, and
the copy's lights come unlinked.

## Phases

The controller's Details panel holds the phase editor.

![The phase editor: the Phases list with one phase selected, and its Signal States list with a state per linked signal](/img/junctions/traffic-controller-phases.png)

| Control | What it does |
|---|---|
| **Add** | Adds a phase at the end; its states are copied from the last phase, all **Red** for the first |
| **Duplicate** | Copies the selected phase |
| A phase row | Its name, its duration in seconds (10 by default; 0 passes at once) and a delete button |
| The selected phase | The viewport shows its states. Not saved; play always starts at the first phase |
| **Signal States —** *phase* | A row per linked signal, *road · Lane N · S=Xm*: **Off**, **Red**, **Red Yellow**, **Green** or **Yellow**, and an unlink button |

A signal row may say instead:

- *Signal on a road not loaded (its cell streamed out)*: it comes back when that part of the level loads.
- *Missing signal (stale link)*: the signal key is gone. Unlink it, or bring the key back.

Phases cannot be reordered: add them in the order of the cycle. With several controllers selected the panel says
*Phase editing is not available for multi-selection.*

## In a game

The clock runs in a game world only: Play In Editor or a packaged game.

- Play starts at the first phase. With `Auto Advance` on, the phases follow each other in a loop.
- **On Phase Changed** fires on every switch, and once at the start for the first phase.

Blueprint or C++: `Set Phase`, `Advance Phase`, `Get Current Phase Index`, `Get Signal State`. Turn `Auto Advance` off
to drive the cycle yourself.

## See also

- [Signal Attribute](/attributes/SignalAttribute.md)
- [Edit a Junction](/editing/JunctionMode.md)
- [OpenDRIVE Import and Export](/integrations/OpenDrive.md)
