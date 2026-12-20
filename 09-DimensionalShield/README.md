# 09 · Dimensional Shield

**Dotmoss · Unity Built-in Render Pipeline · [한국어](README_KO.md)**

Fifty-eight plates fold into a curved barrier. Each impact bends the surface, throws nearby plates out of alignment and sends a wave through the gaps. Watch frames 194 and 197 to see two separate hits land while earlier fractures are still closing.

[<img src="Preview.jpg" width="360" alt="Wireframe of the shield above its blue and violet final render during two overlapping impacts">](DIMENSIONAL_SHIELD_Process_Final_1080x1920_60FPS_Silent.mp4?raw=true)

## Watch the loop

| Download | What to look for |
| --- | --- |
| [PROCESS / FINAL](DIMENSIONAL_SHIELD_Process_Final_1080x1920_60FPS_Silent.mp4?raw=true) | Two synchronized 1080 × 960 views. The cameras and hit positions match within each pair. |
| [FINAL](DIMENSIONAL_SHIELD_Final_1080x1920_60FPS_Silent.mp4?raw=true) | Refraction, the shifting space between the plates and the reflected light on the floor. |
| [PROCESS](DIMENSIONAL_SHIELD_Process_1080x1920_60FPS_Silent.mp4?raw=true) | Triangle edges on the deforming mesh, orange fractures and cyan wave fronts. |

All three silent H.264 clips run for eight seconds at 1080 × 1920 and 60 fps. The comparison uses a wider view to fit the full shield in each half. The 27 contacts occur on the same frames across all three videos.

## Try the effect

[Download the source ZIP](DIMENSIONAL_SHIELD_SOURCE.zip?raw=true) · [Import the Unity package](DimensionalShield.unitypackage?raw=true) · [Browse the source](UnityProject/Assets/DimensionalShield/)

1. Open the extracted **UnityProject** folder in Unity Hub, or import the package into a Built-in project. The tested environment was Unity **6000.6.6f1**, Windows, Direct3D 11, Gamma. The refraction shader uses GrabPass. URP and HDRP require a port.
2. Open **Assets/DimensionalShield/Sanctuary.unity** and press Play in a 9:16 Game view. To inspect the mesh, stop playback, enable **Technical** on the **Eight second loop** object and press Play again.
3. Open **Arena.unity** for the interactive example. Press **A** to toggle the automatic barrage. Left-click the shield for a light hit or right-click for a heavy hit. **Space** folds or restores the shield.
4. Drag **DimensionalShield.prefab** into your own scene. Its front faces local −Z. Call `Strike(worldPosition, strength)` or `StrikeLocal(normalizedXY, strength)` on the DimensionalShield component. Up to twelve impacts can overlap. The Inspector controls radius, palette, refraction, glow, particle density and mesh detail.

The source archive includes the editable project, package and documentation. Download the three videos separately. Rendering new video files requires FFmpeg. The comparison labels use a locally installed copy of Segoe UI Semibold.

## Timing and validation

[Contact index](AUDIO_EVENT_TIMELINE.md) · [Timeline JSON](AUDIO_EVENT_TIMELINE.json) · [Decode and loop checks](Checks/verification.json) · [Checksums](SHA256SUMS.txt)

The first hit lands on frame 27 at 0.450 seconds. Frame numbers start at zero. An event ends just before its exclusive end frame. Use the same cue track for all three edits. A 48 kHz session has 800 samples per frame and 384,000 samples per loop.

The editor tests covered stacked impacts, recovery, dismissal and reassembly. The [performance report](PERFORMANCE_REPORT.md) measures the example at 540 × 960 with four active hits. Standalone player builds and mobile devices remain untested.

[Unity guide in Korean](UNITY_GUIDE.md) · [Quality report in Korean](QUALITY_REPORT.md) · [Asset license](LICENSE.md) · [Third-party notices](THIRD_PARTY_NOTICES.md)

AI assisted with procedural geometry, shaders, timing, testing and documentation. Credit **Dimensional Shield — Dotmoss** when using the asset. The asset license permits commercial projects and free redistribution under its conditions. Standalone asset resale is prohibited.
