# Lightning Strike — User Guide

This guide covers opening the scene, adjusting the effect and reusing it in other Blender files. For the internals see [TECHNICAL_GUIDE.md](TECHNICAL_GUIDE.md). For game engines see [COMPATIBILITY.md](COMPATIBILITY.md).

## 1. Open and play

1. Open `LightningStrike.blend` in Blender 5.2.
2. Set the 3D viewport to **Rendered** shading. The camera view is the showcase framing.
3. Press Play. The first strike starts at frame 13 and hits the ground at frame 49. A second strike with a different seed starts at frame 193.

![Blender with the strike in the rendered viewport](images/ui_viewport.png)

## 2. Scene layout

| Collection | Contents |
| --- | --- |
| `LIGHTNING_STRIKE` | The effect. Its sub-collections are CONTROLLER, PRIMARY_LIGHTNING, SECONDARY_BRANCHES, MICRO_ARCS, IMPACT_CORE, GROUND_DISCHARGE, SHOCKWAVE, SPARKS, RESIDUAL_ENERGY and OPTIONAL_LIGHTS. |
| `SHOWCASE` | Presentation only: FLOOR, GRID, CAMERA, STUDIO_LIGHTS and REFLECTION_SETUP. TEST_OBJECTS holds grey blocks for checking light spill. It is excluded from the view layer and hidden from renders; enable it in the Outliner to use it. |

Every effect object is parented to **LS_Controller**. LS_Controller sits at the impact point. Move, rotate or scale it to place the whole effect.

## 3. Controller properties

Select LS_Controller and open **Object Properties → Custom Properties**.

![Controller custom properties](images/ui_controller.png)

### Shape

| Property | Default | Range | Effect |
| --- | --- | --- | --- |
| `seed` | 7 | 0–9999 | Bolt path, branches, arcs, ground arms and sparks |
| `bolt_height` | 7.0 | 0.5–60 | Height of the strike origin above the impact point, in metres |
| `bolt_width` | 1.0 | 0.1–5 | Thickness of every energy current |
| `effect_scale` | 1.0 | 0.05–20 | Uniform scale of the whole effect |
| `impact_radius` | 1.6 | 0.1–20 | Reach of the ground discharge, shockwave and impact, in metres |
| `jag` | 0.10 | 0–0.4 | Zig-zag strength of the main channel |

### Branches and arcs

| Property | Default | Range | Effect |
| --- | --- | --- | --- |
| `branch_count` | 10 | 0–64 | Primary branches along the channel |
| `branch_length` | 1.0 | 0–3 | Length of the branches |
| `branch_intensity` | 1.0 | 0–4 | Brightness of all branches |
| `micro_branches` | 2.5 | 0–8 | Secondary branches per primary branch (micro-branches follow) |
| `arc_density` | 1.0 | 0–4 | Micro arcs along the channel and at the sky origin |

### Timing

| Property | Default | Range | Effect |
| --- | --- | --- | --- |
| `start_frame` | 13 | — | Frame where the strike starts |
| `speed` | 1.0 | 0.1–5 | Playback speed of the whole effect |
| `duration` | 0.9 | 0.1–5 | Length of the dissipation phase, in seconds at speed 1 |
| `loop_period` | 3.0 | 0–60 | Restart every N seconds. Set 0 to play once |
| `loop_seed_step` | 1 | 0–100 | Seed added on every loop, so repeats look different |

The effect clock is the read-only property `ls_time`. It is computed by a driver from the frame, `start_frame`, `speed` and the scene frame rate. At speed 1 the phases are:

| Effect time (s) | Phase |
| --- | --- |
| 0.00–0.40 | Sky charge: crackle at the origin, small precharge streamers on the ground |
| 0.40–0.60 | The bolt forms from the top down. Branches appear as the leader passes, and energy gathers at the bottom |
| 0.59–0.65 | Contact: the main peak and the impact burst |
| 0.60–0.80 | The ground discharge spreads. The shockwave starts slightly later at 0.62 |
| 0.62–0.98 | The shockwave expands, tears and fades. Sparks fly, and secondary sparks rise from the ground currents |
| 1.22–1.30 | A weaker restrike and small secondary burst |
| 1.30–2.45 | Residual currents break and retreat, and the channel breaks up. Everything after 1.6 s is stretched or shortened by `duration` (0.9 keeps the default timing) |

### Impact

| Property | Default | Range | Effect |
| --- | --- | --- | --- |
| `spark_count` | 1.0 | 0–5 | Number of sparks in all three tiers |
| `spark_speed` | 1.0 | 0–4 | Launch speed of the sparks |
| `shockwave_strength` | 1.0 | 0–4 | Brightness and reach of the shockwave |
| `shockwave_enable` | on | — | Shows or hides the shockwave |
| `ground_discharge_enable` | on | — | Shows or hides the ground lightning and upward discharges |

### Light and colour

| Property | Default | Effect |
| --- | --- | --- |
| `emission` | 1.0 | Global brightness of the effect (0–10) |
| `dynamic_lights_enable` | on | Turns the eight animated lights on or off |
| `light_intensity` | 1.0 | Multiplier for the animated lights (0–10) |
| `core_color` | #EAFBFF | Hottest centre line |
| `inner_color` | #46E6FF | Cyan inner glow |
| `outer_color` | #2266FF | Electric-blue outer haze |
| `accent_color` | #8C52FF | Violet for weak currents and residue |
| `residue_color` | #0B1D5C | Coolest residue |

The colours feed both the materials and the light colours.

### Cost

| Property | Default | Effect |
| --- | --- | --- |
| `profile_resolution` | 6 | Sides of every core tube (3–16) |
| `glow_shells` | 2 | Camera-facing glow layers per current (0–2) |

## 4. Presets

The text block **LS_Presets.py** holds two presets:

- **SHOWCASE**: the settings used for the renders.
- **GAME_FRIENDLY**: fewer branches (6), micro-branches (1.0), arcs (0.5) and sparks (0.35), four-sided tubes, one glow layer and 60 % light intensity.

To apply one:

1. Open it in the Text Editor.
2. Set `PRESET = 'GAME_FRIENDLY'` or `'SHOWCASE'`.
3. Press **Run Script**.

Measured at frame 56, GAME_FRIENDLY reduces the effect from about 47,000 to about 26,000 vertices.

## 5. Reuse in another file

1. In your file, choose **File → Append**, open `LightningStrike.blend`, then `Collection`, and select `LIGHTNING_STRIKE`.
2. Move LS_Controller to the impact point. Set `start_frame` to the frame where the strike should begin.
3. Set `loop_period` to 0 for a single strike.

The drivers read the frame rate of the current scene, so the timing in seconds stays the same at 24, 30 or 60 fps. The floor, grid, camera, reflection probe and render settings live in `SHOWCASE` and are not appended. For floor reflections in your own scene, enable **Ray Tracing** in the EEVEE render settings and use a glossy floor. The showcase uses a roughness of 0.05–0.09.

## 6. Sound effects

The `Audio` folder has three WAV files: 48 kHz, 16-bit, stereo.

| File | Length | Use |
| --- | --- | --- |
| `LightningStrike_OneShot_A.wav` | 4.0 s | One strike, thunder from the seed 7 bolt |
| `LightningStrike_OneShot_B.wav` | 4.0 s | One strike, thunder from the seed 8 bolt. Alternate A and B for variety |
| `LightningStrike_Showcase_Loop_6s.wav` | 6.0 s | Soundtrack of the 360-frame showcase. It starts at frame 1 and loops without a gap |

The one-shots start at effect time 0, the controller's `start_frame`. They play in this order:

| Time | Sound |
| --- | --- |
| 0.0–0.6 s | Distant cloud rumble, hiss and accelerating crackle |
| 0.598 s | The main impact: the crack, then thunder |
| 0.6–1.3 s | Ground discharge, shockwave and sparks |
| 1.236 s | The restrike |
| to about 3.4 s | Fading thunder and residual crackle. The file fades to silence at 4.0 s |

To play a one-shot only at the moment of impact, start it about 0.55 s into the file. This skips most of the build-up. The stereo image matches the showcase camera; for 3D positional audio, convert the file to mono in your engine. If `speed` changes the effect timing, the sound does not follow it.

## 7. Rendering tips

- The look was tuned for the **Khronos PBR Neutral** view transform at exposure −0.3. Other view transforms change the colour hierarchy. AgX in particular turns the bright cyan layers whiter.
- The compositor adds a restrained Fog Glow. The effect also reads clearly with glare turned off: disable **Compositing** under Output Properties → Post Processing.
- If the floor reflection looks smeared, keep the EEVEE ray-tracing thickness low (the scene uses 0.4). The effect objects are excluded from light probes on purpose. A probe would turn small sparks into soft blobs.
- Dynamic lights cast shadows. In scenes with many other lights, raise **Shadows → Pool Size** if Blender reports a full shadow buffer.
