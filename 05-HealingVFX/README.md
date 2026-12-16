# Healing VFX

[Download Unity URP package](HealingVFX_URP.unitypackage?raw=true) · [Unity guide](Unity_EN.md) · [Unity 한국어](Unity_KO.md)

The Unity package includes four 3D mesh effects, a character overlay and a demo gallery. The comparison video was rendered offline. Unity Editor playback has not been verified.

[Watch the silent comparison](HealingVFX.mp4?raw=true) · [Download the Blender file](HealingVFX.blend?raw=true) · [한국어 가이드](Guide_KO.md)

<img src="Preview.jpg" width="360" alt="Four emerald healing animations on a grey capsule">

Pick a collection for a 3D scene or use a transparent flipbook in a game. The animated surface material is a separate Blender asset. Each collection includes its own local lights. The camera, capsule and grid stay in the demo.

| Vote | Blender collection | Transparent PNG |
| --- | --- | --- |
| 1 | 01_RISING_CROSS | [Rising Cross](Flipbooks/RisingCross.png?raw=true) |
| 2 | 02_VITAL_PULSE | [Vital Pulse](Flipbooks/VitalPulse.png?raw=true) |
| 3 | 03_LIFE_CONVERGENCE | [Life Convergence](Flipbooks/LifeConvergence.png?raw=true) |
| 4 | 04_EMERALD_SPIRAL | [Emerald Spiral](Flipbooks/EmeraldSpiral.png?raw=true) |

## Blender

1. Open the blend file. Use the scene selector to switch between the four effects. In Rendered view, scrub to frame 94. Each scene plays frames 1–240 at 60 fps.
2. In your own project, use **File → Append → HealingVFX.blend → Collection**. Choose a numbered collection. Keep the timeline at 60 fps. For moving characters, instance the collection and parent the instance to the character root. Its origin is at the feet. Scale uniformly from the 1.838-unit reference height.
3. Append **Material → Healing Aura** separately. Assign it to a copy of your mesh to preview the grey surface and green rim. To retain an existing material, copy the aura nodes into it and connect their last output to the Principled emission strength. Set emission color to green. Copy node animations separately if your editor drops the keyframes.
4. In the Shader Editor, adjust the **Aura strength** and **Wave height** value nodes. The pulse travels up local Z using generated coordinates. The glow begins after frame 30 and fades by frame 187.

## Game flipbooks

Each 2048 × 2048 PNG contains 64 square frames. Split it into 8 columns and 8 rows of 256 × 256. Read from the upper left, moving across each row. Use a transparent unlit material with straight alpha, clamp sampling, bilinear filtering and no mipmaps. Play once at 24 fps for roughly 2.67 seconds. The empty first and last frames are intentional.

Use a camera-facing quad. The foot anchor sits at approximately 50% across and 23% up from the lower edge. A quad height of 1.92 times the character height matches the demo scale. The PNGs contain the effect alone. They have a fixed view and cannot reproduce 3D character occlusion, surface lighting or the separate aura material. Adjust sorting for your scene.

## What was checked

In Blender 4.3.2 all four collections and the animated material were appended to a clean scene. Each demo scene was rendered separately at frame 94. The MP4 is silent 1080 × 1920 at 60 fps and repeats a four-second cycle twice. The comparison uses a Cycles background and a custom mesh renderer for the moving effects. Its highlights and bloom differ from a direct Cycles render. PNG dimensions, alpha and cell borders were checked. Unity and Godot playback are untested.

[Build instructions](Source/README.md) · [License and credit](LICENSE.md) · [Third-party notices](THIRD_PARTY_NOTICES.md)

Developed with AI assistance. For a finished game, credit **Healing VFX — Painterly 3D** and link to [the asset page](https://github.com/gonutyun-sketch/Stylized-Game-VFX/tree/main/05-HealingVFX) where possible.
