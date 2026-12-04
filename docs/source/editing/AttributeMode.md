# Attribute Mode

```{note}
**Edit → Attribute** in the Meta Road mode, then select a road.
```

Attribute mode puts attributes on lanes and places their keys. What an attribute is, and every kind:
[Attributes](/concepts/Attributes.md).

```{figure} /img/attributes/attribute-mode-panel.png
:alt: Attribute mode: the attribute tree, Speed keys on a lane, and a selected key with its overlay

1 the attribute tree, 2 the pin column, 3 a key on the lane, 4 the key overlay, 5 the **Selection** panel.
```

## What you see

- **The attribute tree** in the mode panel lists every kind of attribute in the project; hover one for its
  description. Click a kind to edit it. For an [Attribute Profile](/profiles/AttributeProfile.md), **Type** names its
  parent.
- **The viewport** shows the keys of that kind on every lane that carries it. The selected lane is drawn bright.
- **The key overlay**, in the viewport's lower right corner while a key is selected, is titled after the kind, such as **Speed Key**. **S** is the key's
  distance in cm from the start of its lane. **Polygon** and the
  [profiles made from a parent](/concepts/Attributes.md#kinds-you-make-from-a-parent) add **Alpha**: where across the
  lane, 0 the inner edge, 1 the outer edge.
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
| Put it on the center lane, the line between the left and right lanes | Click that line, then pin the kind |
| Put it on several lanes at once | {kbd}`Ctrl`+click the lanes, then click the pin |
| Add a key | Right-click the lane where you want it → **Add Key**. It starts with the value of the key before it |
| Move a key | Drag it along the lane, or type **S** in the overlay or **SOffset** in the **Selection** panel |
| Move a mesh or an actor across the lane | Drag the key sideways, or type **Alpha** |
| Edit a key's value | Select the key; edit its fields in the **Selection** panel |
| Delete a key | Select it, right-click → **Delete Key** |
| Take the kind off a lane | Click its pin again, or right-click → **Delete Attribute** |
| Open an attribute the lane already has | Double-click it in the lane's **Attributes** list in the **Selection** panel |
| Find an Attribute Profile's asset | Double-click it in the tree |

**Create Attribute** is offered only where the kind may go; each kind's page says where.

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

Select lanes in Section or Attribute mode, then drag an asset from the Content Browser onto one of them. The mode
switches to Attribute with that kind.

| You drop | What changes |
|---|---|
| A [Mark Profile](/profiles/MarkProfile.md) or an [Attribute Profile](/profiles/AttributeProfile.md) | Every selected lane that may take the kind. Its keys of that kind are replaced by one key at the lane's start |
| A [Road Polygon Profile](/profiles/PolygonProfile.md) {{pro}} | Only the lane under the pointer. A new stamp lands where you release; the lane's other stamps stay |

## See also

- [Attributes](/concepts/Attributes.md): what an attribute is, and every kind.
- [Section Mode](/editing/SectionMode.md): select lanes and sections.
- [Attribute Profile](/profiles/AttributeProfile.md): make a kind of your own.
