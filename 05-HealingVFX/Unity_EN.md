# Healing VFX for Unity URP

Import **HealingVFX_URP.unitypackage** via Assets → Import Package → Custom Package in a Unity 6 project with Universal Render Pipeline active. Alternatively copy Unity/Assets/HealingVFX and its meta file into Assets. Use one installation method. The package includes the assets and scripts together. Both packs can coexist.

## Quick check

1. Open an empty 3D scene. Drag **Assets/HealingVFX/Demo/HealingVFXGallery.prefab** into it and enter Play mode. The demo repositions the main camera and shows four capsules in a row. Keep it out of production scenes.
2. Check the order from left to right. It should be RisingCross, VitalPulse, LifeConvergence, EmeraldSpiral. Rotate the camera during playback to inspect depth. The shapes are animated in 3D.
3. Look for a moving rim on each capsule. Confirm that the Console shows no missing references or shader errors. Optional Bloom adds a softer fringe.

## Attach to a player

Parent a prefab from **Assets/HealingVFX/Prefabs** to a character root at foot level. Reset local rotation and scale. Set Character Height in local units. At scale 1 the reference stands 1.838 units tall. Add the body renderers to Targets for precise control. An empty list searches parent hierarchies for mesh renderers, so gear may also receive the overlay.

The player component is `Dotmoss.HealingVFX.HealingVFXPlayer`. With Play On Enable enabled, activating a pooled object starts the clip. Use `effect.Play()` to replay, `effect.Stop()` to cancel, and `effect.RefreshTargets()` after changing models or reassignment. The Finished event fires after each completed cycle. With Loop off the effect becomes idle and can be reused. The default duration is 2.67 seconds, covering the active part of the offline clip. Turn on Loop for persistent playback. Apply healing or stat changes separately in your gameplay logic.

## Rendering and cost

Motion is stored as 81 quantized vertex samples per clip, interpolated on the CPU. The aura redraws opaque MeshRenderer and SkinnedMeshRenderer surfaces. Skinned targets require a CPU mesh bake each active frame. Set Aura Strength to zero to skip that work. Transparent, cutout, custom vertex deformation and nonuniform scaling can produce mismatches. The optional moving point light needs additional lights on lit surfaces. Disable Local Light for crowds. Sprites and UI require the separate PNG sheets.

## Validation

Both C# sets compiled together against Unity 2021.3 reference assemblies. All eight decoders ran across 161 playback positions per clip. The HLSL stages passed a standalone syntax test with substitute transform helpers. The Unity editor, URP import, platform shader variants, runtime appearance and performance have not been tested. The MP4 shows the Blender and CPU comparison render.

To regenerate clip data from a blend file, use Blender 4.3.2 and the repository's Source/bake.py with the destination Clips directory after a double dash. Keep the corresponding Unity meta files. See LICENSE.md for attribution.
