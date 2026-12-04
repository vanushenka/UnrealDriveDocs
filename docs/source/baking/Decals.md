# Decals

The **Decals** layer is a thin copy of the road surface lifted above it, painted with the **Decal Material** of each
surface's zone type: ruts, tire tracks, wear. It is its own mesh; the surface stays as it is.

![A junction with the decal layer on: tire tracks follow each lane and cross where the roads cross](/img/bake/decals-junction.png)

The settings are the **Decals** section of the actor's
[build settings](/baking/Triangulation.md#where-to-find-these-settings).

```{note}
Decals are not [Overlays](/baking/Overlays.md). Decals copy the road surface; overlays build shapes you drew, such as
crosswalks. Both can be on.
```

## Materials

A zone type builds decals only where a decal material is named for it:

- **Decal Material** of the zone type, in **Project Settings → Plugins → MetaRoad → Road Zone Types**; or
- **Override Materials** → **Decal Material** in this actor's **Triangulation** section. It also turns decals on for a
  type that has none.

```{important}
**Override Decal** on a lane's road zone is not used by the build. Override a decal per actor, as above.
```

## Decal

| Property | Default | What it does |
|---|---|---|
| `Build` | on | Off builds no decal mesh |
| `Include Junction Interior` | off | Also covers a junction's middle, with the decal of the zone type set by **Island Zone Type** (**Drive Surface** section; **Undirected** by default) |
| `Decal Offset` | 3 cm | Height above the road. Too much and it floats |
| `Collision` | **NoCollision** | The decal mesh's collision profile |

## Overlap Budget

Where lanes merge, fork and cross, several decals cover the same ground, each drawn in full. The budget caps that.

| Property | Default | What it does |
|---|---|---|
| `Limit Overlapping Decals` | on | Drop decals where too many cover the ground, lowest **Decal Priority** first |
| `Max Overlapping Decals` | 2 | Decals one triangle may carry, 1 to 10 |
| `Decal Cut Fade Radius` | 300 cm | How far a cut decal fades out |
| `Restore Short Cuts` / `Min Cut Length` | on / 1500 cm | Give back cuts shorter than this: a short hole in a rut looks like a defect |
| `Keep Tails At Joints` / `Tail Length` | on / 2000 cm | At a cap of 1: one rut leaves every joint in every direction, this far |
| `Whole Width Only` | on | At a cap of 1: draw a lane only where it has nearly its whole width |

**Decal Priority** is a lane's value, 0 to 1, default 0.5, in the **Selection** panel of
[Section Mode](/editing/SectionMode.md).

```{tip}
The build logs a `decal overlap` line per actor: how many decals cover each triangle, and what a cap of 2 or 3 would
save. Read it before changing the cap.
```

## Rut Identity

| Property | Default | What it does |
|---|---|---|
| `Rut Coincidence By Track Width` / `Rut Track Width` | on / 50 cm | Ruts closer than one wheel track are one rut |
| `Rut Coincidence By Angle` / `Rut Crossing Angle` | on / 20° | Lanes crossing at more than this are two ruts |

## Vertex Color

Two decals over one spot look darker than one. The layer writes each decal's share into a vertex-color channel: 1 alone,
1/N where N ruts coincide, 0 where the budget cut it. Use `Opacity × VertexColor.R` in the material, and stacked copies
come back to one decal's strength.

| Property | Default | What it does |
|---|---|---|
| `Compute Overlap Vertex Color` | on | Write the share |
| `Overlap Vertex Color Component` | **Red** | The channel; red matches the surface's [rut mask](/baking/Texturing.md#vertex-color) |
| `Overlap Vertex Color Default` / `At Seam` | 1 / 0 | The share alone and fully shared |
| `Kinship At Ends` / `End Kinship Radius` | on / 300 cm | Near a decal's end, share only with decals meeting it there |
| `Dim On Lane Width` + `Overlap Lane Width Min` / `Max` / `Falloff` | on, 300 / 450 / 150 cm | Fade the decal on lanes outside the width its texture was made for |

The **Diagnostics** switches stay on; switch one off only to find which rule darkens a patch.

## See also

- [Road Zones and Zone Types](/concepts/RoadZones.md)
- [Overlays and Surface Mode](/baking/Overlays.md)
- [Texturing](/baking/Texturing.md#vertex-color)
- [Triangulation](/baking/Triangulation.md)
