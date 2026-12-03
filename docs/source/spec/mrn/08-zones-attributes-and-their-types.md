<!-- Generated from the MetaRoad MR Network specification by docs/tools/sync_mrn_spec.py. Do not edit by hand. -->

(mrn-8)=

# 8. Zones, attributes and their types

A **zone** says what a lane is — a driving lane, a sidewalk, a shoulder — and how its edges are built (curbs). An
**attribute** is a value that changes along a lane: a speed limit, a marking, a signal. Both are values of types an
application defines; a document describes every type it uses in `types`, so that a reader that does not know a type can still
list its values.

```
"types": { "<Name>": { "kind"?: "component", "struct"?: name, "interpolation"?: "step" | "interpolated",
                       "fields": { field: type, … }, "units"?: { field: unit, … }, "extensions"? } }
zone        { "type": "<Name>", "zoneType": name, field: value, …, "extensions"? }
attributes  { "<Name>": { "keys": [ { "s", "value"?: { field: value, … } }, … ] } }
```

- **A type** has a name, one per type, and describes its value struct: `struct` (its name in the application), `interpolation`
  for an attribute type (`step`: a key's value holds until the next key; `interpolated`: values blend between keys), `fields`
  (every field the format writes, by name, with its type word, in the order the application declares them) and `units` (section
  3, in the same order). `kind` is `component` for a component's type (section {ref}`4.1 <mrn-4-1>`). A field's name is the model's in
  lowerCamelCase; a flag loses its `b` (`bInsideCurb` → `insideCurb`) unless another field of the same struct has that name
  (`bOverridePriority` beside `overridePriority`). A nested plain struct's units are given as `<field>.<its field>`.
- **Type words**: `bool`, `int`, `float`, `double`, `string`, `name`, `text`, `enum:<Enum>`, a struct's name (a vector, a
  rotator, a colour are arrays of numbers in their components' order), `array<…>`, `set<…>`, `map<K, V>`; `object:<Class>`,
  `softObject:<Class>`, `class:<Class>`, `softClass:<Class>` are references to an application's assets; `road` and `component`
  are references to objects of the network, written `{ "road": id }` and `{ "component": id }` (section {ref}`4.1 <mrn-4-1>`).
- **A value** is an object of the fields that differ from the type's defaults, in the order its type's `fields` lists them, in
  the units they are stored in; an enum's value is its word (the enumerator in lowerCamelCase, an old-style prefix such as
  `RCIM_` dropped); a set is sorted by the text of its elements; a map with word keys is an object, any other an array of
  `[key, value]`, its entries sorted by the text of their keys; a value of a struct that is itself typed (an instanced struct) is
  `{ "type": "<Name>", … }`, its type described in `types`, its fields in that type's order. **References to an application's
  assets are not fields**: they are written, by path, in the `extensions` of the object that holds the value.
- **A declared `type` field.** Where an attribute name or a field type already gives a value its type, a field named
  `type` declared by that type is ordinary data, not another type selector. The instanced form above applies where
  `type` is not such an ordinary field. A polymorphic value requiring both meanings in the same member has no
  unambiguous representation in this version.
- **Units in lists and inline objects.** The units of the fields of a list's elements are given as `<field>[].<its field>`
  (`phases[].duration`), and those of an object a value holds inline — a component's per-point data — as `<field>.<its field>`
  (`magneticMetadata.points[].chevronSize`).
- **A zone** names its type in `type` and its zone type (`Driving`, `Sidewalk`, …) in `zoneType`; both are written whatever their
  value.
- **An attribute's name** is its type's name, and a lane holds at most one attribute of a type. Keys are in ascending `s`; a key
  without `value` holds the type's defaults; a key whose value is of another struct of the type says `{ "type": … }`.
