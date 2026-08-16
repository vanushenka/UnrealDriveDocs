# Curb Profile

A **Curb Profile** (`URoadCurbProfile`) defines the **curb cross-section** — its shape, width, and material. You set it
once as an asset, reference it from any [Road Zone](/concepts/RoadZones.md#curb-any-surface), and the curb is generated
along that surface's edge during [baking](/baking/BakeStaticMesh.md).

![A Curb Profile asset](/img/set-curb-profile.png)

Create one from the Content Browser (**right-click → Meta Road → Curb Profile**) and edit it in the standard **Details**
panel — it has no dedicated editor.

## Properties

| Property | Default | Description |
|----------|---------|-------------|
| `CurbCurve` | — | The curb's **cross-section silhouette**, as a float curve. Its input (X) runs across the curb — `X = 0` at the **back wall**, increasing toward the road up to `Width` — and its value (Y) is the **height** at that point. Needs **at least two keys**, or no curb is generated. |
| `Width` | 15 | Curb width [cm] — the lateral extent the `CurbCurve` X axis is mapped onto. |
| `DefaultMaterial` | — | Material applied to the generated curb. A Road Zone can override it per surface. |

The `CurbCurve` is where the curb's shape lives — edit it in the curve editor in the Details panel. It starts at
`X = 0` — the **back wall**, at full height — and moving toward the road traces the curb's flat top and face, then
**ends sharply at `Y = 0`** where it meets the road.

The curve's **highest point sits at the host surface**, and everything below it hangs down from there — which is why
the same profile reads as a kerb on a sidewalk and as a slab edge on a driving lane.

```{image} /img/curb-cross-section.svg
:align: center
:width: 440px
:alt: The CurbCurve maps lateral position to height. X = 0 is the sidewalk-side back wall at full height; moving toward the road the silhouette drops down the curb face and ends sharply at Y = 0.
```

![The Curb Profile properties, including the CurbCurve editor](/img/curb-profile-props.png)

## How it's used

- A **Road Zone** references a Curb Profile and ticks the edges to build; the curb is generated along those edges at
  [baking](/baking/BakeStaticMesh.md). Sidewalks do it by default, other zones on request.
- The profile's `DefaultMaterial` is used unless the zone **overrides the curb material** (`Override Curb Material`).

## See also

- [Profiles](/profiles/Profiles.md) — all Meta Road profile assets.
- [Road Zones and Zone Types](/concepts/RoadZones.md#curb-any-surface) — where a Curb Profile is referenced.
- [Baking](/baking/BakeStaticMesh.md) — where the curb is generated.
