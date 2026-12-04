# Traffic Controller

**Meta Traffic Controller** is a component that runs traffic lights. It links [Signal](/attributes/SignalAttribute.md)
keys and switches them through **phases**: each phase lasts a number of seconds and gives every linked signal a state.
It holds data and a clock, no meshes: drive your own light meshes from its **On Phase Changed** event.

![A crossing with a selected Traffic Controller: the signal heads in the colours of the previewed phase, a line along each controlled lane](/img/junctions/traffic-controller-preview.png)

## Traffic Control and the controller

A junction's **Traffic Control** and a traffic controller are two things, each set on its own. A junction with lights wants both:
**Signal** on the junction's card, and a controller that links its lights.

| | **Traffic Control** | Meta Traffic Controller |
|---|---|---|
| Says | Who has priority: **None**, **Uncontrolled**, **Stop**, **Yield**, **Signal** | Which light shows what, and for how long |
| Set in | The junction's card, [Edit a Junction](/editing/JunctionMode.md) | The component's Details |
| In a game | Data only | Runs its phases |
| OpenDRIVE export {{pro}} | **Stop**, **Yield**, **Signal**: a `<signal>` at each arm where no Signal key says it already; the lights made for **Signal** get a `<controller>` | A `<controller>` with a `<control>` for each linked signal in the file; its phases and settings in its `<userData>` |

An OpenDRIVE import makes a controller of each `<controller>` in the file, and sets each junction's **Traffic Control**
from the lights and signs at its arms. A controller that links no signal of the file is not exported.

## Add a controller

1. Select the actor that holds the junction, or a road its lights stand on.
2. In the Details panel, **Add** → **Meta Traffic Controller**.

A signal's **Link to** menu offers the controllers of its road's actor and of the actors of every junction that road
belongs to.

## Properties

The **Traffic Controller** category:

| Property | Default | What it does |
|---|---|---|
| `Display Name` | empty | The name in menus and labels; the component's name when empty |
| `Delay` | 0 s | The first phase lasts its duration plus `Delay`; later cycles run at the plain durations. Offset controllers for a green wave |
| `Sync Reference` | none | The controller `Delay` is counted from. Exported data only: the clock in a game does not read it |
| `Auto Advance` | on | In a game, each phase lasts its duration, then the next starts; after the last, the first |
| `Controller Id` | set by itself | Read-only, under the advanced properties. The controller's identity; a copy gets its own |

## Link signals

Select the controller component itself, not only its actor, to see its signals: each with a pole, a head and a line
along its lane. Signals of a selected controller take the colour of their state in the previewed phase. Dragging a head
does not move it: move signals in [Attribute mode](/editing/AttributeMode.md).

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
| **No Traffic Controller here** (greyed) | No controller on the road's actor or its junctions' actors |
| **Maybe linked elsewhere (not loaded)** (greyed) | A controller in a part of the level that is not loaded links it: load that part first |

Each entry is one undo step. In **Edit → Attribute** the controller draws nothing; the signal's right-click menu there
has the same entries.

Links follow the road. A road cut in two, by Split or by a junction build, keeps its lights' links, and a light on a road
of another actor is driven too. Copy the controller's actor together with the roads of its lights: the copy then drives
its own lights. A controller copied without those roads drives none.

## Phases

The controller's Details panel holds the phase editor.

![The phase editor: the Phases list with one phase selected, and its Signal States list with a state per linked signal](/img/junctions/traffic-controller-phases.png)

| Control | What it does |
|---|---|
| **Add** | Adds a phase at the end; its states are copied from the last phase, all **Red** for the first |
| **Duplicate** | Copies the selected phase |
| A phase row | Its name, its duration in seconds (10 by default) and a delete button |
| The selected phase | The viewport shows its states. Not saved; play always starts at the first phase |
| **Signal States —** *phase* | A row per linked signal, *road · Lane N · S=Xm*: **Off**, **Red**, **Red Yellow**, **Green** or **Yellow**, and an unlink button |

A signal row may say instead:

- *Signal on a road not loaded (its cell streamed out)*: it comes back when the cell loads.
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
- [OpenDRIVE](/integrations/OpenDrive.md)
