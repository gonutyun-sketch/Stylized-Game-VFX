# Render from source

The supplied blend file and PNGs work independently of these build tools. To re-render the comparison, use a fresh copy of the project folder on Linux with Blender 4.3.2, Bash, GNU C++ with OpenMP, ImageMagick, Python 3 with NumPy and Pillow, and FFmpeg with libx264. Reserve at least 4 GB of temporary space.

From the project folder, run `bash Source/render.sh`. This overwrites the comparison, still preview and PNG sheets. Temporary triangle caches, clean individual previews and the static render go into `renders/`.

To regenerate the blend file itself, use `blender -b --python-exit-code 1 -P Source/build.py -- build` in a spare copy. This replaces manual changes. The shared capsule and floor come from the build script. The CPU renderer assumes the supplied orthographic camera, mesh pass IDs, lighting model and timing. If you edit these, update the corresponding settings in finish.cpp. Blender's native material and the CPU aura shader have independent controls. The standalone PNG pass omits the player and the ground.

Source code is distributed under GPL-3.0-or-later. See the project license for graphics, fonts and other resources.
