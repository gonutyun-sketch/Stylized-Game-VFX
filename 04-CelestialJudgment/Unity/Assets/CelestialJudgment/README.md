# Celestial Judgment – Unity URP

A giant sword of light forms high above, falls, strikes the ground, sends out a shockwave and breaks into light. 6 seconds, real 3D geometry and shaders. No video, flipbook or external image is used.

Built and checked with Unity 6000.6.6f1 and URP 17.6 on Windows (Direct3D 12). Other versions and platforms have not been tested.

## Use
1. Copy the `CelestialJudgment` folder into the `Assets` folder of a URP project.
2. In the URP asset, switch on **Depth Texture** and **HDR**. The bright core of the pillar needs the depth texture. 4x MSAA keeps the thin ground lines whole.
3. Drop `CelestialJudgment.prefab` on the ground. The sword strikes the prefab's origin. Allow about 22 units of height.
4. Or open `Demo/CelestialJudgment_Demo.unity` and press Play.

## Control
| Field | What it does |
|---|---|
| Play On Enable, Loop, Speed | Playback |
| Aftermath Duration | Stretches everything after the impact; the fall keeps its weight |
| Size, Brightness | Overall scale and light |
| Highlight Control | Keeps detail where layers overlap. Raise it toward 1 in bright scenes |
| Recolour, Warm, Cool | Replaces gold and sky blue, lights included |
| Dynamic Lights, Light Intensity | Real lights on the surroundings |
| Quality | Low, Medium, High |
| Layers | 12 switches: core, aura, veils, seal, streams, trail, flash, pillar, shockwave, fragments, residue, lights |
| On Impact, On Finished | Events for sound, camera shake or your own damage code |

```csharp
fx.Play();          // from the start
fx.Seek(2.35f);     // one moment, in seconds
fx.Pause(); fx.Resume();
fx.ResetEffect();   // stop and hide; the same instance can be reused
float d = fx.SuggestedDim;   // 0..1, how far your scene could darken; optional
```

## Quality levels
| | High | Medium | Low |
|---|---|---|---|
| Draw calls at the busiest frame | 68 | 61 | 49 |
| Triangles at the busiest frame | 148,902 | 140,358 | 110,506 |
| Noise octaves | all | one fewer | two fewer |
| Pillar core steps | 16 | 9 | off |
| Real-time lights | 5 | 3 | 1 |

The shader level is one global switch, so all instances share it.

## Measured cost
GTX 1660 SUPER, i5-9400F, 1920x1080, Direct3D 12, development build, 4x MSAA, SMAA and bloom on. GPU milliseconds for the whole frame; the same scene without the effect is the first row.

| Game camera | median | 95 % | 99 % |
|---|---|---|---|
| No effect | 0.73 | 0.74 | 0.75 |
| High | 1.71 | 3.52 | 4.00 |
| Medium | 1.20 | 2.06 | 2.48 |
| Low | 1.01 | 1.62 | 1.90 |
| Three at once, High | 3.13 | 7.26 | 8.30 |

Script: 0.03 ms per update, no managed allocation. The demo scene is nearly empty; a closer camera covers more pixels and costs more.

## Known limits
- Light is mostly additive: it reads best on dark or mid-tone surroundings.
- The ground light assumes a flat floor. On uneven ground, switch layer 4 off.
- Screen distortion from the Blender film is not included.
- The last 0.7 seconds are faint by design.

## License
Celestial Judgment Asset License v1.0, see `LICENSE.md` in this folder. Credit: Celestial Judgment — Painterly 3D.
