# Third-party notices

Production tools are installed separately. This release contains project scripts, artwork, an editable Blender file and an encoded video. It contains no dependency binaries, SDK files or font files.

| Tool or resource | Version used | Purpose and terms |
| --- | --- | --- |
| Blender | 5.2.2 LTS | Modeling, shader nodes, animation, viewport and Cycles. Blender is GPL-licensed. The application is not bundled. [Blender licensing](https://www.blender.org/about/license/) |
| Python | 3.15.1, as inspected for packaging | Script and archive processing. [PSF license](https://docs.python.org/3/license.html) |
| NumPy / SciPy | 2.5.5 / 1.18.1, as inspected | Procedural masks and pixel checks. [NumPy license](https://numpy.org/doc/stable/license.html) · [SciPy license](https://github.com/scipy/scipy/blob/main/LICENSE.txt) |
| Pillow | 13.0.0, as inspected | Drawing procedural maps and reading images. [Pillow license](https://github.com/python-pillow/Pillow/blob/main/LICENSE) |
| FFmpeg with libx264 | 9.0.2 build used for export | H.264 encoding, labels and decoding. FFmpeg builds with libx264 are covered by GPL terms. The executable is absent from the release. [FFmpeg licensing](https://ffmpeg.org/legal.html) |
| NVIDIA OptiX | Blender 5.2.2 integration on GTX 1660 SUPER; exact runtime revision unrecorded | GPU rendering and denoising. The proprietary runtime and driver are external. [NVIDIA OptiX](https://developer.nvidia.com/rtx/ray-tracing/optix) |
| Segoe UI Semibold | Windows system font, seguisb.ttf | PROCESS and FINAL are rasterized into the image and video. No font file or outline is embedded or distributed. A licensed Windows installation supplies the font for re-export. [Microsoft font FAQ](https://learn.microsoft.com/en-us/typography/fonts/font-faq) |
| OpenAI Codex | AI-assisted production; model revisions varied across the project | Assisted with scripting and documentation. The terms allocate output rights as between the user and OpenAI to the extent permitted by law. They do not clear third-party rights or establish copyright in every output. [Terms of Use](https://openai.com/policies/terms-of-use/) |
