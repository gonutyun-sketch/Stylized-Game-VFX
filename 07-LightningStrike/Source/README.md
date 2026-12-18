# Build from source

The supplied `LightningStrike.blend`, game meshes, flipbooks and sound effects work without these scripts. To regenerate them you need Blender 5.2. `atlas.py` also needs Python 3 with NumPy and Pillow. `sound_synth.py` needs Python 3 with NumPy and SciPy.

| Script | Role |
| --- | --- |
| `build.py` | Builds the complete scene from an empty file: controller, drivers, node groups, materials, lights, showcase and render settings |
| `fx.py` | Geometry Nodes groups and the timing envelopes |
| `dsl.py` | A small helper that writes node trees from Python expressions |
| `presets.py` | SHOWCASE and GAME_FRIENDLY presets (also stored in the .blend as `LS_Presets.py`) |
| `export.py` | Bakes the FBX and GLB game meshes |
| `flipbook.py` | Renders the flipbook frames with orthographic cameras |
| `atlas.py` | Packs the frames into transparent PNG atlases |
| `sound_extract.py` | Reads the camera, the ground-light positions and the bolt paths that the sound design uses |
| `sound_synth.py` | Synthesises the WAV files: thunder from the bolt path, electrical crackle, shockwave and reverb |

From the project folder:

```
blender -b --factory-startup -P Source/build.py -- LightningStrike.blend
blender -b LightningStrike.blend -P Source/export.py -- Game
blender -b LightningStrike.blend -P Source/flipbook.py -- frames
python Source/atlas.py frames Flipbooks
blender -b LightningStrike.blend -P Source/sound_extract.py -- sound_data
python Source/sound_synth.py sound_data/sync.json sound_data/chan.json Source/fx.py Audio/LightningStrike_OneShot_A.wav oneshot7
python Source/sound_synth.py sound_data/sync.json sound_data/chan.json Source/fx.py Audio/LightningStrike_OneShot_B.wav oneshot8
python Source/sound_synth.py sound_data/sync.json sound_data/chan.json Source/fx.py Audio/LightningStrike_Showcase_Loop_6s.wav showcase
```

The sound scripts reproduce the supplied WAV files exactly.

Rebuilding replaces manual changes in the scene. A rebuilt `.blend` records the folder it was saved from in its internal data; check before sharing it.

Source code is distributed under GPL-3.0-or-later. See the project license for the other files.
