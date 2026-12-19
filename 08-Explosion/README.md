# Explosion

[Blender scene](Explosion.blend?raw=true) · [Unity package](Unity/Explosion_URP.unitypackage?raw=true) · [Game files](Export/) · [Sound effects](Audio/) · [User guide](Documentation/USER_GUIDE.md) · [Unity guide](Documentation/UNITY_GUIDE.md) · [Asset license](LICENSE.md)

## Overview

A stylized, cinematic explosion for games. Energy gathers for a split second, then a white-gold core flash bursts into a lobed fireball. A refraction front bends the world as it passes, a glowing shockwave runs over the ground and sparks fly out in several tiers. The fire cools from the outside in, turns to soot and hands over to a rising smoke cloud, while embers drift and heat haze lingers. The whole effect lasts 3 seconds.

The Blender scene is fully procedural and controlled from one object. A standalone Unity (URP) prefab built from the same renders is included and was measured at 1080p.

## Preview

<img src="Preview.jpg" width="360" alt="Orange fireball with sparks over a dark grid floor">

![Six moments: anticipation, impact, expansion, transition, residual smoke and dissipation](Documentation/images/key_moments.jpg)

The images are EEVEE renders of the included scene at 1080 × 1920, 60 fps.

## Features

- **Fire as a volume.** The core and both fire layers are emissive volumes, not surfaces. Noise carves them into lanes and holes, so the fireball is translucent and never reads as a solid ball. A temperature field drives the colour from white-gold through orange to deep red.
- **Fire to smoke.** As the fire ages it turns into soot inside the same volume, then hands over to the smoke layers. There is no hard switch between fire and smoke.
- **Smoke.** Main, ground and residual smoke are separate volumes built from merged puffs, so the cloud reads as one billowing mass instead of separate balls. The nearby fire lights it from inside.
- **Refraction shockwave.** The background, the floor grid and the reflections are really displaced by an expanding lens band in the compositor. Nothing is painted on top: the ring you see is the bent background. A ground ripple and a heat haze use the same method. See the [distortion guide](Documentation/DISTORTION_GUIDE.md).
- **Ground shockwave.** A sharp, broken ring of light on the floor with a fainter ring behind it.
- **Sparks.** Fast long streaks, slower short sparks and tumbling flakes, with drag and gravity, plus golden energy fragments and rising residual embers.
- **Anticipation.** Thin streaks drawn into the centre and a flickering seed of light before the detonation.
- **Lights.** Three point lights at the core, the fire and the ground are driven by the effect's timing and light the floor and smoke.
- **Timing.** Anticipation 0–0.15 s, impact 0.15–0.35 s, expansion 0.35–0.8 s, transition 0.8–1.5 s, residual 1.5–2.5 s, dissipation 2.5–3.0 s. Every element is a function of time: any frame renders on its own, with no simulation cache.
- **Sound effects.** Two one-shots and the showcase track as WAV files, synthesised from noise by the included script. No samples or recordings are used.

## Requirements

- Blender 5.2 (tested with 5.2.2 LTS on Windows 10). Older versions have not been tested; the scene relies on Blender 5.x volume grids in Geometry Nodes.
- EEVEE. A GPU that runs EEVEE is needed; a showcase frame takes 20–45 s on a GTX 1660 SUPER.
- For Unity: Unity 6 with URP (tested with 6000.6.6f1 and URP 17.6).

## Quick Start

1. Open `Explosion.blend` and press **F12**. The impact is at frame 22.
2. Select **EXP_Controller**. Change the values under **Object Properties → Custom Properties**.
3. Render with **Render → Render Animation**. The showcase settings are 1080 × 1920, 60 fps, frames 1–360. Keep the compositor on; it applies the refraction.

To use the effect in another file, see the [user guide](Documentation/USER_GUIDE.md#using-the-effect-in-another-file).

## Customization

All parameters are custom properties on EXP_Controller:

| Group | Properties |
| --- | --- |
| Playback | `seed`, `overall_scale`, `speed`, `start_frame`, `loop_period`, `loop_seed_step` |
| Fire and smoke | `fire_intensity`, `emission`, `fire_lifetime`, `smoke_enable`, `smoke_density`, `smoke_amount` |
| Shockwave and sparks | `shockwave_enable`, `shockwave_scale`, `shockwave_intensity`, `embers_enable`, `ember_amount`, `ember_lifetime`, `fragments_enable`, `anticipation_enable` |
| Refraction | `distortion_enable`, `distortion_strength`, `distortion_width`, `distortion_scale`, `distortion_noise`, `distortion_falloff` |
| Heat haze | `heat_enable`, `heat_strength`, `heat_scale`, `heat_noise`, `heat_duration` |
| Lights | `dynamic_lights_enable`, `light_intensity` |
| Colours | `core_color`, `gold_color`, `fire_color`, `outer_color`, `char_color`, `smoke_color`, `ground_smoke_color`, `ember_color`, `light_color` |

The [user guide](Documentation/USER_GUIDE.md) explains every property. The [technical guide](Documentation/TECHNICAL_GUIDE.md) describes the node groups, materials and render settings.

## Game Engines

### Unity

`Unity/Explosion_URP.unitypackage` contains a standalone prefab with a controller component, pooling, quality levels, a demo scene and a performance scene. The fireball and smoke are 64-frame flipbooks rendered from the Blender volumes; sparks, refraction, the ground shockwave and the light run in Unity.

Measured in a standalone Direct3D 12 player at 1920 × 1080 on a GTX 1660 SUPER, V-Sync off:

| Overlapping explosions | Average GPU time | Average frame time |
| --- | --- | --- |
| 1 | 0.25 ms | 0.60 ms |
| 4 | 0.47 ms | 0.71 ms |
| 8 | 0.77 ms | 1.02 ms |

That is far inside the 16.7 ms budget of 60 fps. See the [Unity guide](Documentation/UNITY_GUIDE.md) and [VALIDATION.md](Documentation/VALIDATION.md).

### Other engines

`Export/` holds engine-neutral files: the two 8 × 8 PNG flipbooks with their framing data, distortion and mask textures, FBX and GLB meshes for the shockwave dome, ground ring and particles, and a timing file. They have **not** been tested in Unreal Engine, Godot or other engines. See [COMPATIBILITY.md](Documentation/COMPATIBILITY.md).

## License

- `Explosion.blend`, the game files, the Unity sample, the sound effects, preview images and documentation are covered by the **Explosion Asset License v1.0**. It permits commercial use with attribution.
- The Python scripts in `Source/` are GPL-3.0-or-later.

See [LICENSE.md](LICENSE.md) and [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

## Credits

Explosion — Dotmoss. Developed with AI assistance.
