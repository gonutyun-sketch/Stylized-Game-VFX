# 11 · HOLY SHIELD

**Dotmoss · Unity 6 URP · real-time VFX asset**

![Platinum and champagne-gold energy shield under attack from violet magic](Preview/HolyShield_Main.jpg)

A dome of platinum and champagne-gold energy. It streams while it rests, answers every hit where it lands, turns hostile magic into its own energy and finally breaks out in a full activation. One prefab, one component, no texture but a small noise volume. All pictures on this page are real-time renders from Unity.

[**Download the Unity package**](https://github.com/gonutyun-sketch/Stylized-Game-VFX/releases/download/holy-shield-v1.0.0/Dotmoss_HolyShield_1.0.0_URP.unitypackage) · [Release page](https://github.com/gonutyun-sketch/Stylized-Game-VFX/releases/tag/holy-shield-v1.0.0) · [Unity project](UnityProject/) · [Manual](Documentation/MANUAL.md) · [Test report](Documentation/TEST_REPORT.md) · [Asset license](LICENSE.md)

| | |
| --- | --- |
| ![Shield at rest](Preview/01_Rest.jpg) At rest | ![A violet hit spreads over the surface](Preview/02_Impact.jpg) Impact |
| ![Many hits at once](Preview/03_Purification.jpg) Several hits, being purified | ![Full activation](Preview/04_Overdrive.jpg) Full activation (Overdrive) |

## Features

- **Three layers and a corona**, each can be switched off: racing outer skins with small discharges, a mantle of folded plasma, quiet upright veils inside, irregular streamers on the outline. What stands inside stays visible.
- **Impacts** with position, direction, strength, size, colour and duration: flash, dent that swings back, a wave along the curvature, foreign magic that spreads, fragments. Up to 32 at the same time, also while the shield moves, turns or changes size.
- **Divine Purification**: absorbed magic turns gold from the point of impact outwards and fills an energy value that you can read and write.
- **Overdrive** at full energy or by call: gathering, outburst, radiant wave, long corona, golden motes, settling.
- Dome or sphere, any height, every colour, five prefabs, three quality presets.
- C# API and events. No connection to any health, damage or character system.
- Completely silent: the asset contains no sound and no audio component.

## Requirements

- Unity 6 with the **Universal Render Pipeline 17** and the Universal Renderer. The Built-in pipeline, HDRP and the 2D Renderer are not supported.
- **HDR** on in the URP asset (the default). Bloom is recommended; the demo uses threshold 0.95 and intensity 0.55.
- Nothing else has to be switched on. The effect asks for the depth texture by itself, only while a shield is there.

Tested with Unity 6000.6.6f1 and URP 17.6.0 on Windows with Direct3D 12 and Direct3D 11. Other Unity versions, other platforms, mobile, WebGL and VR have **not** been tested.

## Install

1. Download [`Dotmoss_HolyShield_1.0.0_URP.unitypackage`](https://github.com/gonutyun-sketch/Stylized-Game-VFX/releases/download/holy-shield-v1.0.0/Dotmoss_HolyShield_1.0.0_URP.unitypackage).
2. In your URP project: *Assets > Import Package > Custom Package*.
3. Open `Assets/Dotmoss/HolyShield/Demo/HolyShield_Demo` and press Play, or drag a prefab from `Assets/Dotmoss/HolyShield/Prefabs` into your scene.

To look at the whole project instead, open the folder [`UnityProject`](UnityProject/) with Unity 6000.6.6f1.

## Prefabs

| Prefab | Use |
| --- | --- |
| `HolyShield_Default` | Medium quality with every feature, 16 impacts. Start here. |
| `HolyShield_Low` | Weak hardware or many shields: 8 impacts, no orbits, discharges or light |
| `HolyShield_Medium` | As Default, but limited to 12 impacts and without light |
| `HolyShield_High` | Finest detail, 32 impacts, more particles |
| `HolyShield_Overdrive` | High, starts with a full activation |

The pivot of the dome is on the ground, the pivot of the sphere is its centre. *GameObject > Effects > Dotmoss Holy Shield* creates one, too.

## From code

```csharp
using Dotmoss.HolyShield;

public HolyShieldController shield;

shield.ActivateShield();
shield.RegisterImpact(hit.point, bullet.forward, 0.6f);      // strength 1 is a heavy blow
shield.RegisterImpact(new ShieldImpact {
    position = hit.point, direction = bullet.forward, strength = 1.2f,
    radius = 1.5f, color = Color.red, duration = 2f });      // everything after strength is optional

shield.ActivatePurification();
shield.SetEnergy(0.5f);
float energy = shield.GetEnergy();                           // 0 .. 1
shield.ActivateOverdrive();

shield.SetShieldColor(Color.white, new Color(0.5f, 0.8f, 1f));
shield.SetShieldScale(5f);                                   // radius
shield.SetQualityPreset(ShieldQuality.Medium);
shield.ResetShield();
shield.DeactivateShield();

shield.Impacted += (s, impact) => { };
shield.Purified += (s, gained) => { };
shield.OverdriveStarted += s => { };

// projectiles without colliders
if (shield.Raycast(ray, out Vector3 point, out Vector3 normal, distance)) shield.RegisterImpact(point, ray.direction, 0.5f);
```

With physics: add **Holy Shield Collider** and a collider to the shield; everything that touches it becomes an impact. The same events are in the Inspector as UnityEvents. All settings are described in the [manual](Documentation/MANUAL.md).

## Quality presets

| | Low | Medium | High |
| --- | --- | --- | --- |
| Outer skins | 1 | 2 | 3 |
| Steps through the plasma, per side | 1 | 12 | 24 |
| Fine folding, fine corona rays | no | no | yes |
| Impacts at most | 8 | 16 | 32 |
| Particles | 35 % | 70 % | 100 % |

Steps, particles and orbits are reduced further when the shield is small in the picture. A shield that no camera sees is not updated on the graphics card.

## The demo scene

![Demo scene with its control panel](Preview/05_Demo.jpg)

Buttons and sliders for activation, impacts from every side, strength, continuous fire, purification, energy, full activation, colour, size, form and quality, with a frame rate display and an automatic run. Drag to orbit, wheel to zoom, click the shield to hit it. A Windows build is attached to the [release](https://github.com/gonutyun-sketch/Stylized-Game-VFX/releases/tag/holy-shield-v1.0.0).

## Performance

Average frames per second of the whole demo scene in a Windows release build, drawn at 1920 × 1080 with MSAA 4x, HDR and bloom, no V-Sync. GeForce GTX 1660 SUPER, Core i5-9400F, Direct3D 12, URP Forward (default renderer). In brackets: what the shield adds to a frame.

| Situation | Low | Medium | High |
| --- | --- | --- | --- |
| At rest | 545 (+0.5 ms) | 429 (+1.0 ms) | 287 (+2.1 ms) |
| 10 impacts per second | 529 (+0.5 ms) | 362 (+1.4 ms) | 251 (+2.6 ms) |
| Full activation and 10 impacts per second | 563 (+0.4 ms) | 364 (+1.4 ms) | 251 (+2.6 ms) |
| The same, close-up, the shield fills the picture | 342 (+1.6 ms) | 157 (+5.0 ms) | 96 (+9.0 ms) |

The scene without the shield ran at 739 FPS (1.35 ms). In the heaviest case the slowest 1 % of frames on High still ran at 87 FPS. Measured for 2.6 seconds per case on one computer, drawn into a 1920 × 1080 target; differences of a few tenths of a millisecond are noise. Your scene and hardware will give other numbers. The scripts allocate no memory per frame (covered by a test). Registering an impact allocates nothing either unless your own event handlers do.

## Blender film and Unity version

The design comes from the Blender film *HOLY SHIELD V3.3*. The formulas for plasma, corona, dents and purification were carried over, but this is a separate real-time effect and not an import of the film.

- The film marches the plasma in many small steps; the real-time version uses at most 24 per side and softer folds.
- City, canyon, water, reflections and the large violet attacks of the film are not included. The demo has a plain test stage and small bolts.
- The shield does not refract the background and lights its surroundings with one point light instead of real light transport.
- The corona is a flat ring that always faces the camera.

## Known limitations

- Shaders are written in HLSL. There is no Shader Graph version.
- Transparent objects inside or in front of the shield are sorted by their centres, as usual in URP, so they can appear on the wrong side.
- Without the Universal Renderer (no depth texture) the shield still draws, but does not stand correctly between objects and vanishes when the camera is inside.
- The corona is hidden while the camera is inside the shield.
- Cost follows the share of the picture that the shield covers. For a camera close to the surface use Medium or Low.
- Two shields that overlap are blended one after the other; they do not react to each other.

## License

[HOLY SHIELD Asset License v1.0](LICENSE.md): free for personal and commercial projects with credit; not for resale as an asset. No third-party files, see [third-party notices](THIRD_PARTY_NOTICES.md). Made with AI assistance.
