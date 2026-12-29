# Stylized Game VFX

Technical art studies and downloadable assets for stylized real-time effects. The projects include editable Blender scenes, custom GPU shaders, and Unity assets for URP and the Built-in Render Pipeline.

| Project | Blender | Unity and game assets | Validation documented in the original project |
| --- | --- | --- | --- |
| Arcane Shield | Editable scene and GPU renderer | FBX, textures, shaders, and C# driver for manual setup | Blender production scene tested on Windows. Unity runtime and performance unverified. |
| Reality Fracture | Editable scene and GPU renderer | Experimental Unity 6 URP package, demo scene, and assets | Blender render checks documented. C# compilation and package references checked. Unity Editor playback, shader compilation, and runtime performance unverified. |
| Frost Bloom | Editable Cycles scene and PROCESS / FINAL render pipeline | Blender-only release | Offline rendering and video playback checked |
| Celestial Judgment | Editable EEVEE scene and build scripts | Prefab, shaders, meshes, C# component and demo scene | Unity 6000.6.6f1 with URP 17.6 on Windows (Direct3D 12): shader compilation, player playback and performance measured. Other versions and platforms untested. |
| Healing VFX | Four reusable collections and an animated material | Four 3D prefabs, surface aura and gallery | C# and clip tests passed. Unity playback unverified. |
| Attack Up | Four reusable collections and an animated material | Four 3D prefabs, surface aura and gallery | C# and clip tests passed. Unity playback unverified. |
| Lightning Strike | Procedural Geometry Nodes effect with one controller and two presets | No Unity package. FBX/GLB meshes, PNG flipbooks and WAV sound effects for any engine | Blender 5.2.2 renders, append and re-import checked. Engine playback unverified. |
| Explosion | Volumetric fire and smoke, compositor refraction shockwave and one controller | Standalone prefab with pooling, quality levels, demo and performance scenes | Blender 5.2.2: every controller property and the refraction measured. Unity 6000.6.6f1 with URP 17.6 on Windows (Direct3D 12): shaders, playback and 1080p performance measured. Other engines untested. |
| Dimensional Shield | Created in Unity | Built-in Render Pipeline prefab, shaders, cinematic and interactive scenes | Unity 6000.6.6f1 on Windows (Direct3D 11). Package import, Play Mode, impact recovery and three quality settings checked. |
| Void Cannon | No Blender file in this release | Two URP prefabs (cannon and shield), shaders, sounds, C# components and demo scene | Unity 6000.6.6f1 with URP 17.6 on Windows: package import, playback, all four rendering paths and 1080p/1440p performance measured. Other versions and platforms untested. |
| Holy Shield | Based on a Blender film, no Blender file in this release | Five URP prefabs, shaders, C# component with API and events, demo scene, complete Unity project. No sound. | Unity 6000.6.6f1 with URP 17.6 on Windows: package import into another project, 24 automated tests, player build and 1080p performance measured. Other versions and platforms untested. |
| Celestial Judgment · Seven Elements | Editable EEVEE scene, packed images, builder, FBX and GLB | Five silent URP prefabs, public API, seven aerial seals and a playable demo | Blender 5.2.2 and Unity 6000.6.6f1 URP 17.6 on Windows. Clean import, 13 tests, x64 build and 1080p offscreen measurements. |

## 01 · Arcane Shield

![Arcane Shield impact spreading across the dome](01-ArcaneShield/Preview.jpg)

A hex-pattern barrier dents and rebounds on impact. The effect combines a curved mesh, GPU shading, texture masks, and camera-facing particles.

- [Project and setup](01-ArcaneShield/README.md) · [Download Blender scene](01-ArcaneShield/WaterShield.blend?raw=true) · [Game assets](01-ArcaneShield/Game/)
- Blender guides in [English](01-ArcaneShield/Guide_EN.md) and [한국어](01-ArcaneShield/Guide_KO.md) · [Illustrated PDF](01-ArcaneShield/WaterShield_Guide.pdf)
- Unity guides in [English](01-ArcaneShield/Unity_EN.md) and [한국어](01-ArcaneShield/Unity_KO.md) · [Asset license](01-ArcaneShield/LICENSE.md)

## 02 · Reality Fracture

![Reality Fracture wireframe and rendered effect](02-RealityFracture/Preview.jpg)

Eighteen interlocking pieces split and reassemble in a spatial distortion study with GPU shading and a separate Unity URP port.

- [Project and setup](02-RealityFracture/README.md) · [Download Blender scene](02-RealityFracture/RealityFracture.blend?raw=true) · [Download Unity package](02-RealityFracture/Unity/RealityFracture.unitypackage?raw=true)
- Guides in [English](02-RealityFracture/Guide_EN.md) and [한국어](02-RealityFracture/Guide_KO.md) · [Render checks](02-RealityFracture/RENDER_REPORT.md) · [Mesh and performance notes](02-RealityFracture/PERFORMANCE_REPORT.md)
- [Asset license](02-RealityFracture/LICENSE.md) · [Third-party notices](02-RealityFracture/THIRD_PARTY_NOTICES.md)

## 03 · Frost Bloom

![Frost Bloom wireframe and painterly ice effect](03-FrostBloom/Preview.jpg)

A stylized crystalline ice effect with procedural growth, painterly shading, ground frost and rhythmic impacts. The Blender project was developed with AI assistance. Unity integration remains unverified.

- [Project and setup](03-FrostBloom/README.md) · [Blender scene](03-FrostBloom/FrostBloom.blend?raw=true) · [Source ZIP](03-FrostBloom/FrostBloom_Source.zip?raw=true)
- [English guide](03-FrostBloom/Guide_EN.md) · [Asset license](03-FrostBloom/LICENSE.md) · [Third-party notices](03-FrostBloom/THIRD_PARTY_NOTICES.md)

## 04 · Celestial Judgment

![Celestial Judgment wireframe and rendered shockwave](04-CelestialJudgment/Preview.jpg)

A giant sword of light forms in the sky, falls, strikes the ground and breaks into light. The same meshes, shaders and timing run in Blender and in real time in Unity URP.

- [Project and setup](04-CelestialJudgment/README.md) · [Blender scene](04-CelestialJudgment/CelestialJudgment.blend?raw=true) · [Unity assets](04-CelestialJudgment/Unity/Assets/CelestialJudgment/)
- Guides in [English](04-CelestialJudgment/Guide_EN.md) and [한국어](04-CelestialJudgment/Guide_KO.md) · [Illustrated PDF](04-CelestialJudgment/CelestialJudgment_Guide.pdf) · [Validation report](04-CelestialJudgment/VALIDATION_REPORT.md)
- [Asset license](04-CelestialJudgment/LICENSE.md) · [Third-party notices](04-CelestialJudgment/THIRD_PARTY_NOTICES.md)

## 05 · Healing VFX

[![Four green healing effects on grey capsules](05-HealingVFX/Preview.jpg)](05-HealingVFX/HealingVFX.mp4)

Rising crosses, a double pulse, converging wisps and a spiral share one animated green surface glow. Try the 3D prefabs in Unity URP or use the transparent flipbooks in another engine.

- [Unity URP package](05-HealingVFX/HealingVFX_URP.unitypackage?raw=true) · [Unity EN](05-HealingVFX/Unity_EN.md) · [Unity 한국어](05-HealingVFX/Unity_KO.md)
- [Setup and usage](05-HealingVFX/README.md) · [한국어 가이드](05-HealingVFX/Guide_KO.md) · [Blender scene](05-HealingVFX/HealingVFX.blend?raw=true) · [PNG flipbooks](05-HealingVFX/Flipbooks/)
- [Silent comparison](05-HealingVFX/HealingVFX.mp4?raw=true) · [Asset license](05-HealingVFX/LICENSE.md) · [Third-party notices](05-HealingVFX/THIRD_PARTY_NOTICES.md)

## 06 · Attack Up

[![Four amber attack buffs on grey capsules](06-AttackUp/Preview.jpg)](06-AttackUp/AttackUp.mp4)

Stack rising chevrons, ignite a ring of flames, charge with lightning or spin two crescents around a character.

- [Unity URP package](06-AttackUp/AttackUp_URP.unitypackage?raw=true) · [Unity EN](06-AttackUp/Unity_EN.md) · [Unity 한국어](06-AttackUp/Unity_KO.md)
- [Setup and usage](06-AttackUp/README.md) · [Blender scene](06-AttackUp/AttackUp.blend?raw=true) · [PNG flipbooks](06-AttackUp/Flipbooks/)
- [Silent comparison](06-AttackUp/AttackUp.mp4?raw=true) · [Asset license](06-AttackUp/LICENSE.md) · [Third-party notices](06-AttackUp/THIRD_PARTY_NOTICES.md)

## 07 · Lightning Strike

![Lightning strike hitting a dark grid floor with blue reflections](07-LightningStrike/Preview.jpg)

A general-purpose lightning strike. A branching bolt forms, hits the ground and spreads into ground lightning, a torn shockwave and sparks before the residual currents fade. One controller object drives the shape, timing, colours and animated lights.

- [Project and setup](07-LightningStrike/README.md) · [Blender scene](07-LightningStrike/LightningStrike.blend?raw=true) · [Game meshes](07-LightningStrike/Game/) · [PNG flipbooks](07-LightningStrike/Flipbooks/) · [Sound effects](07-LightningStrike/Audio/)
- [User guide](07-LightningStrike/Documentation/USER_GUIDE.md) · [Technical guide](07-LightningStrike/Documentation/TECHNICAL_GUIDE.md) · [Compatibility](07-LightningStrike/Documentation/COMPATIBILITY.md) · [Validation](07-LightningStrike/Documentation/VALIDATION.md)
- [Asset license](07-LightningStrike/LICENSE.md) · [Third-party notices](07-LightningStrike/THIRD_PARTY_NOTICES.md)

## 08 · Explosion

![Orange fireball with sparks over a dark grid floor](08-Explosion/Preview.jpg)

A cinematic stylized explosion. Energy gathers, a white-gold core bursts into a translucent volumetric fireball, and a refraction shockwave bends the world around it. The fire cools into soot and rising smoke while sparks and embers fall. A standalone Unity URP prefab runs eight overlapping explosions at 1080p in under 1 ms of GPU time on a GTX 1660 SUPER.

- [Project and setup](08-Explosion/README.md) · [Blender scene](08-Explosion/Explosion.blend?raw=true) · [Unity URP package](08-Explosion/Unity/Explosion_URP.unitypackage?raw=true) · [Game files](08-Explosion/Export/) · [Sound effects](08-Explosion/Audio/)
- [User guide](08-Explosion/Documentation/USER_GUIDE.md) · [Unity guide](08-Explosion/Documentation/UNITY_GUIDE.md) · [Distortion guide](08-Explosion/Documentation/DISTORTION_GUIDE.md) · [Technical guide](08-Explosion/Documentation/TECHNICAL_GUIDE.md) · [Compatibility](08-Explosion/Documentation/COMPATIBILITY.md) · [Validation](08-Explosion/Documentation/VALIDATION.md)
- [Asset license](08-Explosion/LICENSE.md) · [Third-party notices](08-Explosion/THIRD_PARTY_NOTICES.md)

## 09 · Dimensional Shield

[<img src="09-DimensionalShield/Preview.jpg" width="360" alt="Dimensional Shield showing overlapping fractures on the mesh and in the finished scene">](09-DimensionalShield/DIMENSIONAL_SHIELD_Process_Final_1080x1920_60FPS_Silent.mp4?raw=true)

Fifty-eight interlocking plates deflect a barrage of 27 strikes. Each fracture closes independently while new shockwaves cross the surface. The eight-second loop includes a synchronized view of the mesh and the final render.

- [Project and setup](09-DimensionalShield/README.md) · [Unity Built-in package](09-DimensionalShield/DimensionalShield.unitypackage?raw=true) · [Source ZIP](09-DimensionalShield/DIMENSIONAL_SHIELD_SOURCE.zip?raw=true) · [한국어 가이드](09-DimensionalShield/UNITY_GUIDE.md)
- [Process](09-DimensionalShield/DIMENSIONAL_SHIELD_Process_1080x1920_60FPS_Silent.mp4?raw=true) · [Final](09-DimensionalShield/DIMENSIONAL_SHIELD_Final_1080x1920_60FPS_Silent.mp4?raw=true) · [Split comparison](09-DimensionalShield/DIMENSIONAL_SHIELD_Process_Final_1080x1920_60FPS_Silent.mp4?raw=true) · [Asset license](09-DimensionalShield/LICENSE.md) · [Third-party notices](09-DimensionalShield/THIRD_PARTY_NOTICES.md)

## 10 · Void Cannon

![Black sun charging, dark beam hitting a hexagonal shield, shield glowing orange at its limit](10-VoidCannon/Preview.jpg)

A black sun charges and fires a dark volumetric beam into a hexagonal energy shield. Waves run across the cells, the shield heats from blue to orange, cracks and can break apart. Cannon and shield are separate prefabs that also work on their own. On a GTX 1660 SUPER the whole effect adds 1.7–2.3 ms at 1080p in the demo view, more when it fills the picture.

- [Project and setup](10-VoidCannon/README.md) · [한국어 설명서](10-VoidCannon/README_KO.md) · [Unity URP package](10-VoidCannon/Unity/VoidCannon.unitypackage?raw=true) · [Source](10-VoidCannon/Unity/Assets/DOTMOSS/VoidCannon/)
- [Test report in Korean](10-VoidCannon/TEST_REPORT_KO.md) · [Asset license](10-VoidCannon/LICENSE.md)

## 11 · Holy Shield

![Platinum and champagne-gold energy dome hit by violet magic](11-HolyShield/Preview/HolyShield_Main.jpg)

A dome of platinum and champagne-gold plasma with a corona of light. Hits dent it and send waves along its curve, violet magic is purified into gold and stored, and at full energy the shield breaks out in a full activation. On a GTX 1660 SUPER the High preset adds 2.1–2.6 ms at 1080p in the demo view and about 9 ms when it fills the picture under heavy fire.

- [Project and setup](11-HolyShield/README.md) · [Unity URP package](https://github.com/gonutyun-sketch/Stylized-Game-VFX/releases/download/holy-shield-v1.0.0/Dotmoss_HolyShield_1.0.0_URP.unitypackage) · [Release](https://github.com/gonutyun-sketch/Stylized-Game-VFX/releases/tag/holy-shield-v1.0.0) · [Unity project](11-HolyShield/UnityProject/)
- [Manual](11-HolyShield/Documentation/MANUAL.md) · [Test report](11-HolyShield/Documentation/TEST_REPORT.md) · [Asset license](11-HolyShield/LICENSE.md) · [Third-party notices](11-HolyShield/THIRD_PARTY_NOTICES.md)

## 12 · Celestial Judgment — Seven Elements

![Seven aerial seals fire a platinum column into a dark grid](12-CelestialJudgmentSevenElements/Preview/Judgment.jpg)

Seven independently rotating seals gather high above a single point. Their energy flows into a platinum beam and expands across the floor in waves. This silent edition is separate from the sword in project 04.

- [Project and setup](12-CelestialJudgmentSevenElements/README.md) · [Unity project](12-CelestialJudgmentSevenElements/UnityProject/) · [Blender scene](12-CelestialJudgmentSevenElements/Blender/CelestialJudgment.blend)
- [English guide](12-CelestialJudgmentSevenElements/Documentation/UserGuide_EN.pdf) · [한국어 가이드](12-CelestialJudgmentSevenElements/Documentation/UserGuide_KR.pdf) · [API](12-CelestialJudgmentSevenElements/Documentation/API_REFERENCE.md) · [Validation](12-CelestialJudgmentSevenElements/Documentation/VALIDATION_REPORT.md)
- [Asset license](12-CelestialJudgmentSevenElements/LICENSE.md) · [Third-party notices](12-CelestialJudgmentSevenElements/THIRD_PARTY_NOTICES.md)

Use **Code → Download ZIP** to keep the project directories and rendering dependencies together.

## AI-assisted workflow

AI assists with Blender scripting, shader development, iteration, and technical documentation.

## Reuse

Each project's license identifies the files it covers and the conditions for use. The listed game assets require attribution and permit commercial use under the project-specific terms. Consult the linked licenses before reusing any file, including presentation material.

