<!-- Generated from the MetaRoad MR Network specification by docs/tools/sync_mrn_spec.py. Do not edit by hand. -->

(mrn-3)=

# 3. Coordinates and units

- **World.** Metres; a right-handed frame with x to the east, y to the north, z up. The origin is the origin of the level
  the network was authored in.
- **Road.** A right-handed frame (s, t, h) that travels along a road's spline: s along it, t to the LEFT of the direction of
  increasing s, h up.
- Speeds are metres per second. Angles are radians, counter-clockwise seen from above, zero pointing east.
- **A length in centimetres**, as a reader holds one where this text compares lengths (sections {ref}`5.2 <mrn-5-2>`, {ref}`6.2 <mrn-6-2>`, {ref}`7 <mrn-7>`): the shortest
  digits that read back to the number's double, their point moved two places, then the nearest double -- no product rounded
  on the way. Every text of one double gives one value: `1.005`, `1.005e0` and `1.00500000000000000001` are 100.5 cm, and
  `0.10000000000000001` (the double of 0.1) is 10 cm. A reader that takes a JSON number as a double takes these centimetres
  from that double's shortest digits, never as the double times 100 (1.005 × 100 is 100.49999999999999).
- **The fields of a reflected type** (section {ref}`8 <mrn-8>`) are written as the application stores them, in its units. A type's description
  gives the unit of every field whose unit is known (`units`): `cm`, `cm2` (square centimetres), `m/s`, `s`, `deg`, `1/cm`. A
  field the description gives no unit for is a count, a ratio, a flag, or a number whose unit is not stated.
