# Explosion — user guide

This guide covers the Blender scene `Explosion.blend`. The Unity version has its own guide: [UNITY_GUIDE.md](UNITY_GUIDE.md).

## Opening the scene

1. Open `Explosion.blend` in Blender 5.2.
2. Switch the viewport to **Rendered**, or press **F12** to render the current frame. The impact is at frame 22 (0.15 s after the start frame 13).
3. Press **Play** to see the loop. The showcase timeline runs frames 1–360 at 60 fps and plays the explosion twice.

The viewport in Solid mode shows the smoke and fire as plain volumes. Use Rendered mode to judge the look.

## Scene layout

| Collection | Contents |
| --- | --- |
| `EXPLOSION` | The effect. Everything under it moves and scales with `EXP_Controller`. |
| `SHOWCASE` | Camera, dark grid floor, reflection probe and studio lights used for the video. |
| `VALIDATION` | A high-contrast test wall and floor with their own camera and light. It is excluded from the showcase render and is used to prove that the refraction really bends the background. |

The effect is split into one collection per element: `CORE`, `PRIMARY_FIRE`, `SECONDARY_FIRE`, `SMOKE`, `GROUND_SMOKE`, `RESIDUAL_SMOKE`, `DISTORTION` (shockwave, ground ripple and heat haze), `GROUND_SHOCKWAVE`, `EMBERS`, `ENERGY_FRAGMENTS`, `LIGHTING` and `ENERGY_ANTICIPATION`. Hide a collection to turn an element off for every render.

## Timing

| Phase | Seconds after the start frame | What happens |
| --- | --- | --- |
| Anticipation | 0.00–0.15 | Energy is drawn into the centre. A small seed glows. |
| Impact | 0.15–0.35 | A white-gold core flash, the refraction front and the ground shockwave leave the centre. Fast sparks fly out. |
| Expansion | 0.35–0.80 | The fireball grows in uneven lobes. Ground dust rolls outward. Slower sparks and flakes follow. |
| Transition | 0.80–1.50 | The fire cools from the outside in. Soot appears, and the fire hands over to smoke. |
| Residual | 1.50–2.50 | The smoke rises and thins. Embers drift and heat haze lingers. |
| Dissipation | 2.50–3.00 | The last smoke and embers fade out. |

The same numbers are in `Export/EXP_Timing.json` for use in other tools.

## Controller

Select **EXP_Controller** (in `EXPLOSION_CONTROLLER`). It is an empty at the ground point of the blast. Move, rotate or scale it to place the effect. All settings are custom properties under **Object Properties → Custom Properties**. Every property drives the node groups or materials directly; there is no script to run after a change.

### Playback

| Property | Default | Effect |
| --- | --- | --- |
| `seed` | 3 | Random seed for every emitter. |
| `overall_scale` | 1.0 | Uniform scale around the ground point. |
| `speed` | 1.0 | Playback speed of the whole effect. |
| `start_frame` | 13 | Frame where the effect starts. |
| `loop_period` | 3.0 | Restart the effect every N seconds. 0 plays it once. |
| `loop_seed_step` | 1 | Seed added on every loop, so each explosion looks different. Set it to 0 to repeat the same explosion. |

### Fire and smoke

| Property | Default | Effect |
| --- | --- | --- |
| `fire_intensity` | 1.0 | Size and heat of the core and both fire layers. |
| `emission` | 1.0 | Emission multiplier for the core, fire, embers, fragments and ground shockwave. |
| `fire_lifetime` | 1.0 | Lifetime multiplier for the fire layers. |
| `smoke_enable` | on | Shows the main, ground and residual smoke. |
| `smoke_density` | 1.0 | Density of the smoke volumes and of the soot in the cooling fire. |
| `smoke_amount` | 1.0 | Puff count multiplier for all smoke layers. |

### Shockwave, sparks and fragments

| Property | Default | Effect |
| --- | --- | --- |
| `shockwave_enable` | on | Shows the glowing ground shockwave. |
| `shockwave_scale` | 1.0 | Final radius of the ground shockwave. |
| `shockwave_intensity` | 1.0 | Brightness of the ground shockwave. |
| `embers_enable` | on | Shows the three ember tiers. |
| `ember_amount` | 1.0 | Ember count multiplier. |
| `ember_lifetime` | 1.0 | Ember lifetime multiplier. |
| `fragments_enable` | on | Shows the golden energy fragments. |
| `anticipation_enable` | on | Shows the energy gathering before the detonation. |

### Refraction and heat haze

| Property | Default | Effect |
| --- | --- | --- |
| `distortion_enable` | on | Refraction shockwave: the background bends as the blast front passes. |
| `distortion_strength` | 1.0 | Displacement of the refraction shockwave. |
| `distortion_width` | 1.0 | Thickness of the refracting band. |
| `distortion_scale` | 1.0 | Final radius of the refraction front. |
| `distortion_noise` | 1.0 | Irregularity of the refracting edge. |
| `distortion_falloff` | 1.0 | How fast the refraction weakens as it expands. |
| `heat_enable` | on | Heat haze around and above the flames. |
| `heat_strength` | 1.0 | Displacement of the heat haze. |
| `heat_scale` | 1.0 | Size of the haze ripples. Higher is finer. |
| `heat_noise` | 1.0 | Amount of fine turbulent detail in the haze. |
| `heat_duration` | 1.0 | How long the haze lingers after the fire. |

### Lights

| Property | Default | Effect |
| --- | --- | --- |
| `dynamic_lights_enable` | on | Uses the three animated point lights. |
| `light_intensity` | 1.0 | Multiplier for the animated lights. |

How the refraction is built, and why it only shows in a full render, is explained in [DISTORTION_GUIDE.md](DISTORTION_GUIDE.md).

### Colours

`core_color`, `gold_color`, `fire_color`, `outer_color`, `char_color`, `smoke_color`, `ground_smoke_color`, `ember_color` and `light_color` set the palette (`light_color` tints the animated lights). They are stored as linear RGB. Click the value to open the colour picker.

## Rendering

The showcase settings are 1080 × 1920, 60 fps, frames 1–360, EEVEE, colour management **Khronos PBR Neutral**. **Render → Render Animation** writes PNG frames to `Renders/` next to the .blend file.

- Rendering needs the compositor on: the refraction and the glow are applied there.
- The file has four view layers. `Beauty` is the image; the three `Distortion_*` layers only write displacement data and are cheap. Do not turn them off if you want refraction.
- A frame takes about 20–45 s on a GTX 1660 SUPER at 32 samples (`Render → Sampling`).

## Using the effect in another file

**File → Append** → `Explosion.blend` → `Collection` → `EXPLOSION`. Move `EXP_Controller` to where the explosion should be.

For the refraction you also need the view layers and the compositor. The simplest route is to build your shot inside `Explosion.blend` and append your own assets into it. Without the compositor the explosion still renders; only the bending of the background and the glow are missing.

## Troubleshooting

| Problem | Cause and fix |
| --- | --- |
| Smoke and fire are invisible. | Volumes only render in Rendered mode or a final render. Check that `smoke_enable` is on and the volumes lie within **Render → Volumes → Start/End**. |
| No refraction in the viewport. | Refraction is done in the compositor. Render with F12 or turn on the viewport compositor. |
| The effect is identical on every loop. | `loop_seed_step` is 0. Set it to 1 or more. |
| The render is very slow. | Lower **Render → Volumes → Resolution** (tile size) from 2 px to 4 px and the sample count. |
