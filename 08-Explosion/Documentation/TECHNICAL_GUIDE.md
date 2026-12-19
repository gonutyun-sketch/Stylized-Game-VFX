# Explosion — technical guide

How the Blender scene is built. Every object, node group, material, driver and render setting is created by `Source/build.py` (scene, materials, lights, compositor) and `Source/xfx.py` (Geometry Nodes), using the small node-building helper in `Source/dsl.py`. The scene contains no simulation cache and no external files: everything is evaluated from time on every frame.

## Time and the controller

`EXP_Controller` carries the custom properties. Two driven properties are derived from them:

- `ex_time` — seconds since `start_frame`, multiplied by `speed`, wrapped by `loop_period`.
- `ex_seed` — `seed` plus `loop_seed_step` for each completed loop.

Every Geometry Nodes modifier and every material reads these values through drivers, so scrubbing the timeline, rendering a single frame and rendering the sequence give the same result. The impact is at `ex_time = 0.15`.

## Puffs and the blob mesh

The fire and smoke are not fluid simulations. Each layer starts from **puff points**, emitted analytically by an `EXP Puffs <key>` node group: count, delay, launch direction, speed with drag, rise, radius growth, lifetime and shrink are closed-form functions of time and seed. A puff keeps its identity for its whole life, so motion is continuous and nothing is regenerated per frame.

`EXP Blob Mesh` merges the puffs of one layer into a single organic surface:

1. Each puff becomes an SDF sphere. The spheres are united and filleted (rounded where they meet).
2. A morphological closing (dilate then erode) bridges small gaps, so the layer reads as one mass instead of separate balls ("popcorn").
3. The surface is meshed and displaced by domain-warped noise at several scales. The noise drifts along a per-layer flow direction over time. Fire layers add upward tongues; smoke layers add billows.
4. The age of the nearest puff is transferred to the surface.

## Volumes

All fire and smoke layers render as **volumes**. The blob mesh is converted with *Mesh to Density Grid* and extra float grids are stored next to the density:

| Grid | Use |
| --- | --- |
| `density` | Soft-edged occupancy of the blob. |
| `age` | Normalised age of the nearest puff (0 at birth, 1 at death). Drives cooling, soot and fade-out. |
| `fire_glow` (smoke only) | How close and how hot the nearest fire puff is. Lights the smoke from inside. |

### Fire material (`EXP_FireVolume`)

Used by `EXP_Core`, `EXP_PrimaryFire` and `EXP_SecondaryFire`.

- Three octaves of noise, advected upward over time, carve the density, so the fire breaks into lanes and holes instead of a solid ball. The carving gets stronger with age.
- A **temperature** value combines heat (falls with age), depth inside the mass, noise and height. It feeds a colour ramp from white-gold through orange to deep red.
- Below a threshold the temperature turns into **soot**: the emission is removed and the density rises. This is the fire→soot→smoke transition.
- Emission is a power curve of temperature, so only the hottest parts glow strongly and the rest stays translucent.

### Smoke material (`EXP_Smoke`, `EXP_GroundSmoke`)

Principled Volume with the same carving method at larger scales, a forward-scattering anisotropy and the `fire_glow` grid as a warm emission term. Two sun lights, `Smoke_Key` and `Smoke_Rim`, are light-linked to the smoke and fire collections only (collection `Smoke_Light_Receivers`), so they model the clouds without lifting the dark floor. The `Studio_Rim` area light is linked the same way.

## Particles

| Object | Node group | Content |
| --- | --- | --- |
| `EXP_Embers` | `EXP Embers` | Three tiers: few fast streaks, many slower short sparks, and tumbling flakes. Ballistic motion with drag and gravity, computed in closed form. |
| `EXP_EnergyFragments` | `EXP Energy Fragments` | Short-lived golden shards. |
| `EXP_EnergyAnticipation` | `EXP Energy Anticipation` | Streaks drawn into the centre and a small flickering seed, 0–0.15 s. |
| `EXP_GroundShockwave` | `EXP Ground Shockwave` | A sharp leading ring and a fainter trailing ring on the floor, broken by noise. |

## Lights

`EXP_Light_Core`, `EXP_Light_Fire` and `EXP_Light_Ground` are point lights whose energy is driven by time. They light the floor and the smoke from the fire. Their energy scales with `light_intensity` and they switch off with `dynamic_lights_enable`; their colour is `light_color`.

## Refraction and heat haze

See [DISTORTION_GUIDE.md](DISTORTION_GUIDE.md).

## Render settings

| Setting | Value |
| --- | --- |
| Engine | EEVEE, ray tracing on |
| Resolution | 1080 × 1920, 60 fps |
| View transform | Khronos PBR Neutral |
| Volumes | tile size 2 px, 96 samples, volumetric shadows on, start 5 m, end 24 m |
| Shadows | 2 rays, 8 steps |
| Film | transparent; the compositor adds the studio background colour |
| Compositor | background, refraction (three displacements with a slight prism split), fog glow |

## Rebuilding the scene

The .blend file is the reference. To rebuild it from the scripts:

```
blender -b --factory-startup -P Source/build.py -- Explosion.blend
```

Run the command from the project folder. The scripts need Blender 5.2 and nothing else.

## Game exports

`Source/export_assets.py` renders the flipbooks and writes the game meshes; `Source/make_textures.py` assembles the 8 × 8 atlases and generates the distortion and mask textures. See [COMPATIBILITY.md](COMPATIBILITY.md) for the formats and [UNITY_GUIDE.md](UNITY_GUIDE.md) for the Unity version.
