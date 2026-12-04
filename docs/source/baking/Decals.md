# Decals

The **Decals** layer is a thin copy of the road surface, lifted just above it. It carries ruts, tire tracks and wear,
painted with each zone type's **Decal Material**. It is a mesh of its own: the road surface does not change.

![The same junction side by side: on the left the decal layer off, plain asphalt; on the right on, tire tracks follow each lane and cross where the roads cross](/img/bake/decals-junction.png)

The settings are the **Decals** section of the actor's
[build settings](/baking/Triangulation.md#where-to-find-these-settings).

Decals are not overlays: [Overlays and Surface Mode](/baking/Overlays.md).

## Materials

A zone type builds decals only if a decal material is set for it:

- its **Decal Material**, in **Project Settings → Plugins → MetaRoad → Road Zone Types**; or
- **Override Materials** → **Decal Material** in this actor's **Triangulation** section. This also turns decals on for a
  type that has none.

```{important}
**Override Decal** on a lane's road zone has no effect. Override a decal per actor, as above.
```

## Decal

| Property | Default | What it does |
|---|---|---|
| **Build** | on | Off builds no decal mesh |
| **Include Junction Interior** | off | Also puts decals on a junction's inside, with the decal of the zone type in **Island Zone Type** (**Drive Surface** section, default **Undirected**) |
| **Decal Offset** | 3 cm | Height above the road. Too high floats |
| **Collision** | **NoCollision** | The decal mesh's collision profile |

## Overlap Budget

Where lanes merge, fork or cross, several decals pile up and the ground looks too dark. The budget limits how many are
drawn.

| Property | Default | What it does |
|---|---|---|
| **Limit Overlapping Decals** | on | Remove decals where more than **Max Overlapping Decals** cover one triangle, lowest **Decal Priority** first |
| **Max Overlapping Decals** | 2 | Decals one triangle may carry, 1 to 10 |
| **Decal Cut Fade Radius** | 300 cm | How far a cut decal fades out |
| **Restore Short Cuts** / **Min Cut Length** | on / 1500 cm | Fill in gaps shorter than this: a short gap in a rut looks like a defect |
| **Keep Tails At Joints** / **Tail Length** | on / 2000 cm | With a maximum of 1: one rut continues out of each joint in every direction, this far |
| **Whole Width Only** | on | With a maximum of 1: draw a lane only where it has nearly its whole width |
| **Decal Priority**, a lane's, in the **Selection** panel of [Section Mode](/editing/SectionMode.md) | 0.5 | 0 to 1. Higher stays when decals are removed |

```{tip}
The build log has a `decal overlap` line per actor: how many decals cover each triangle, and what a maximum of 2 or 3
would save. Read it before changing the maximum.
```

## Which ruts count as one

| Property | Default | What it does |
|---|---|---|
| **Rut Coincidence By Track Width** / **Rut Track Width** | on / 50 cm | Ruts closer than one wheel track count as one |
| **Rut Coincidence By Angle** / **Rut Crossing Angle** | on / 20° | Lanes crossing at more than this angle make two ruts |

## Vertex Color

Two decals over one spot look darker than one. The layer writes each decal's share into a vertex-color channel: 1
alone, 1/N where N ruts meet, 0 where the budget removed it. In the decal material, multiply opacity by
`VertexColor.R`: stacked decals then show at the strength of one.

| Property | Default | What it does |
|---|---|---|
| **Compute Overlap Vertex Color** | on | Write the share |
| **Overlap Vertex Color Component** | **Red** | The channel; red matches the surface's [rut mask](/baking/Texturing.md#vertex-color) |
| **Overlap Vertex Color Default** / **At Seam** | 1 / 0 | The share alone and fully shared |
| **Kinship At Ends** / **End Kinship Radius** | on / 300 cm | Near a decal's end, share only with decals meeting it there |
| **Dim On Lane Width** + **Overlap Lane Width Min** / **Max** / **Falloff** | on, 300 / 450 / 150 cm | Fade the decal on lanes outside the width its texture was made for |

The **Diagnostics** switches stay on; switch one off only to find which rule darkens a patch.

## See also

- [Road Zones and Zone Types](/concepts/RoadZones.md)
- [Overlays and Surface Mode](/baking/Overlays.md)
- [Texturing](/baking/Texturing.md#vertex-color)
- [Triangulation](/baking/Triangulation.md)
