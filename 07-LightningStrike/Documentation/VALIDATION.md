# Lightning Strike — Validation

All checks were run on Windows 10 with Blender 5.2.2 LTS, an NVIDIA GTX 1660 SUPER (6 GB), an Intel i5-9400F and 16 GB of RAM. Anything not listed here was not tested.

## Scene and controller

| Check | Result |
| --- | --- |
| Build from an empty factory file with `Source/build.py` | Completes without errors. Every driver expression is a simple expression, so the drivers run without Python auto-execution. |
| Evaluation over the timeline | All nine effect objects evaluate on every sampled frame. Envelopes and light energies rise and fall as designed. Every light is at 0 W after the effect ends. The loop restarts at frame 193 with seed 8. |
| Toggles | `shockwave_enable` and `ground_discharge_enable` off: the shockwave and ground discharge produce no geometry. `dynamic_lights_enable` off: all eight lights at 0 W. |
| Shape parameters | `seed` 21, `impact_radius` 2.4 and `bolt_height` 9: the bolt grows to 9.03 m. The ground discharge widens from 4.3 × 4.5 m to 5.7 × 7.2 m. The ground lights move to the new arm positions. |
| GAME_FRIENDLY preset | At frame 56 the effect drops from 47,449 to 25,825 vertices. |
| Append into another file | `LIGHTNING_STRIKE` appended into a new 30 fps scene with the controller moved to (5, 3, 0). The effect time follows the 30 fps clock (frame 31 → 0.6 s), the geometry follows the controller, the lights animate and no driver reports an error. |

## Look

| Check | Result |
| --- | --- |
| Glare off | The bolt body was reviewed at full resolution with the compositor disabled. The core, glow and haze separate clearly, and no layer has a hard outline. |
| Colour at the peak | With Khronos PBR Neutral the impact frame keeps a thin white core, a cyan inner glow and a blue outer layer. AgX was compared and bleached the layers towards white. |
| Reflections | Floor roughness 0.02 / 0.07 / 0.10 / 0.17 and ray-trace thickness 0.3 / 1 / 2 / 3 / 20 were compared. Roughness 0.05–0.09 with thickness 0.4 keeps the bolt's zig-zag readable. Thicker traces smear it vertically. |
| Light-probe artefacts | Soft blobs on the floor came from the sphere probe capturing sparks. They disappeared after excluding the effect objects from probes. |
| A / B / C at the impact (frame 49) | See below. |

![A: no reflections, no lights · B: reflections only · C: full](images/abc_impact.jpg)

## Renders

| Item | Result |
| --- | --- |
| Showcase sequence | 360 frames at 1080 × 1920, EEVEE, 48 samples. Rendered in 37.4 minutes (6.2 s per frame on average; the heaviest frames, after the impact, took about 13 s). |
| Continuity | The 540 × 960 preview and the final frames were reviewed as contact sheets across both strikes. There are no per-frame pops, no full-screen flashes and no white-out. |

## Game files

| Check | Result |
| --- | --- |
| GLB re-import (Blender 5.2.2) | 5 objects. Vertex counts and dimensions match the export. A colour attribute is present and the material LS_Energy is assigned. |
| FBX re-import (Blender 5.2.2) | 5 objects with the same vertex counts and dimensions, and a `Col` colour attribute. |
| Flipbooks | 2048 × 2048 RGBA. 32 and 64 frames. The alpha on every cell border is at most 1/255, so no content is cut at the cell edges. |
| Engines | **Not tested** in Unity, Unreal Engine, Godot or any other engine. No performance figures are claimed. |

## Sound effects

| Check | Result |
| --- | --- |
| Source | All sound is synthesised by `Source/sound_synth.py` from noise and impulses. No samples or recordings are used. Running the published scripts on the published `.blend` reproduces the three WAV files byte for byte. |
| Timing | The impact crack starts at 0.598 s effect time. In the showcase soundtrack this is 0.798 s and 3.798 s, matching frames 49 and 229. Muxed into the showcase video, the decoded audio lines up with the WAV with a 0 ms offset. |
| Levels | Showcase −16.3 LUFS, One-shot A −16.3 LUFS, One-shot B −16.0 LUFS. True peak −1.2 dBTP on all three. |
| Tails | The one-shots fall below −60 dB by 3.4 s and fade to silence at 4.0 s. The showcase soundtrack begins with the tail of an identical previous strike, so it loops seamlessly. |
| Listening | The showcase soundtrack was reviewed by ear with the video and approved. The one-shots use the same synthesis and were checked with spectrograms only. |
| Engines | Not tested in any game engine. |

## Privacy

Every published file was checked for local user names, absolute paths and account details:

- text files
- the decompressed `.blend` data, including text blocks, custom properties, image paths and the output path
- FBX and GLB data
- PNG and JPEG metadata
- WAV files: only the format and data chunks are present

Two problems were found and removed:

- the `.blend` stored a folder path in its window-manager data
- FBX recorded the source `.blend` path

Render metadata stamping is disabled in the build script. Screenshots show only Blender editor areas.
