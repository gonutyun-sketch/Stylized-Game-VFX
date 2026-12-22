# 10 · VOID CANNON

**Dotmoss · Unity 6 URP · [한국어](README_KO.md)**

![Black sun charging, dark beam hitting a blue hexagonal shield, shield glowing orange at its limit](Preview.jpg)

A black sun charges, fires a dark beam and burns into a hexagonal shield until it glows red. Two prefabs, no particle systems, no flipbooks: everything is computed in shaders from a few numbers per frame. All pictures are real-time renders from Unity.

[Download the Unity package](Unity/VoidCannon.unitypackage?raw=true) · [Browse the source](Unity/Assets/DOTMOSS/VoidCannon/) · [Test report in Korean](TEST_REPORT_KO.md) · [Asset license](LICENSE.md)

## Requirements

- Unity 6 with the **Universal Render Pipeline 17** (Universal Renderer). Built-in pipeline, HDRP and the 2D Renderer are not supported.
- **HDR** on in the URP asset (the default). Bloom around threshold 1.0–1.1 and intensity 0.2–0.3 fits best.
- Nothing else has to be switched on. The effect asks for the depth and colour of the scene by itself, only while it is visible.

Tested with Unity 6000.6.6f1 and URP 17.6 on Windows with Direct3D 12 (Forward, Forward+ and Deferred+). Other Unity versions, macOS, consoles, mobile, WebGL and VR have **not** been tested.

## Start

1. Import [`VoidCannon.unitypackage`](Unity/VoidCannon.unitypackage?raw=true) (Assets > Import Package > Custom Package).
2. Open `Assets/DOTMOSS/VoidCannon/Demo/VoidCannon_Demo` and press Play. The buttons at the top left switch the sequence off and let you fire by hand. Without Play, drag **Preview** on the object *Demo* to look at any moment.

In your own scene:

1. Drag `Prefabs/VoidCannon` into the scene. The blue arrow is the direction of the beam; or set **Target** and it aims by itself.
2. Drag `Prefabs/VoidShield` onto the object to protect and press **Fit around the parent object**.
3. Press **Charge and fire** in the Inspector. This works without play mode, too (silently).

The beam stops at shields and at colliders. Scale the object to scale the effect. Set **Ground** to your floor so that sparks do not fall through it.

## From code

```csharp
using DOTMOSS.VoidCannon;

public VoidCannon cannon;
public VoidShield shield;

cannon.target = enemy;
cannon.Play();                              // charge, then fire
cannon.Pulse(1.2f);                         // a surge of energy runs down the beam
cannon.Stop();                              // the beam runs out
float damage = cannon.ContactEnergy * 50f * Time.deltaTime;

shield.Hit(hit.point, 0.3f);                // a bullet; 1 is a heavy blow
shield.onLimit.AddListener(shield.Break);   // or tick "Break At Limit"

// bullets without colliders
foreach (var s in VoidShield.Active)
    if (s.Raycast(ray, out float distance, out Vector3 normal)) s.Hit(ray.GetPoint(distance), 0.3f);
```

| VoidCannon | |
| --- | --- |
| `Play()` `Charge()` `Fire()` | charge and fire · charge and wait · fire at once |
| `Pulse(strength)` `Stop()` `Clear()` | surge · shut down · remove at once |
| `Phase` `Charge01` `Energy` `ContactEnergy` | state right now, for damage, UI or camera shake |
| `HitPoint` `HitNormal` `HitShield` `HitCollider` | what the beam touches |
| `onFire` `onContact` `onStop` | events |

| VoidShield | |
| --- | --- |
| `Hit(point, strength)` | a single hit |
| `Break()` `Restore()` | the cells fly apart · back to new |
| `Heat` `Presence` `IsBroken` | 0 calm … 1 limit (can be set) · 0 invisible … 1 visible |
| `onActivate` `onHit` `onLimit` `onBreak` | events |

## Settings that matter most

| Where | Setting | Effect |
| --- | --- | --- |
| Cannon | Charge Time, Fire Time, Loop | 0 seconds of fire time: until `Stop()` |
| | Power | thickness and energy of the beam |
| | Quality | Low, Medium, High; see below |
| Shield | Size, Squareness | 2 is a ball, 5 a soft box, 10 nearly a box |
| | Capacity, Cooling Time | seconds of beam until the limit, seconds to cool down |
| | Rest Visibility | 0: invisible until something hits it |
| | Break At Limit, Restore After | the shield falls apart and comes back |
| Both | Distortion, Lights, Particles/Embers | can be switched off one by one |

**Other colours:** change Core Light, Inner Glow and Outer Glow in the materials *VC Beam*, *VC Source* and *VC Stream*, the particle colours in *VC Inflow*, *VC Motes* and *VC Sparks*, and the light colours on the lamps and in the Inspector. The shield has six heat colours in *VC Shield Front* and *VC Shield Back*.

**Tone mapping:** the effect recognises None, Neutral and ACES and looks nearly the same with each. Set `VoidCannon.KeepColors = false` once to hand out plain HDR colours for your own grading.

## Performance

Time the whole effect adds to a frame while it fires, cannon and shield together. Measured in a Windows build on a GeForce GTX 1660 SUPER (Direct3D 12, Forward+, MSAA 4x):

| Camera | Low | Medium | High |
| --- | --- | --- | --- |
| demo view, 1920 × 1080 | 1.7 ms | 2.0 ms | 2.3 ms |
| demo view, 2560 × 1440 | 2.5 ms | 3.1 ms | 3.7 ms |
| 3–4 m from the beam, it fills the picture, 1920 × 1080 | 4.6 ms | 5.8 ms | 7.3 ms |
| the same in front of the shield | 6.5 ms | 7.8 ms | 9.5 ms |
| the same in front of the source | 6.5 ms | 8.4 ms | 10.7 ms |

The cost follows the share of the picture that the effect covers. Charging alone took 0.4–0.8 ms in the demo view. The scripts need less than 0.1 ms per frame and create no garbage. The three quality levels look nearly alike; High draws finer filaments. For several cannons at once, or a camera close to the beam, start with Medium or Low.

## Good to know

- Forward rendering allows only a few lamps per object; cannon and shield use up to 6. Choose Forward+ (default in new Unity 6 projects) or raise *Additional Lights > Per Object Limit*.
- Cameras that draw into a texture without HDR cut off the bright parts.
- Transparent objects are not bent by the distortion, and two transparent effects sort by their centres.
- The floor and the cube of the demo use their own demo shaders to match the film. Your scene does not need them; you can delete the folder `Demo`.
- The sounds are 3D sounds with a minimum distance of 12 m. For a small effect, lower it on *Sound* and *Sound Loop*.

License: `LICENSE.md`
