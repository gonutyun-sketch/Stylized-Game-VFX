# Explosion — compatibility

## Blender

| Item | Status |
| --- | --- |
| Blender 5.2.2 LTS, Windows 10, EEVEE | Built, rendered and checked. |
| Other Blender versions | Not tested. The scene relies on Blender 5.x Geometry Nodes grids (Mesh to Density Grid, Field to Grid, Store Named Grid), light linking and the node-group compositor; versions before 5.0 will not open it correctly. |
| Cycles | Not tuned. The volumes render, but the look, the light linking and the distortion passes were set up for EEVEE. |
| macOS and Linux | Not tested. The file uses no platform-specific feature. |

## Game files

| File | Format | Content |
| --- | --- | --- |
| `Export/Flipbooks/EXP_Explosion_8x8.png` | PNG, RGBA, straight alpha, 2048 × 2048 | 64 frames, 0.16–2.60 s: fireball turning into smoke. Camera 20° above the horizon, orthographic. |
| `Export/Flipbooks/EXP_GroundDust_8x8.png` | PNG, RGBA, straight alpha, 2048 × 2048 | 64 frames, 0.17–1.60 s: the ring of dust rolling over the ground. |
| `Export/Flipbooks/EXP_Flipbooks.json` | JSON | Size in metres, centre height, time span and camera angle of each flipbook. |
| `Export/Textures/EXP_Distortion_Normal.png` | PNG, 512 × 512, tileable | Normal map for screen-space distortion. |
| `Export/Textures/EXP_Shockwave_Vector.png` | PNG | Radial offset vectors for a 2D shockwave. |
| `Export/Textures/EXP_Mask_*.png` | PNG, greyscale | Soft dot, ring and streak masks. |
| `Export/Meshes/EXP_Parts.fbx`, `.glb` | FBX 7.4, glTF 2.0 binary | Shockwave dome, ground ring, shard and ember streak meshes. |
| `Export/EXP_Timing.json` | JSON | Phase and element timing, with the shockwave radius formulas. |
| `Audio/*.wav` | WAV, 48 kHz, 16-bit, stereo | Two 4-second one-shots and the 6-second showcase track. The impact lands at 0.15 s in the one-shots. |

The flipbooks read row by row from the top-left cell, which is the order Unity's Texture Sheet Animation and Unreal's SubUV use.

The fire and smoke are volumes in Blender and cannot be exported as meshes. In engines they are represented by the flipbooks.

## Engines

| Engine | Status |
| --- | --- |
| Unity 6 (6000.6.6f1), URP 17.6, Windows, Direct3D 12 | The sample in `Unity/` was built, rendered and measured in this version. See [UNITY_GUIDE.md](UNITY_GUIDE.md) and [VALIDATION.md](VALIDATION.md). |
| Unity Built-in render pipeline, HDRP | Not supported. The shaders are written for URP. |
| Other Unity versions | Not tested. |
| Unreal Engine, Godot, others | Not tested. The PNG flipbooks, masks, meshes and WAV files are plain formats any engine can import; the Unity shaders and scripts are not portable as they are. |

## 2D use

For a 2D game, play `EXP_Explosion_8x8.png` on a sprite at 64 frames over 2.44 s (about 26 fps), starting 0.16 s after the trigger. Put `EXP_GroundDust_8x8.png` under it from 0.17 s. `EXP_Timing.json` gives the moments for camera shake, flash and sound: the impact is at 0.15 s, and the shockwave expands until about 0.87 s.
