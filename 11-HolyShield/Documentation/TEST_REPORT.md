# HOLY SHIELD 1.0.0: test report

2026-12-26. Unity 6000.6.6f1, URP 17.6.0, Windows 10, GeForce GTX 1660 SUPER, Core i5-9400F.

## Automated tests

24 tests, all passed. The PlayMode tests draw every frame, also in batch mode, so shaders, impact map and particles really run.

| EditMode (10) | |
| --- | --- |
| Five prefabs: no missing script, reference, mesh, material or shader | passed |
| Shaders without errors, materials with noise and the right preset | passed |
| No sound file and no audio component in the package | passed |
| Broken settings (NaN, infinite, negative, too large) are repaired | passed |
| Visible in the Scene view without Play | passed |

| PlayMode (14) | |
| --- | --- |
| Something is drawn on Low, Medium and High, a hit makes it brighter, nothing is left after switching off | passed |
| Activation and deactivation with their events | passed |
| Impacts from seven sides, all fade | passed |
| 500 impacts in one frame: limited to 32, to 8 on Low | passed |
| Nonsense values are refused | passed |
| Position, rotation and uneven scale | passed |
| Purification fills the energy, can be switched off, reset | passed |
| Full energy starts the full activation, once, and uses the energy up | passed |
| Full activation by call, interrupted by switching off | passed |
| Colour, size, presets; no material copies | passed |
| Layers switched off and on | passed |
| 40 times on and off with impacts: no more render textures, materials or objects than before | passed |
| No memory allocated by the shield in 100 frames with 12 impacts and full activation | passed |
| Collider helper turns physics into impacts | passed |

## Import into another project

The finished `.unitypackage` was imported into a fresh copy of Unity's own URP template (different render settings, Input System package only, Direct3D 11): scripts compiled, 5 shaders without errors, 0 missing references, no dependency outside the package and Unity's own packages, 0 errors and warnings. All five prefabs were drawn in the template's sample scene. A Windows player was built there, and buttons of the demo were pressed through the Input System.

The Unity project of this folder was also copied without its cache and opened again: no compile or shader errors, EditMode tests passed.

## Windows demo

The release build started and ran without errors in its log. Interface and automatic demo were checked in pictures of the running window.

## Looked at by eye

Rest, hits from the side, many hits, activation, full activation, all three presets, dome and sphere, two colour schemes, rotated and squashed shield, camera inside, view from above. Automated tests do not judge how it looks.

## Performance

See the table in the README. The measurement draws at 1920 x 1080 into a render target; GPU time alone could not be read reliably and is not reported.

## Not tested

Other Unity and URP versions, Deferred and Forward+ rendering, Vulkan, OpenGL, Metal, macOS, Linux, consoles, mobile, WebGL, VR, several cameras or split screen, orthographic cameras, other graphics cards.
