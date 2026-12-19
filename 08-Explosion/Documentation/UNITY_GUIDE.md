# Explosion — Unity guide

The Unity version is a standalone prefab built from particle systems, flipbooks rendered from the Blender scene, and a few small shaders. It needs no Blender at runtime.

Tested with **Unity 6000.6.6f1** and **URP 17.6** on Windows with Direct3D 12. Measurements are in [VALIDATION.md](VALIDATION.md).

## Installing

Either:

- import `Unity/Explosion_URP.unitypackage` into a URP project (**Assets → Import Package → Custom Package**), or
- copy the folder `Unity/Assets/Dotmoss` into your project's `Assets` folder.

Everything lands in `Assets/Dotmoss/Explosion`:

| Folder | Content |
| --- | --- |
| `Prefabs/Explosion.prefab` | The effect. |
| `Scenes/Explosion_Demo.unity` | Dark grid floor, camera and post-processing, looping the effect. |
| `Scenes/Explosion_Performance.unity` | The scene the performance test runs. |
| `Scripts/` | `ExplosionVFX` (controller), `ExplosionPool` (pooling example), `ExplosionPerfRunner` (measurement). |
| `Shaders/` | Flipbook, additive sparks, shards, ground ring, distortion and the demo grid. |
| `Textures/` | Flipbook atlases, distortion normal map and masks. |
| `Settings/` | A URP pipeline asset with the options the effect needs. |
| `Editor/ExplosionBuilder.cs` | Rebuilds materials, meshes, prefab and scenes (**Tools → Dotmoss → Explosion → Rebuild Sample**). |

## Project requirements

The refraction samples the camera's opaque texture, and the soft particles read the depth texture. In your URP asset turn on:

- **Opaque Texture**
- **Depth Texture**

and in the Universal Renderer asset set **Depth Texture Mode** to **After Opaques**. URP 17 copies depth after the transparents by default; the soft particles then see no depth and the fireball is cut off in a hard line where its billboard crosses the floor.

Your floor and scenery shaders need a `DepthOnly` pass (all URP Lit and Unlit shaders have one). The included `Settings/Explosion_URP.asset` and `Explosion_Renderer.asset` are set up this way. HDR and a Bloom volume make the fire read as intended; the demo scene's volume uses Bloom intensity 0.55, threshold 1.0 and Neutral tonemapping.

## Using the prefab

Drag `Explosion.prefab` into the scene. It plays when enabled and disables itself after 3 seconds.

From code:

```csharp
using Dotmoss.VFX;

public ExplosionVFX explosionPrefab;

void Boom(Vector3 at)
{
    var fx = Instantiate(explosionPrefab, at, Quaternion.identity);
    fx.finishAction = ExplosionVFX.FinishAction.Destroy;
    fx.Play();
}
```

For frequent explosions, use pooling instead of `Instantiate`:

```csharp
public ExplosionPool pool;   // an object with ExplosionPool, its prefab set to Explosion.prefab

void Boom(Vector3 at) => pool.Spawn(at, scale: 1f, seed: Random.Range(0, 1000));
```

`ExplosionPool` creates `prewarm` instances up front, hands them out with `Spawn`, and takes them back when they finish (through the `Finished` event), so no objects are created or destroyed during play.

## Settings

All settings are on the `ExplosionVFX` component of the prefab root.

### Playback

| Field | Effect |
| --- | --- |
| `playOnEnable` | Start automatically when the object is enabled. |
| `speed` | Playback speed. |
| `loop` | Restart after 3 s. |
| `seed` | Seed for every particle system. The same seed gives the same explosion. |
| `finishAction` | What happens at the end: nothing, disable, destroy, or only raise the `Finished` event. |

Methods: `Play()`, `Stop()`, `SetTime(seconds)` (jump to a moment and pause, for previews and cut-scenes) and `ApplyLook()` (push changed look settings while playing). Properties: `CurrentTime`, `Time01`, `IsPlaying`.

### Look

| Field | Effect |
| --- | --- |
| `scale` | Uniform scale of the whole effect. |
| `fireTint` | HDR tint of the fireball, core flash and fire part of the smoke copies. |
| `smokeColor`, `dustColor` | Tint over the baked smoke copies and the ground dust. White keeps the baked colours. |
| `sparkTint` | HDR tint of the sparks, glints, flakes and fragments. |
| `emission` | Brightness of fire, sparks and fragments. |
| `smokeDensity` | Opacity of the fireball/smoke cloud and the dust. |
| `particleDensity` | Multiplier for spark and fragment counts. |

### Refraction

| Field | Effect |
| --- | --- |
| `distortion` | The refraction shockwave dome and the ground ripple. |
| `distortionStrength`, `distortionWidth` | Strength and band width of the refraction front. |
| `heatHaze`, `heatStrength` | The heat-haze particles above the fire. |

### Light and performance

| Field | Effect |
| --- | --- |
| `dynamicLight`, `lightIntensity`, `lightColor` | The flash point light that follows the blast. |
| `quality` | **High**: everything, soft light shadows. **Medium**: 70 % of the sparks and fragments, no light shadows. **Low**: 45 % of the sparks and fragments, no refraction, no heat haze, no light shadows. |

## How it is built

| Part | Technique |
| --- | --- |
| Fireball and smoke | `EXP_Explosion_8x8.png`, 64 frames rendered from the Blender volumes, played once on a large billboard. Two smaller, later copies set off to the sides break the symmetry. Frame blending and soft particles. |
| Ground dust | `EXP_GroundDust_8x8.png` on a vertical billboard. |
| Core flash | An additive billboard that grows and fades in 0.26 s. |
| Sparks | Four systems: fast long streaks, slower short sparks, glints and tumbling flakes, with drag and gravity. Stretched billboards; the streak length follows the speed. |
| Energy fragments | Small mesh shards with drag. |
| Residual embers | Slow, rising, noise-driven embers from 0.45 s. |
| Refraction shockwave | A dome mesh scaled by the same radius curve as in Blender. Its shader offsets the opaque-texture lookup in a thin band at the silhouette, with noise from `EXP_Distortion_Normal.png`. |
| Ground ripple | An annulus on the floor with the same shader in ripple mode. |
| Heat haze | Billboards with the distortion shader in heat mode, rising and fading. |
| Ground shockwave | A ring mesh with a broken, glowing edge driven by `_Progress`. |
| Flash light | One point light driven by a curve that matches the Blender lights. |

The flipbooks are baked from one camera angle, 20° above the horizon, and suit side and three-quarter game cameras. From a camera looking steeply down, the billboards still face the camera but the baked shapes and lighting no longer match the view; a top-down game would need a flipbook baked from above (change the elevation in `Source/export_assets.py`).

## Rebuilding

**Tools → Dotmoss → Explosion → Rebuild Sample** recreates the pipeline asset, materials, meshes, prefab and both scenes from `ExplosionBuilder.cs` and the textures. Run it after replacing the flipbooks. Manual changes to the generated prefab are overwritten.

## Performance test

`Scenes/Explosion_Performance.unity` with `ExplosionPerfRunner` measures frame and GPU times at 1920 × 1080 with V-Sync off: three seconds of warm-up, then 12 seconds each with one, four and eight overlapping explosions. It writes `explosion_perf.json` and one screenshot per case (`explosion_perf_1.png`, `_4.png`, `_8.png`) next to the player and quits. Build it as a standalone player, either from **File → Build Profiles** with that scene (turn on **Frame Timing Stats** in the Player settings, otherwise GPU times are missing), or from the command line with `-executeMethod Dotmoss.VFX.EditorTools.ExplosionBuilder.BuildPerfPlayer`; numbers measured in the editor are not representative.

Measured on a GTX 1660 SUPER, Direct3D 12, 1920 × 1080:

| Overlapping explosions | GPU avg | GPU p99 | Frame avg | Frame p99 |
| --- | --- | --- | --- | --- |
| 1 | 0.25 ms | 0.39 ms | 0.60 ms | 2.47 ms |
| 4 | 0.47 ms | 0.58 ms | 0.71 ms | 1.21 ms |
| 8 | 0.77 ms | 0.89 ms | 1.02 ms | 2.10 ms |

The scene is simple (a grid floor and the effect), so these numbers show the cost of the effect itself. See [VALIDATION.md](VALIDATION.md#performance).
