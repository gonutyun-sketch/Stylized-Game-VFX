# License and privacy audit

Checked December 16, 2026. This is a technical review, not legal advice.

| Area | Status | Evidence and action |
| --- | --- | --- |
| Blender scripts | PASS | Use Blender's Python API and are marked GPL-3.0-or-later. Full license text included. |
| Blender scene | PASS | No linked files, packed images, fonts, sounds or text blocks. All meshes are computed by the included scripts. |
| Unity C# and shaders | PASS | Written for this project. They reference URP library files by path and copy none of them. |
| Textures | PASS | One noise texture, calculated by the Unity builder script. |
| Models, images, sound, video | PASS | No external files. No video is included. |
| Unity packages | PASS | None redistributed. URP must be installed separately. |
| PDF guide | PASS | Own text, project renders and tool screenshots. System fonts embedded as subsets. |
| Screenshots | PASS | Show the Blender and Unity interfaces for documentation. No endorsement implied. |
| AI-assisted work | DISCLOSED | Claude assisted with code, design, testing and text. AI use does not by itself settle copyright questions, and no exclusive right is claimed where copyright does not apply. |
| Originality | REVIEWED | No external reference files were used as input. A worldwide search for similar designs was not done. |
| Personal data | PASS | All files scanned for local paths, user name, personal email, keys and tokens. Image and PDF metadata removed. |
| Commit identity | PASS | This release is committed with the GitHub noreply address. Earlier history is unchanged. |
