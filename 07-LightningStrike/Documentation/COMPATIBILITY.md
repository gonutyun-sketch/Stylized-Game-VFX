# Lightning Strike — Compatibility

## What runs where

| Part | Works in | Verified |
| --- | --- | --- |
| `LightningStrike.blend`: the procedural effect, controller, drivers and showcase | Blender 5.2 with EEVEE | Blender 5.2.2 LTS on Windows 10. The file opened, evaluated and rendered, and was appended into a new 30 fps scene. |
| `Game/LightningStrike_GameMeshes.glb` | Any glTF 2.0 importer | Re-imported in Blender 5.2.2 only |
| `Game/LightningStrike_GameMeshes.fbx` | Any FBX importer (binary FBX 7.4) | Re-imported in Blender 5.2.2 only |
| `Flipbooks/*.png` | Any engine that can play a sprite sheet | Pixel content and layout checked only |
| `Audio/*.wav` | Any engine or editor that reads PCM WAV | Format, levels and timing measured. Played back in the showcase video only |

The Geometry Nodes setup, Blender drivers and EEVEE materials do not transfer to game engines. The exported files are what an engine can use. **No engine was tested.** Unity, Unreal Engine, Godot and others are untested, and no frame rate or performance figures are claimed.

## Game meshes (FBX / GLB)

The meshes were baked with the GAME_FRIENDLY preset. Each is a static snapshot of the hot core currents. The glow ribbons are not included because they depend on the Blender camera. Units are metres, and the origin is the impact point. GLB is Y-up. FBX is exported with forward −Z and up Y.

| Object | Moment | Vertices | Triangles |
| --- | --- | --- | --- |
| Game_Bolt_A | Main peak, seed 7 | 1,604 | 3,064 |
| Game_Bolt_B | Main peak, seed 8 | 1,768 | 3,360 |
| Game_Bolt_C | Main peak, seed 9 | 1,776 | 3,360 |
| Game_GroundDischarge | Ground arms fully grown | 4,304 | 7,968 |
| Game_ImpactBurst | Just after contact | 1,097 | 1,896 |

- **Vertex colour** (`Col` in FBX, `COLOR_0` in glTF, linear): RGB is the effect colour from the palette (white-cyan core → cyan → blue → violet). Alpha is the normalised energy.
- **Material** `LS_Energy`: a placeholder with the vertex colour wired to emission. Replace it in the engine with an unlit additive (or emissive) material that multiplies the vertex colour by an intensity. Use vertex alpha or a dissolve parameter to fade the current.
- **Suggested use:** show one bolt for a few frames at full intensity, flicker it, then fade it over about 0.3 s, with the ground mesh following slightly later. Alternate the three bolts between strikes. Add bloom in the engine's post-processing.

## Flipbooks

| File | Grid | Cell | Frames | Covers |
| --- | --- | --- | --- | --- |
| `LightningStrike_Bolt_8x4.png` | 8 × 4 | 256 × 512 | 32 | Effect time 0.42–1.95 s: bolt forming, peak, restrike, fade. Side view. |
| `LightningStrike_GroundDecal_8x8.png` | 8 × 8 | 256 × 256 | 64 | Effect time 0.59–2.25 s: impact, ground discharge, shockwave, residue. Top view. |

- **Frame order:** left to right, top to bottom, starting at the top left.
- **Playback rate:** to match the Blender timing, play the bolt at about 20 fps (32 frames over 1.53 s) and the decal at about 38 fps (64 frames over 1.66 s).
- **Content:** the frames are rendered with orthographic cameras and glare off, on black.
  - Alpha is the pixel brightness, and the colour is stored straight (not premultiplied). Additive blending of RGB × alpha and ordinary alpha blending both reproduce the render.
  - Use clamp sampling and disable mipmaps or keep them low to avoid bleeding between cells.
- **Bolt flipbook:** the cell covers 4.2 m wide by 8.4 m tall. The impact point is at the bottom centre, 0.25 m above the bottom edge, and the strike origin is near the top. Place it on a camera-facing quad (cylindrical billboard) whose pivot is at the bottom centre.
- **Decal flipbook:** the cell covers 7.2 m × 7.2 m centred on the impact point, seen from above (image right = +X, image up = +Y in Blender). Lay it flat on the ground, slightly above it.

## Sound effects (WAV)

- PCM WAV, 48 kHz, 16-bit, stereo. There is no metadata chunk.
- Integrated loudness about −16 LUFS, true peak −1.2 dBTP or lower.
- The one-shots start at effect time 0, and the impact is at 0.598 s. See the [user guide](USER_GUIDE.md#6-sound-effects) for the timing.
- Engines that use 44.1 kHz or compressed formats (Vorbis, ADPCM, MP3) convert on import. Loop points are not stored in the files. The showcase loop is seamless when played back to back.

## Blender versions

The file was saved with Blender 5.2.2. It uses the Blender 5.x Geometry Nodes modifier interface and the 5.x compositor node groups. Earlier versions were not tested and are not expected to open the file correctly.
