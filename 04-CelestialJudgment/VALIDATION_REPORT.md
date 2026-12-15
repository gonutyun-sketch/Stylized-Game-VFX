# Validation report

Checked December 16, 2026. "Not tested" means exactly that.

## Test environment

Windows 10, i5-9400F, 16 GB RAM, GTX 1660 SUPER. Blender 5.2.2 LTS. Unity 6000.6.6f1, URP 17.6, Direct3D 12.

## Blender

| Check | Result |
| --- | --- |
| Local paths removed from the scene, then reopened | Pass: 103 objects, 212,297 faces |
| Motion compared with the approved scene: transforms, visibility and evaluated vertices, every 12th frame | Identical |
| Node trees compared with the approved scene | Identical |
| Scene rebuilt from `Source/build.py` | Identical motion and nodes |
| Linked files, packed images, fonts, sounds, cache files, text blocks | None |

The showcase picture uses frame 165. Lower panel: EEVEE, 1080×960, 64 samples. Upper panel: Blender viewport, 1080×960. No upscaling.

## Unity

| Check | Result |
| --- | --- |
| Shader compilation, 232 variants | 0 errors, 0 warnings |
| Windows development build | Succeeded, 0 errors, 0 warnings |
| Assets of this folder copied into an empty URP project | 0 broken references, effect renders |
| Play once, loop, pause, seek, reset | Pass |
| Impact and finish events | Each fires once per cast |
| Size, color, speed, aftermath duration, lights, quality, 12 layers | Pass |
| Memory over 40 replays | Steady, 534.5 to 534.6 MB |
| Managed allocation in 360 updates | 0 bytes |
| Console errors in the player | 0 |

## Measured performance

Development build, 1920×1080, 4x MSAA, SMAA and bloom. GPU milliseconds for the whole frame.

| Camera | Setting | Median | 95 % | 99 % |
| --- | --- | --- | --- | --- |
| Game | No effect | 0.73 | 0.74 | 0.75 |
| Game | High | 1.71 | 3.52 | 4.00 |
| Game | Medium | 1.20 | 2.06 | 2.48 |
| Game | Low | 1.01 | 1.62 | 1.90 |
| Film | No effect | 0.62 | 0.64 | 0.65 |
| Film | High | 1.33 | 3.86 | 4.54 |
| Film | Medium | 1.02 | 2.36 | 2.79 |
| Film | Low | 0.84 | 1.71 | 2.11 |
| Game | Three at once, High | 3.13 | 7.26 | 8.30 |

Script time averages 0.03 ms per update. The test scene is nearly empty. The benchmark and check scripts are in `Source/Unity/`.

## Not tested

- Other Unity and URP versions, Built-in Render Pipeline, HDRP
- Direct3D 11, Vulkan, Metal, consoles, mobile, VR
- Timing of a release (non-development) build
- Unreal Engine and Godot
- Blender versions other than 5.2.2 LTS
