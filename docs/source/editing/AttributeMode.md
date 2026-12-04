# Attribute Mode

```{note}
**Edit → Attribute** in the Meta Road mode, then select a road.
```

Attribute mode puts attributes on lanes and places their keys. What an attribute is, and every kind:
[Attributes](/concepts/Attributes.md).

```{figure} /img/attributes/attribute-mode-panel.png
:alt: Attribute mode on a straight road: the attribute tree in the mode panel, Speed keys on the right lane, a selected key with its overlay and its fields in the Selection panel

1 the attribute tree, 2 the pin column, 3 a key on the lane, 4 the key overlay, 5 the **Selection** panel.
```

## What you see

- **The attribute tree** in the mode panel lists every kind of the project; hover one for its description. The kind
  you click is the one you edit. For a Blueprint kind, **Type** names the built-in kind it extends.
- **The viewport** shows the keys of that kind on every lane that carries it. The selected lane is drawn bright.
- **The key overlay**, beside a selected key, is titled after the kind, such as **Speed Key**. **S** is the key's
  distance in cm from the start of its lane. The
  [kinds made from a parent](/concepts/Attributes.md#kinds-you-make-from-a-parent) add **Alpha**: where across the
  lane, 0 to 1.
- **The Selection panel** shows the selected key's fields. With a lane selected, it lists the lane's **Attributes**.

```{video} /img/attributes/attribute-mode-add-keys.mp4
:autoplay:
:loop:
:muted:
:playsinline:
```

## You want / you do

| You want | You do |
|---|---|
| Pick the kind to edit | Click it in the tree. Type in **Search attributes...** to filter |
| Put the kind on a lane | Select the lane, click the kind's pin. Or right-click the lane → **Create Attribute** |
| Put it on the center lane | Click the center line, then pin the kind |
| Put it on several lanes at once | {kbd}`Ctrl`+click the lanes, then click the pin |
| Add a key | Right-click the lane where you want it → **Add Key**. It starts with the value of the key before it |
| Move a key | Drag it along the lane, or type **S** in the overlay or **SOffset** in the **Selection** panel |
| Move a mesh or an actor across the lane | Drag the key sideways, or type **Alpha** |
| Edit a key's value | Select the key; edit its fields in the **Selection** panel |
| Delete a key | Select it, right-click → **Delete Key** |
| Take the kind off a lane | Click its pin again, or right-click → **Delete Attribute** |
| Open an attribute the lane already has | Double-click it in the lane's **Attributes** list in the **Selection** panel |
| Find a Blueprint kind's asset | Double-click it in the tree |

**Create Attribute** is offered only where the kind may go: a **Signal** never on the center lane, a **Cross
Section** only there. Each kind's page says where it goes.

```{important}
**Delete Key** does nothing on an attribute's last key. To remove the attribute, use **Delete Attribute**.
```

## The pin

The pin acts on all the selected lanes. A selected section counts as its center lane.

| The pin shows | The kind is on | Clicking it |
|---|---|---|
| A pin, the name in yellow | Every selected lane | Removes it from all of them |
| A dot | Some of them | Adds it where it is missing |
| Nothing until you hover | None of them | Adds it to every selected lane that may take it |

A new attribute starts with one key at the lane's start. Lanes that already carry the kind keep their keys.

## Drop an asset on a lane

Drag a [Mark Profile](/profiles/MarkProfile.md) or an [Attribute Profile](/profiles/AttributeProfile.md) from the
Content Browser onto a selected lane. It works in Section and Attribute modes. The kind is set on every selected lane
with one key at the start, replacing any keys it had there. The mode then switches to Attribute with that kind.

## See also

- [Attributes](/concepts/Attributes.md): what an attribute is, and every kind.
- [Section Mode](/editing/SectionMode.md): select lanes and sections.
- [Attribute Profile](/profiles/AttributeProfile.md): make a kind of your own.
