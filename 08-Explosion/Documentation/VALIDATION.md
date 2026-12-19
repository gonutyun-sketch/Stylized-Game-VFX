# Validation

What was checked, how, and what came out. Every number here was measured on the machine below. Anything not listed was not tested.

| | |
| --- | --- |
| OS | Windows 10 |
| GPU | NVIDIA GeForce GTX 1660 SUPER |
| Blender | 5.2.2 LTS, EEVEE |
| Unity | 6000.6.6f1, URP 17.6, Direct3D 12 |

## 1. Blender scene

### Scene structure

`Explosion.blend` opens with three collections: `EXPLOSION` (every effect element and the controller), `SHOWCASE` (floor, grid, camera, world lights) and `VALIDATION` (a high-contrast test wall, floor, camera and light, excluded from the Beauty view layer). There is no simulation cache and no external file: no images, libraries, sounds or texts are linked. The render output path is relative (`//Renders/Explosion_`).

### Controller properties

Each property on `EXP_Controller` was changed on its own, one frame was rendered at 20 % resolution (8 samples) and compared with the same frame at default settings. The number is the mean absolute pixel difference on a 0–255 scale. A repeat render with nothing changed gives the noise floor. A property passes when its difference is clearly above the noise floor.

| Property | Test value | Time (s) | Difference | Result |
| --- | --- | --- | --- | --- |
| `seed` | 77 | 0.6 | 7.05 | pass |
| `overall_scale` | 1.6 | 0.6 | 20.61 | pass |
| `speed` | 2.0 | 0.6 | 18.00 | pass |
| `start_frame` | +12 frames | 0.6 | 18.23 | pass |
| `loop_period` | 1.0 s | 1.25 | 27.95 | pass |
| `loop_seed_step` | 5 | 3.6 (second loop) | 6.33 | pass |
| `fire_intensity` | 2.0 | 0.5 | 8.80 | pass |
| `emission` | 3.0 | 0.5 | 5.98 | pass |
| `fire_lifetime` | 2.0 | 1.2 | 10.23 | pass |
| `smoke_enable` | off | 1.2 | 10.20 | pass |
| `smoke_density` | 0.3 | 1.2 | 5.24 | pass |
| `smoke_amount` | 2.5 | 1.2 | 4.62 | pass |
| `shockwave_enable` | off | 0.35 | 0.51 | pass |
| `shockwave_scale` | 2.0 | 0.35 | 0.79 | pass |
| `shockwave_intensity` | 3.0 | 0.35 | 0.90 | pass |
| `embers_enable` | off | 0.5 | 0.55 | pass |
| `ember_amount` | 3.0 | 0.5 | 0.97 | pass |
| `ember_lifetime` | 2.5 | 1.6 | 0.23 | pass |
| `fragments_enable` | off | 0.25 | 0.04 | pass |
| `anticipation_enable` | off | 0.1 | 0.66 | pass |
| `distortion_enable` | off | 0.32 | 1.42 | pass |
| `distortion_strength` | 3.0 | 0.32 | 3.71 | pass |
| `distortion_width` | 2.5 | 0.32 | 3.78 | pass |
| `distortion_scale` | 2.0 | 0.32 | 1.55 | pass |
| `distortion_noise` | 3.0 | 0.32 | 1.43 | pass |
| `distortion_falloff` | 3.0 | 0.45 | 0.19 | pass |
| `heat_enable` | off | 0.9 | 0.32 | pass |
| `heat_strength` | 4.0 | 0.9 | 0.86 | pass |
| `heat_scale` | 3.0 | 0.9 | 0.41 | pass |
| `heat_noise` | 3.0 | 0.9 | 0.26 | pass |
| `heat_duration` | 3.0 | 1.3 * | 0.09 | pass |
| `dynamic_lights_enable` | off | 0.4 * | 16.12 | pass |
| `light_intensity` | 3.0 | 0.4 * | 13.36 | pass |
| `core_color` | green | 0.2 | 0.58 | pass |
| `gold_color` | green | 0.4 | 1.32 | pass |
| `fire_color` | green | 0.5 | 3.46 | pass |
| `outer_color` | green | 0.6 | 3.43 | pass |
| `char_color` | green | 0.75 * | 0.21 | pass |
| `smoke_color` | green | 1.4 | 10.72 | pass |
| `ground_smoke_color` | green | 0.8 | 4.72 | pass |
| `ember_color` | green | 0.6 | 0.07 | pass |
| `light_color` | green | 0.4 | 16.21 | pass |

Noise floor (the same frame rendered twice): **0.00**. EEVEE renders are deterministic here, so every non-zero difference is a real change. Small numbers mean the property affects a small part of the frame (sparks, fragments, the ground ring), not that it is weak: for example `fragments_enable` changes 210 pixels by more than 8 levels, up to 118.

All 42 properties pass. Rows marked * were measured in a second run at 30 % resolution: in the first run `heat_duration` (at 1.9 s) and `char_color` (at 1.0 s) were tested at moments where they barely show, and the two light properties were added. Two of them are subtle in practice:

- `heat_duration` 3.0 at 1.3 s changes 150 pixels by more than 8 levels: the lingering haze is faint.
- `char_color` changes the fire at 0.75 s (3 068 pixels by more than 8 levels), but by 1.2 s the charred fire has turned to smoke and the colour no longer shows.

### Refraction

The `VALIDATION` test wall and floor were rendered through `Test_Camera` at 50 % resolution (960 × 540) with the refraction shockwave and heat haze switched on and off. A pixel counts as changed when it moves by more than 16 levels (0–255).

| Time (s) | Shockwave only | Heat haze only | Both |
| --- | --- | --- | --- |
| 0.28 (frame 30) | 6.55 % | 4.37 % | 10.32 % |
| 0.40 (frame 37) | 6.40 % | 4.70 % | 10.80 % |
| 0.90 (frame 67) | 0.00 % (front has passed) | 2.51 % | 2.51 % |

![Refraction off and on at 0.28 s and 0.40 s](images/distortion_off_on.jpg)

Left to right: 0.28 s off, 0.28 s on, 0.40 s off, 0.40 s on. The grid lines are bent along the expanding front, with a slight colour split at the edge, and are straight again behind it. Nothing is drawn on top of the background. The peak displacement follows from the material (`0.03 × distortion_strength` of the frame height, times the edge noise), about 3–4 % of the frame height at the default strength.

### Final video

`Explosion_1080x1920_60FPS.mp4` (not part of this repository): H.264, 1080 × 1920, 360 frames at 60 fps (6.0 s), AAC 48 kHz audio. Rendered from this scene with EEVEE, the compositor refraction on, and the synthesised showcase sound track.

## 2. Game files

### Flipbooks

`EXP_Explosion_8x8.png` and `EXP_GroundDust_8x8.png` are 2048 × 2048 atlases of 64 cells (256 px each), rendered from the Blender volumes with an orthographic camera 20° above the ground.

| Check | EXP_Explosion | EXP_GroundDust |
| --- | --- | --- |
| Frames | 64 (0.16–2.60 s) | 64 (0.17–1.60 s) |
| Highest alpha on any cell border (0–255) | 3 | 0 |
| Pixels repaired by the speck filter | 20 497 | 42 507 |

The border check makes sure no cell bleeds into its neighbour. The speck filter: EEVEE needs a visible surface inside the cloud to light the smoke, so the embers stay in the bake as holdouts and leave small holes; `make_textures.py` fills them with a 7 × 7 median. Each atlas was inspected frame by frame.

### Meshes

`EXP_Parts.fbx` was imported back into Blender: `EXP_ShockDome` (2 305 vertices), `EXP_GroundRing` (512), `EXP_EmberStreak` (42) and `EXP_Shard` (4), the same as the source. The GLB holds the same four meshes.

### Sound effects

`Source/sound_synth.py` reproduces all three WAV files byte for byte. They are 48 kHz, 16-bit stereo. The one-shots start their impact at 0.150 s, matching the effect's impact time; the showcase track at 0.350 s, matching the video.

## 3. Unity

The sample was built and run with Unity 6000.6.6f1 in a new URP project. The checks ran in the editor with the GPU (not in `-nographics` mode), and the performance test ran as a standalone player.

### Shaders and setup

All six shaders (Flipbook, Additive, Distortion, Ground Ring, Shard, Showcase Grid) compile and are supported on Direct3D 12, with no errors. The pipeline asset provides the opaque and depth textures, and the renderer copies depth after the opaques, which the soft particles need.

### Timeline of one explosion

The prefab was played and sampled at fixed times:

| Time (s) | Live particles | Refraction dome radius | Ground ring | Light intensity |
| --- | --- | --- | --- | --- |
| 0.08 | 26 | – | – | 2.7 |
| 0.20 | 73 | 1.81 | on | 25.5 |
| 0.30 | 162 | 3.89 | on | 36.1 |
| 0.45 | 271 | 5.30 | on | 35.7 |
| 0.70 | 223 | 5.98 | on | 21.7 |
| 1.00 | 111 | – | – | 11.6 |
| 1.50 | 66 | – | – | 0.0 |
| 2.20 | 32 | – | – | 0.0 |
| 2.80 | 8 | – | – | 0.0 |

![The Unity sample at 0.30 s](../Unity/Verify/unity_t0.30.png)

### Refraction in Unity

The same frame was rendered with the refraction dome on and off and compared:

| Time (s) | Pixels changed by the refraction |
| --- | --- |
| 0.28 | 2.04 % |
| 0.40 | 1.95 % |
| 0.90 | 0.69 % |

### Controls

| Check | Result |
| --- | --- |
| `particleDensity` 1.0 → 0.5 | sparks 80 → 40 |
| Quality Low | refraction dome and heat haze switched off |
| `scale` 2 | prefab scale 2.00 |
| Errors in the log | 0 |

### Performance

`ExplosionPerf.exe`, a standalone Direct3D 12 player built from the included performance scene, at 1920 × 1080 windowed, V-Sync off. Explosions are spawned from `ExplosionPool` and replayed back to back for 12 seconds per case, after a 3-second warm-up. GPU time comes from `FrameTimingManager`; the frame used for the screenshot is left out.

| Overlapping explosions | GPU avg | GPU p95 | GPU p99 | Frame avg | Frame p95 | Frame p99 | Frame max |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 0.25 ms | 0.39 ms | 0.39 ms | 0.60 ms | 1.00 ms | 2.47 ms | 39.85 ms |
| 4 | 0.47 ms | 0.56 ms | 0.58 ms | 0.71 ms | 0.97 ms | 1.21 ms | 13.40 ms |
| 8 | 0.77 ms | 0.88 ms | 0.89 ms | 1.02 ms | 1.44 ms | 2.10 ms | 113.58 ms |

The 60 fps budget is 16.7 ms. The single long frames (max column) are one-off hitches, most likely the first use of a shader variant or the screenshot itself; p99 stays under 2.5 ms. Screenshots taken during each case show that the explosions were really on screen:

![1, 4 and 8 overlapping explosions at 1080p](../Unity/Verify/perf_1080p_1_4_8.jpg)

The full results are in `Unity/Verify/explosion_perf.json`. The player log has no errors or exceptions.

## 4. Privacy

`Explosion.blend` (decompressed), the FBX and GLB files, the Unity package, all scripts and documents were searched for absolute paths, user and computer names and e-mail addresses. None remain. The FBX exporter writes the source file path into the FBX; `export_assets.py` replaces it with a relative name.

## 5. Not tested

- Unreal Engine, Godot and other engines.
- Unity versions other than 6000.6.6f1, the Built-in pipeline and HDRP, Vulkan, Metal, consoles and mobile.
- Blender versions other than 5.2.2, and Cycles.
- Performance of the Blender scene beyond render times; performance on other GPUs.
