# 04 · Celestial Judgment

**Stylized Game VFX 004 · Painterly 3D**

![Celestial Judgment shown as a Blender wireframe above the rendered shockwave](Preview.jpg)

A giant sword of light forms in the sky, falls, strikes the ground and breaks into light. Split crystal blades, a script of light cut into the floor, travelling shockwaves and keyed fragments carry the six-second cast. The same meshes, shaders and timing run in Blender and in real time in Unity URP.

- [Blender scene](CelestialJudgment.blend?raw=true) · [Source scripts](Source/) · [Unity assets](Unity/Assets/CelestialJudgment/)
- [Illustrated PDF guide](CelestialJudgment_Guide.pdf) · [English guide](Guide_EN.md) · [한국어 가이드](Guide_KO.md)
- [Asset license](LICENSE.md) · [Third-party notices](THIRD_PARTY_NOTICES.md) · [License audit](LICENSE_AUDIT_REPORT.md) · [Validation report](VALIDATION_REPORT.md)

**Blender:** open the scene in Blender 5.2.2 LTS and play frames 0–359 at 60 fps. Frame 165 shows the shockwave.

**Unity:** copy `Unity/Assets/CelestialJudgment` and its `.meta` file into the `Assets` folder of a URP project. Enable Depth Texture and HDR in the URP asset, then open the demo scene. Size, color, speed, quality and twelve layers can be changed in the Inspector.

Tested with Unity 6000.6.6f1 and URP 17.6 on Windows with Direct3D 12. Other versions, platforms and engines are untested. Measured performance is in the [validation report](VALIDATION_REPORT.md).

AI assisted with coding, procedural design, iteration, testing and documentation. No external models, textures or images are used. The Blender scripts are GPL-3.0-or-later. The asset license covers the rest and allows commercial project use and free redistribution with credit.
