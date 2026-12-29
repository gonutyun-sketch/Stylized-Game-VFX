# 12 · CELESTIAL JUDGMENT — Seven Elements

**Dotmoss · v1.0.0 · Unity 6 URP and Blender 5.2 LTS · Silent**

![Seven seals discharge a platinum beam over a dark grid, captured in Unity](Preview/Judgment.jpg)

Seven engraved seals gather overhead. Fire, Holy, Lightning, Frost, Nature, Void and Origin wind into a platinum column that strikes the floor and sends waves through the grid. The camera can move around the effect. Only the impact, light and refraction reach the floor. This edition is separate from the sword in project 04.

[Unity project](UnityProject/) · [Blender scene](Blender/CelestialJudgment.blend) · [English guide](Documentation/UserGuide_EN.pdf) · [한국어 가이드](Documentation/UserGuide_KR.pdf) · [API](Documentation/API_REFERENCE.md) · [Validation](Documentation/VALIDATION_REPORT.md)

| Convergence | Elevated view |
| --- | --- |
| ![The assembled elemental seals](Preview/Convergence.jpg) | ![Looking down toward the impact](Preview/Orbit.jpg) |

All three pictures are captures from the Windows player. Bright moving effects and a brief flash occur during playback. There is no music, sound or video in the asset.

## Run the demo

1. Open **UnityProject** in Unity 6000.6.6f1 and allow Package Manager to resolve URP 17.6.0 and Test Framework 1.8.0. Alternatively, import **CelestialJudgment_v1.0.0.unitypackage** in a clean 3D URP project using Assets → Import Package → Custom Package. Keep all the dependencies selected.
2. Open [SevenElements.unity](UnityProject/Assets/Dotmoss/CelestialJudgmentSeven/Demo/SevenElements.unity) and press Play. The included demo requests a camera color copy for refraction. The grid uses additional lights in Forward rendering.
3. Select **Charge**, then **Cast** to control the release. **Play** restarts the 12-second sequence. Try Repeat, the count slider, Cycle palette, Low / Medium / High, Refraction and Demo camera shake. Reset clears playback.
4. For the standalone demo, extract the entire Windows archive together and run CelestialJudgment.exe on Windows x64 with D3D11.

## In your scene

Put a [prefab](UnityProject/Assets/Dotmoss/CelestialJudgmentSeven/Prefabs/) at ground level, local +Y up. **Full** plays everything. **Charge** forms the seals and fades. **Beam** is the column alone. **Impact** supplies shockwaves and particles. **MagicCircle** draws a single seal. Keep the serialized shared resources assigned. Adjust the element slots, layer count, spacing, timing, power, light and scale per instance. Extra layers repeat the seven designs.

```csharp
// fx is an assigned Dotmoss.Seven.CelestialJudgment instance.
fx.SetQuality(Dotmoss.Seven.CelestialJudgment.Tier.Medium);
fx.SetCircleCount(7);
fx.Charge();
// Call fx.Cast() on release or fx.Stop() to cancel.
```

Read [the complete API and event order](Documentation/API_REFERENCE.md). Camera shake is opt-in. Apply ShakeOffset in your own rig. Turn on Opaque Texture for refraction or disable distortion. HDR and Bloom help match the demo. Transparent layers are absent from the opaque copy. Shockwaves are planar. Supply your own collision and gameplay logic.

## Budgets

The Low, Medium and High presets use 480, 1,152 and 2,304 particle instances at unit density and 4, 7 and 14 plasma strands respectively. Low disables the point light. High adds chromatic sampling and another wave. In the 1080p GTX 1660 SUPER offscreen test, median total frame times were 2.49, 2.72 and 2.81 ms. Runs varied considerably under shared load. See [method and ranges](Documentation/VALIDATION_REPORT.md) and [compatibility](Documentation/COMPATIBILITY.md) before choosing a setting.

## Edit in Blender

Render camera frame 397 for convergence and 449 for discharge. Edit collections 01–07 for the seals and 08–11 for the column, plasma, waves and instanced debris. All eight images are packed. To regenerate in a disposable copy of this folder, run `blender -b --factory-startup --python-exit-code 1 -P Source/BuildStage.py`. It reads the seven Unity textures and replaces the scene and exports. The [FBX](Exports/FBX/SevenParts.fbx) and [GLB](Exports/GLB/SevenParts.glb) each contain five static reference meshes. Use the native files for animation and shading.

## Reuse

Credit **CELESTIAL JUDGMENT — Dotmoss**. Personal and commercial end products and modifications are allowed. Keep the license and identify changes on free redistribution. Standalone asset resale is prohibited. The [Blender builder](Source/BuildStage.py) is separately GPL-3.0-or-later. Read the [asset terms](LICENSE.md), [notices](THIRD_PARTY_NOTICES.md), [rights review](Documentation/LICENSE_AUDIT_REPORT.md) and [privacy review](Documentation/PRIVACY_REPORT.md).
