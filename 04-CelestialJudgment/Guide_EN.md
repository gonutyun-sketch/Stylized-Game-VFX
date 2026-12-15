# Celestial Judgment – Production Guide

**Stylized Game VFX 004 · Painterly 3D** · Blender 5.2.2 LTS · Unity 6000.6.6f1, URP 17.6

![Final frame at the shockwave: Blender viewport above, rendered effect below](Preview.jpg)

## 1. The project

A giant sword of light forms high above the ground, falls, strikes, releases a shockwave and breaks into light. The effect lasts 6 seconds: 360 frames at 60 fps. It exists twice: as an editable Blender scene, and as a Unity URP prefab that runs the same meshes, shaders and timing in real time.

## 2. Art direction

- **The sword is light, not metal.** Two separate crystal halves hang beside a bright core. The gap between them keeps the silhouette readable when everything glows.
- **Shape before bloom.** Bloom is small. Density, edges and facets carry the look.
- **One clear direction.** The energy falls straight down, then runs straight outward.
- **Dark space is part of the design.** A clear zone around the blade stops the pillar from swallowing it.

![Formation, raised, fall, contact, shockwave, peak, break-up, residue](Screenshots/Timeline_Frames.jpg)

*Frames 60, 112, 134, 142, 148, 165, 190 and 240 of the final render.*

## 3. Color palette

| Role | Color |
| --- | --- |
| Hot core | `#FFF6D6`, `#FFFDF4` |
| Gold body | `#F5CB68` |
| Amber depth | `#D99A35` |
| Bronze shadow | `#93622C` |
| Sky-blue counter color | `#B9D5F5` |

Gold marks density. Sky blue marks thin edges and air. Near-white stays at the core and the contact point.

## 4. Layer structure

| # | Layer | Purpose |
| --- | --- | --- |
| 1 | Divine Core | Crystal halves, core, guard, grip |
| 2 | Blade Aura | Great blade of light and quiet shell around the sword |
| 3 | Celestial Veils | Sheets of light during the gathering |
| 4 | Ground Seal | Script cut into the floor |
| 5 | Energy Streams | Currents feeding the sword |
| 6 | Descent Trail | Wake, compressed air, afterimages |
| 7 | Impact Flash | First frames of contact |
| 8 | Light Pillar | Sheets and volume above the contact |
| 9 | Ground Shockwave | Travelling fronts and pressure shell |
| 10 | Divine Fragments | Crystal splinters |
| 11 | Residual Energy | Slow light after the break-up |
| 12 | Dynamic Lighting | Real lamps |

The Blender collections and the Unity layer switches use the same twelve names.

## 5. Modeling the sword

`forms.py` computes every vertex. `width(s)` gives the blade outline along its length and `gap(s)` gives the space between the halves. `half_blade()` builds one side and `mirror()` makes the other. To change the silhouette, edit the number pairs in `width` and rebuild.

![Wireframe of the sword in the Blender viewport](Screenshots/Wireframe_Sword.jpg)

The guard is one scythe-like plane per side (`mantle()`), with a hard lower edge and light thinning out above.

## 6. The ground seal

`motif()` in `energy.py` builds split blades of light that run out from the contact, each with barbs peeling away. It is real geometry, not a texture, and no circle closes it. Vertical planes (`fins()`) stand on the rays.

![Wireframe of the ground wave and seal](Screenshots/Wireframe_Seal.jpg)

## 7. Energy shaders

The energy materials mix an emission with a transparent part. The emission adds light. The transparent part sets how much of the background is held back, so bright layers stay readable on top of each other. The blade shader samples flowing noise at three depths behind the surface: thin areas turn cool, dense areas turn ivory.

![Blade material: the end of the node tree](Screenshots/Nodes_Blade.jpg)

## 8. Wave shader

The ground wave uses two color ramps, gold and sky blue, mixed by a value that each object can animate. The moving shape comes from Geometry Nodes: radius, crest and overhang vary around the circle and keep changing while the front runs.

![Ground Wave material](Screenshots/Nodes_Wave.jpg)

![Wave geometry node group, full tree](Screenshots/GeometryNodes_Wave.jpg)

## 9. The gathering

Frames 0–117. Blade halves swing in from the sides and close on the core. Each part has a `dissolve` property that runs from 1 to 0 with a bright border, so nothing pops into view. `gain` starts above 1 and settles, which makes each part arrive hot.

## 10. Descent and impact

The sword is released at frame 117 and touches the ground at frame 141, 24 frames later. The fall accelerates until contact and has no ease-out. The blade narrows and stretches just before the hit, then squashes and settles. The camera rushes in with the fall and jolts after contact.

![Dope Sheet with the seven timeline markers](Screenshots/Timeline_Blender.jpg)

| Marker | Frame | Time |
| --- | --- | --- |
| Summoning | 0 | 0.00 s |
| Formation in the sky | 18 | 0.30 s |
| Raise | 82 | 1.37 s |
| Heavenly descent | 117 | 1.95 s |
| Impact | 141 | 2.35 s |
| Break-up | 173 | 2.88 s |
| Residue | 236 | 3.93 s |

![Wireframe during the shockwave](Screenshots/Wireframe_Impact.jpg)

## 11. Crystal fragments

The particles need no simulation cache. `burst()` in `rigs.py` calculates each position directly from time:

`p = p0 + v(1 - exp(-kT))/k + lift·T²/2`, plus a swirl around the vertical axis.

Any frame can be opened directly and the result is always the same. Large pieces are few and leave early; small pieces are many and spread wider.

![Particle node group](Screenshots/GeometryNodes_Particles.jpg)

## 12. Dynamic lighting

Five lamps follow the action: sword, impact, sky rim, pillar and ground glow. The impact lamp jumps to its peak within one or two frames and falls quickly. A cool area light from behind keeps gold from flooding the picture. The energy objects cast no shadows, because light should not block light.

## 13. Working in Blender

1. Open `CelestialJudgment.blend` in Blender 5.2.2 LTS. Other versions are untested.
2. Press Space to play, or jump between the timeline markers.
3. Switch the viewport to Rendered to see EEVEE materials.

To rebuild the scene from the scripts, run this inside `Source/`:

```
blender -b --factory-startup -P build.py -- MyScene.blend
```

| File | Content |
| --- | --- |
| `build.py` | Scene assembly and all animation |
| `forms.py`, `energy.py` | Meshes; energy materials and the final grade |
| `materials.py`, `nodes.py` | Crystal materials; node helpers and palette |
| `rigs.py`, `anim.py` | Geometry Nodes systems; keyframe helpers |
| `stage.py` | Camera, floor, scene settings |
| `final.py`, `upper.py` | Render of the effect; capture of the viewport panel |
| `export_unity.py` | Exports meshes, timing and translated shaders |

The final picture has two panels of 1080×960. The lower one was rendered with EEVEE at 64 samples. The upper one is the live Blender viewport. Nothing was upscaled.

## 14. Installing in Unity

Verified with Unity 6000.6.6f1 and URP 17.6 on Windows with Direct3D 12.

1. Create or open a URP project.
2. Copy `Unity/Assets/CelestialJudgment` and `CelestialJudgment.meta` into your project's `Assets` folder. Keep the `.meta` files.
3. In the URP asset, enable **Depth Texture** and **HDR**. 4x MSAA is recommended for the thin ground lines.
4. Open `Demo/CelestialJudgment_Demo.unity` and press Play.

![Unity Game view in Play mode](Screenshots/Unity_Game.jpg)

## 15. Using the prefab

Place `CelestialJudgment.prefab` on the ground. The sword strikes the prefab's origin and needs about 22 units of height.

```csharp
using CelestialJudgment;

public CelestialJudgmentVFX fx;

void Cast()  { fx.Play(); }        // from the start
void Stop()  { fx.ResetEffect(); } // stop and hide; reuse the same instance
void Peek()  { fx.Seek(2.35f); }   // jump to the impact, in seconds
```

`On Impact` fires once at contact. Use it for damage, sound or camera shake. `On Finished` fires at the end. `SuggestedDim` gives a value from 0 to 1 if you want the scene to darken.

![Inspector of the component](Screenshots/Unity_Inspector.jpg)

## 16. Changing color, size and speed

| Field | Result |
| --- | --- |
| Size | Scales the whole effect, lights included |
| Speed | Playback rate |
| Aftermath Duration | Stretches only the part after the impact, so the fall keeps its weight |
| Recolour, Warm Colour, Cool Colour | Replace gold and sky blue, lights included |
| Brightness, Highlight Control | Overall light; detail where layers overlap. Raise Highlight Control in bright scenes |
| Layers | Twelve switches, one per layer |

## 17. Performance

Measured in a Windows development build: GTX 1660 SUPER, i5-9400F, 16 GB RAM, 1920×1080, Direct3D 12, 4x MSAA, SMAA and bloom. GPU time for the whole frame in milliseconds, game camera:

| Setting | Median | 95 % | 99 % | Draw calls (max) | Triangles (max) |
| --- | --- | --- | --- | --- | --- |
| No effect | 0.73 | 0.74 | 0.75 | – | – |
| High | 1.71 | 3.52 | 4.00 | 68 | 148,902 |
| Medium | 1.20 | 2.06 | 2.48 | 61 | 140,358 |
| Low | 1.01 | 1.62 | 1.90 | 49 | 110,506 |
| Three at once, High | 3.13 | 7.26 | 8.30 | – | – |

The script takes about 0.03 ms per update and allocates no managed memory. The test scene is nearly empty, and a closer camera costs more. To save time, lower Quality first, then turn off dynamic lights or single layers.

## 18. Known limits

- Other Unity versions, graphics APIs, mobile, VR, Unreal and Godot are untested.
- Built-in Render Pipeline and HDRP are not supported.
- The light is mostly additive and reads best on dark or mid-tone surroundings.
- The ground light assumes a flat floor. On uneven ground, turn off the Ground Seal layer.
- Unity does not include the screen distortion of the Blender render.
- The quality level is one global switch shared by all instances.

## 19. Copyright and license

Blender scripts (`Source/*.py`) use GPL-3.0-or-later. The Blender scene, Unity assets, guides and pictures use the Celestial Judgment Asset License v1.0. It allows commercial use in games and free redistribution with credit. Selling the asset by itself is not allowed. See [LICENSE.md](LICENSE.md) and [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

Credit line: **Celestial Judgment — Painterly 3D**

AI (Claude) assisted with code, procedural design, iteration, testing and documentation. No external models, textures, images or video are used.
