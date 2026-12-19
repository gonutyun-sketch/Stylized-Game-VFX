# Build from source

The supplied `Explosion.blend`, game files, Unity sample and sound effects work without these scripts. To regenerate them you need Blender 5.2. `make_textures.py` also needs Python 3 with NumPy, SciPy and Pillow. `sound_synth.py` needs Python 3 with NumPy and SciPy.

| Script | Role |
| --- | --- |
| `build.py` | Builds the complete scene from an empty file: controller, drivers, materials, lights, showcase, validation set, view layers, compositor and render settings |
| `xfx.py` | Geometry Nodes groups: puff emitters, blob mesh, fire and smoke volumes, distortion meshes, ground shockwave, embers, fragments and anticipation |
| `dsl.py` | A small helper that writes node trees from Python expressions |
| `export_assets.py` | Renders the flipbook frames with an orthographic camera and writes the FBX and GLB meshes |
| `make_textures.py` | Packs the frames into 8 × 8 PNG atlases and generates the distortion maps and masks |
| `sound_synth.py` | Synthesises the WAV files: pressure build, crack, sub thump, blast body, fireball roar, debris crackle, sizzle, rumble tail and reverb |

From the project folder:

```
blender -b --factory-startup -P Source/build.py -- Explosion.blend
blender -b Explosion.blend -P Source/export_assets.py -- frames all
python Source/make_textures.py atlas frames/Flipbooks Export/Flipbooks
python Source/make_textures.py maps Export/Textures
python Source/sound_synth.py showcase Audio/Explosion_Showcase_6s.wav
python Source/sound_synth.py oneshot Audio/Explosion_OneShot_A.wav 11
python Source/sound_synth.py oneshot Audio/Explosion_OneShot_B.wav 23
```

`export_assets.py` writes `frames/flipbooks.json` next to the frames; copy it to `Export/Flipbooks/EXP_Flipbooks.json`. The sound script reproduces the supplied WAV files exactly.

The flipbook bake renders the effect with the spark layer set to a holdout material, because EEVEE only keeps sun shadow-map detail around visible surfaces and the smoke would otherwise render almost black. `make_textures.py atlas` fills the small holes this leaves.

Rebuilding replaces manual changes in the scene. A rebuilt `.blend` records the folder it was saved from in its internal data; check before sharing it.

Source code is distributed under GPL-3.0-or-later. See the project license for the other files.
