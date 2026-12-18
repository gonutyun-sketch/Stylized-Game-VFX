# Build from source

The supplied `LightningStrike.blend`, game meshes and flipbooks work without these scripts. To regenerate them you need Blender 5.2 and, for `atlas.py`, Python 3 with NumPy and Pillow.

| Script | Role |
| --- | --- |
| `build.py` | Builds the complete scene from an empty file: controller, drivers, node groups, materials, lights, showcase and render settings |
| `fx.py` | Geometry Nodes groups and the timing envelopes |
| `dsl.py` | A small helper that writes node trees from Python expressions |
| `presets.py` | SHOWCASE and GAME_FRIENDLY presets (also stored in the .blend as `LS_Presets.py`) |
| `export.py` | Bakes the FBX and GLB game meshes |
| `flipbook.py` | Renders the flipbook frames with orthographic cameras |
| `atlas.py` | Packs the frames into transparent PNG atlases |

From the project folder:

```
blender -b --factory-startup -P Source/build.py -- LightningStrike.blend
blender -b LightningStrike.blend -P Source/export.py -- Game
blender -b LightningStrike.blend -P Source/flipbook.py -- frames
python Source/atlas.py frames Flipbooks
```

Rebuilding replaces manual changes in the scene. A rebuilt `.blend` records the folder it was saved from in its internal data; check before sharing it.

Source code is distributed under GPL-3.0-or-later. See the project license for the other files.
