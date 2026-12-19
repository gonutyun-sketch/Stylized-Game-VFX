# Explosion — distortion guide

The explosion bends the background in three ways:

| Element | When | What it does |
| --- | --- | --- |
| Refraction shockwave | 0.15–0.87 s | A thin, uneven lens band at the edge of an expanding dome pushes the background outward as the blast front passes. |
| Ground ripple | 0.15–0.87 s | A band on the floor follows the ground shockwave and pushes the floor pattern outward. |
| Heat haze | 0.20–2.30 s | A rising, turbulent shimmer around and above the fire. |

None of them draws a visible ring or a coloured edge. All you see is the background moving.

## How it works in Blender

EEVEE has no screen-space refraction that works for transparent, unlit shapes over a volume, so the distortion is done in two steps.

**1. Displacement passes.** Each element is an invisible mesh in its own view layer: `Distortion_Shockwave`, `Distortion_GroundRipple` and `Distortion_Heat`. Its material writes a screen-space displacement vector to the AOV `dist` and renders black. The vector is measured as a fraction of the frame height, so it does not depend on the render resolution.

- **Shockwave.** A UV sphere scaled to `(1 − e^(−6.5·t)) · 6 m · distortion_scale + 0.15 m`, where t is the time since the impact. The band is measured in projected radius (1 at the silhouette), so its width on screen stays even. Noise on the band and on its strength breaks the outline. The strength snaps on at the impact, decays with `distortion_falloff` and is zero by 0.87 s.
- **Ground ripple.** An annulus on the floor that follows the ground shockwave, broken into segments by angular noise.
- **Heat haze.** A coarse shell inflated around the fire puffs, plus a rising plume. Two layers of noise move upward. The part of the haze that covers the flames is removed in the compositor, so only the air around and above them shimmers.

**2. Compositor.** The compositor (`EXP Compositor`):

1. places the Beauty layer over the studio background colour;
2. adds the three `dist` passes;
3. masks the sum where flames are drawn (the Beauty AOV `fx`, feathered), so the fire itself stays sharp;
4. converts the vectors to pixels and displaces the image three times with scales 1.0, 1.045 and 1.09, taking red, green and blue from each. This gives a faint prism split at strong bends;
5. adds a restrained fog glow.

The background, the grid floor and the reflections are therefore really displaced; nothing is painted on top.

## Settings

| Property | Effect |
| --- | --- |
| `distortion_enable` | Turns the shockwave and the ground ripple on or off. |
| `distortion_strength` | Peak displacement. At 1.0 the shockwave moves the background by 3–4 % of the frame height at most. |
| `distortion_width` | Thickness of the refracting band. |
| `distortion_scale` | Final radius of the front. |
| `distortion_noise` | Irregularity of the edge and of the ground ripple. |
| `distortion_falloff` | How fast the front weakens. |
| `heat_enable`, `heat_strength`, `heat_scale`, `heat_noise`, `heat_duration` | The same controls for the heat haze. |

## Checking it

The `VALIDATION` collection holds a high-contrast grid wall and floor with their own camera (`Test_Camera`) and light. It is excluded from the Beauty view layer. To check the refraction:

1. In the Beauty view layer, include `VALIDATION` and set `Test_Camera` as the active camera.
2. Render frames 24–40. The straight grid lines bend where the front passes.
3. Set `distortion_enable` off and render the same frame: the lines are straight again.

[VALIDATION.md](VALIDATION.md) lists the measured pixel differences.

## Limits

- The bending only appears in a final render or in the viewport compositor, not in the plain Rendered viewport.
- Because it is a screen-space effect, it can only move what is on screen. Near the frame border the background is clamped.
- It does not bend objects in front of the explosion differently from objects behind it.

## In Unity

The Unity version samples the URP opaque texture (`_CameraOpaqueTexture`) in `ExplosionDistortion.shader` and offsets the lookup with a tileable normal map (`EXP_Distortion_Normal.png`). The shockwave dome, the ground ripple and the heat-haze particles use the same shader in three modes. The renderer asset must have **Opaque Texture** turned on; the sample's pipeline asset does this. Distortion only bends opaque geometry, because the opaque texture is captured before transparent objects are drawn. See [UNITY_GUIDE.md](UNITY_GUIDE.md).
