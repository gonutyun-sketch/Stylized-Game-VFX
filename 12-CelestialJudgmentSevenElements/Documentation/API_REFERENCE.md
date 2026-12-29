# CelestialJudgment · C# API

Use namespace `Dotmoss.Seven`, assembly `Dotmoss.Seven`. Reference it from any consuming assembly definition. Connect a prefab instance to the field below. Turn off **Play On Enable** for manual control.

```csharp
using UnityEngine;
using Dotmoss.Seven;

public sealed class SpellTrigger : MonoBehaviour
{
    [SerializeField] CelestialJudgment effect;

    public void Begin()
    {
        effect.SetQuality(CelestialJudgment.Tier.Medium);
        effect.SetCircleCount(7);
        effect.SetElementColor(4, new Color(0.03f, 0.8f, 0.35f));
        effect.SetScale(0.8f);
        effect.SetIntensity(1.1f);
        effect.Charge();
    }

    public void Release() => effect.Cast();
    public void Cancel() => effect.Stop();
}
```

| Public method | Behavior |
| --- | --- |
| `Play()` | Restart the selected part from zero. No end callback for an interrupted run. |
| `Charge()` | Full holds just before the rest interval until Cast. Other parts play once per run. |
| `Cast()` | Full jumps to discharge immediately, starting a new sequence if idle or already fired. Other parts restart. |
| `Stop()` | Clear playback, time, light and offset. Send onEnd once if active. |
| `ResetEffect()` | Same cleanup without callbacks. Settings including paused and loop persist. |
| `SetIntensity(float)`, `SetScale(float)` | Set brightness and effectScale. Use positive uniform transform scale. |
| `SetCircleCount(int)` | Clamp to 1–24. MagicCircle draws one. Beam and Impact ignore seal count. |
| `SetElementColor(int, Color)` | Index 0–6 in Fire, Holy, Lightning, Frost, Nature, Void, Origin order. Invalid indices ignored. RGB clamped, alpha set to one. |
| `SetQuality(CelestialJudgment.Tier)` | Low, Medium or High. Invalid values select Medium. |
| `Seek(float)` | Set seconds without callbacks, clear hold. At length, reset. Set paused first to inspect a fixed time. |
| `Validate()` | Clamp serialized values and repair palette size. Runs on validation and during playback. |

## Signals and integration

Four parameterless UnityEvents are available in the Inspector. Full emits **onCharge** at start, **onCast** on discharge, **onPeak** at ground contact 0.15 s later, then **onEnd** at finish or Stop. Beam emits cast then peak. Impact emits both immediately. Charge and MagicCircle only begin and end. Disable and ResetEffect clear silently. Loop restarts after natural completion. Use onPeak for gameplay timing and your own hit detection.

Read Playing, Holding, Elapsed, Count, CastTime, HitTime, Length, ShakeOffset and Span(seconds). Palette() returns a fresh default color array. ShakeOffset is a transient additive world-space suggestion. When shake is enabled, add it once to the camera rig's freshly computed position after the effect updates. Never accumulate offsets. The component never looks up a camera. Only the demo driver moves its assigned rig.

## Inspector limits

| Group | Field and allowed values |
| --- | --- |
| Array | circleCount 1–24, elements 7 RGB slots repeated cyclically, radius 0.2–40, height 2–100, spacing 0.01–10, rotationSpeed −5 to 5 |
| Timing | creationSpeed 0.25–5, chargeTime 0.25–30 s, convergenceSpeed 0.25–4, duration 0.25–60 s |
| Beam and waves | beamWidth 0.05–5, brightness 0–8, plasma 0–4, waveRadius 0.5–80 |
| Environment | distortion and distortionStrength 0–2, particleDensity 0–2, lightIntensity 0–8, shake and shakeStrength 0–2 |
| Instance | effectScale 0.01–100, part, quality, playOnEnable, loop, paused |

Local +Y points skyward. The initial span is capped at 29.8% of height and contracts to 73.4% of that span. Small spacing and high counts can obscure fine details. At defaults the Full cast is at 7 s, contact at 7.15 s and end at 12 s. Cast time is 2.5 / creationSpeed + chargeTime + 0.2. The tail lasts 2.5 s. Charge and MagicCircle have no sustained beam interval. Keep shared mesh, texture, material and light references assigned. Reuse instances with Play and Stop. No transient mesh, material or particle GameObject is created for each cast.
