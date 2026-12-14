# Frost Bloom · Blender Guide

## Edit the cast

Use Blender 5.2.2 LTS. Scene 01 contains the crystal study. In scene 02, the D collection holds Hybrid Crystal and the E collection holds the staggered growth, frost and secondary effects. Adjust the root-relative shape keys and transform curves to change the crystal growth. The final silhouette combines blade-like outer crystals, glacier-like mass and branching facets from the three original studies.

In the Shader Editor, inspect Boreal Glaze and its packed Boreal_Pigment mask for painterly highlights and color. The ground shader's Radial impulse and Thaw controls drive directional frost. Dendrites adds branching detail, while RimeWash controls the patterned opacity of the cold ribbons. Scale crystal objects about their roots to adjust height and reach. Edit ribbon and fragment objects and their visibility keys to adjust density.

| Frame | Milestone |
| --- | --- |
| 18–20 | Condensation hold |
| 21 | First release |
| 68–70 | Second hold |
| 78 | Central strike |
| 135–137 | Pre-fracture hold |
| 138 | Secondary fracture |
| 210–329 | Thaw and dissipate |

Keep the camera and frame range the same for both passes. When retiming, update the holds in the rendering scripts as well as in Blender.

## Reproduce the comparison video

Run from the project folder on Windows. The capture uses the live Blender graphics context. The lower pass uses Cycles and NVIDIA OptiX. Export uses desktop Python and an FFmpeg build with libx264 and drawtext. Segoe UI Semibold comes from Windows.

```powershell
$blender = (Get-Command blender).Source
$ffmpeg = (Get-Command ffmpeg).Source
New-Item -ItemType Directory -Force upper,grid,lower,Validation,Export | Out-Null
& $blender --factory-startup --disable-autoexec FrostBloom.blend --python-exit-code 1 -P Source/capture.py -- all
& $blender -b --factory-startup --disable-autoexec -t 5 FrostBloom.blend --python-exit-code 1 -P Source/lower.py
python Source/encode_labels.py $ffmpeg Export
python Source/artwork_labels.py $ffmpeg Export
```

The upper panel is Blender Solid with native wireframe overlays. The lower panel composites a transparent Cycles render over an empty viewport capture from the same camera. Each panel is 2160 × 1920. The scripts stack both panels and add the headings and center rule. Keep the three input sequences together. For an edited cast, use a fresh output folder. The saved masks are packed. Restore those from Textures if you deliberately unpack them. For GPU errors, check OptiX availability and free device memory. Avoid Persistent Data for this animated transparency setup.

Construction/Source preserves the original procedural modeling and mask-generation scripts for reference. The packed scene is the supported starting point for editing and exporting.
