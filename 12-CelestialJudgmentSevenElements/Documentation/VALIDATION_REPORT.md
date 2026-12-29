# Seven Elements v1.0.0 · Validation

## Windows and Unity

Unity 6000.6.6f1 with URP 17.6.0 and Test Framework 1.8.0 on Windows x64. A fresh project with package manifest and player settings imported the actual unitypackage via the Editor. An internal Editor helper configured Forward rendering and the player build. The helper is excluded from the asset. Its export call produced an obsolete API warning. During first import Unity warned about stripped Terrain/Lit subshaders. The effect does not use those terrain shaders. No compile errors in the delivered code. A second fresh checkout of the sample project without the helper also passed the same 8 EditMode and 5 PlayMode tests. The Windows Mono D3D11 release build succeeded with zero build errors. All 89 asset and meta payloads were compared byte for byte with the imported files.

| Check | Observed |
| --- | --- |
| EditMode | 8/8 passed, none skipped. Five prefab cases, demo, array bounds and invalid input. No missing scripts, missing referenced materials or seal textures in tested content. |
| PlayMode | 5/5 passed, none skipped. All parts, event order, seek, count, color, intensity, scale, refraction flag, shake offset, tiers, hold, release, natural end, concurrent reuse. |
| Reuse | Three live instances over 64 restart/stop cycles, one at 24 layers. Child count stable, loaded mesh and material counts did not increase. Destroyed instances compared null after a frame. No long-duration heap guarantee. |
| Player | Reopened the extracted Windows demo. Seven PNG captures matched the build before debug-path cleanup. Formation, convergence, strike, impact, elevated view and fade inspected. At 7.96 s, toggling refraction changed 97,464 pixels by over two RGB levels in at least one channel. |
| Silence | No audio assets, AudioSource, AudioClip or listener in the supplied content. Sample project and demo audio disabled. Engine support assemblies may contain generic audio APIs. |

Run EditMode and PlayMode from Test Runner. Controls were exercised through automated component calls and scene execution. Individual mouse interactions and feel were not user-tested. Render tests used deterministic seeking and an offscreen camera. The graphics are generated at runtime from geometry, seven grayscale masks, instanced billboards and HLSL. No flipbook movie is used.

## Performance

GeForce GTX 1660 SUPER, D3D11, 1920 × 1080, URP Forward, HDR, 1× MSAA, single Full instance, seven layers. Three separate runs of the extracted final player. The table gives mean elapsed ms/frame in each run, then the median of those means. Includes the grid, effects, post-processing, driver, simulation and synchronous readback of a 1 × 1080 strip. It excludes display presentation and the control panel.

| Mode | Run 1 | Run 2 | Run 3 | Median |
| --- | ---: | ---: | ---: | ---: |
| Grid only | 2.083 | 2.022 | 2.086 | 2.083 |
| Low | 4.054 | 2.491 | 2.406 | 2.491 |
| Medium | 13.744 | 2.716 | 2.210 | 2.716 |
| High | 10.520 | 2.813 | 2.489 | 2.813 |

Each mode warmed up for 65 frames. Each active sample covers 360 frames, twice traversing 7.23–9.16 s. All 360 sampled strips per active run changed, versus one distinct step for the grid. The initial black-screen trial and a trial without per-frame verification were rejected. A separate run set before removal of unused web templates had much lower medians (0.79, 1.07, 0.99 ms). Concurrent workloads were present during the final measurements. Variability exceeds some differences between tiers. These totals cannot isolate GPU cost or guarantee any game frame rate.

To repeat in a writable extracted copy, run `CelestialJudgment.exe -batchmode -force-d3d11 -screen-fullscreen 0 -screen-width 1920 -screen-height 1080 -cjMeasure`. The opt-in demo benchmark writes CJ_Measure beside the player and then exits. Its output is excluded from distribution.

## Blender

Blender 5.2.2 LTS EEVEE. Loaded a relocated scene, evaluated all 720 frames, checked descending seal heights above 15 units and valid node links, checked eight packed images, custom string properties, external libraries, texts, sequencer content and sounds. No missing image, sound, movie, text block or external library was found. Rendered five representative frames at reduced size including the terminal frame. Reopened the scene from the archive and rendered frames 397, 449 and 720 at 1080 × 1920 with six samples. Mesh-only FBX and GLB each reimported as five meshes. Full-length frame evaluation was automated. Only the selected frames were rendered, with no second physical machine involved.

See [compatibility and limitations](COMPATIBILITY.md).
