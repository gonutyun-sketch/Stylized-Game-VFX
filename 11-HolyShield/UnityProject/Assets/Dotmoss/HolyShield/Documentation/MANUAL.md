# HOLY SHIELD: manual

## Settings

| Category | Setting | What it does |
| --- | --- | --- |
| General | Quality | Low, Medium, High |
| | Activate On Enable | builds up as soon as the object is enabled |
| | Overdrive On Enable, Start Energy | start with a full activation, start with stored energy |
| Shape | Form | Dome (pivot on the ground) or Sphere (pivot in the centre) |
| | Radius | horizontal radius; the scale of the object works as well |
| | Dome Height | 1 round, less flat, more tall |
| | Dome Lift | how far the centre lies above the ground: 0 half a ball, 0.4 bulging |
| Colour and Light | Base, Secondary, Purified Color | dense energy, thin energy, purified energy |
| | Attack Color | for impacts without their own colour |
| | Opacity, Emission | visibility, brightness |
| Layers | Outer, Middle, Inner, Corona, Orbits, Discharges, Light | each part on or off |
| | Light Intensity | strength of the point light |
| Surface | Plasma Density | how much matter the mantle holds |
| | Flow Speed | speed of the circulation |
| | Noise Strength | folding and movement of the surface |
| | Activation, Deactivation Time | seconds to build up and to dissolve |
| Impacts | Wave Speed, Wave Range | the wave across the surface; range 1 runs around the whole shield |
| | Deformation, Recovery Speed | depth of the dent, how fast it swings back |
| | Duration | seconds until an impact is gone |
| | Maximum | impacts at the same time; the faintest makes room for a new one |
| Corona | Size, Density | length of the streamers, how closely they stand |
| Divine Purification | Enabled | absorbed magic turns into energy |
| | Energy Per Impact | yield of an impact of strength 1 |
| | Absorption Speed, Energy Decay | how fast energy arrives, how much is lost per second |
| | Reinforcement | how much stored energy strengthens the look |
| Overdrive | Automatic | starts by itself at full energy |
| | Consume Energy | energy runs down while it lasts |
| | Duration, Intensity, Size, Color | of the full activation |
| Particles | Amount, Ambient | amount of all particles, motes at rest |
| Events | | UnityEvents for activation, deactivation, impact, purification, energy, overdrive |

Values out of range are corrected, also when they come from code (`Sanitize()` runs after changes in the Inspector; call it yourself after writing shape values directly).

## API

| Member | |
| --- | --- |
| `ActivateShield()` `DeactivateShield()` `ToggleShield()` | build up, dissolve |
| `RegisterImpact(position, direction, strength)` `RegisterImpact(ShieldImpact)` | a hit in world space; returns false while the shield is off |
| `SetShieldColor(base, secondary)` `SetShieldColor(base, secondary, purified)` `SetShieldColor(color)` | the shield alone, with the purified energy, or one colour for everything |
| `SetShieldScale(radius)` | radius in units of the object |
| `SetEnergy(value)` `AddEnergy(value)` `GetEnergy()` | 0 to 1 |
| `ActivatePurification()` `DeactivatePurification()` | |
| `ActivateOverdrive()` | returns false if the shield is off or already there |
| `ResetShield()` | no impacts, no energy, no overdrive |
| `SetQualityPreset(ShieldQuality)` `Quality` | |
| `State` `IsActive` `IsOverdrive` `IsPurifying` `Presence` `ActiveImpacts` `Center` | read only |
| `Raycast(ray, out point, out normal, maxDistance)` | where a ray meets the shield, without collider |
| `SurfacePoint(direction)` | point of the surface in a direction seen from the centre |
| `Activated` `Deactivated` `Impacted` `Purified` `EnergyChanged` `OverdriveStarted` `OverdriveEnded` | C# events |

## How it is built

- **Body**: one draw call for all three layers. The shader cuts the view ray with the dented shell, marches the plasma between shell and mantle on both sides and stops at the depth of the scene.
- **Impact map**: three small textures (192 × 192, half float) hold wave, dent, foreign magic and purification for every direction. They are written once per frame while impacts are alive and exist only while they are needed. That is why many impacts cost nearly the same as one.
- **Corona**: a ring that faces the camera. **Orbits**: two thin strips.
- **Particles**: four particle systems with fixed pools; nothing is created at run time.
- Values reach the shaders through a MaterialPropertyBlock. Materials are shared and never copied.

## Tests

*Window > General > Test Runner* shows the EditMode and PlayMode tests of the package. They need the Unity Test Framework and are ignored without it.
