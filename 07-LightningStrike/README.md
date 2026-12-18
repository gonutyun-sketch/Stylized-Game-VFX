# Lightning Strike

[Blender scene](LightningStrike.blend?raw=true) · [Game meshes](Game/) · [PNG flipbooks](Flipbooks/) · [Sound effects](Audio/) · [User guide](Documentation/USER_GUIDE.md) · [Asset license](LICENSE.md)

## Overview

A stylized, general-purpose lightning strike for games. A charged sky crackles, a branching bolt forms from the top down, hits the ground, and spreads into a ground discharge, a torn shockwave and sparks. A weaker restrike follows, then residual currents break apart and fade. Every part is procedural and controlled from one object. The impact point is the effect's origin.

## Preview

<img src="Preview.jpg" width="360" alt="Lightning strike hitting a dark grid floor with blue reflections">

![Five moments of the strike: charge, forming, impact, shockwave and residual fade](Documentation/images/key_moments.jpg)

The images are EEVEE renders of the included scene at 1080 × 1920. The showcase timeline is 360 frames at 60 fps and plays two strikes with different seeds.

## Features

- **Bolt body.** A thin white core inside a cyan glow, with an electric-blue haze. The thickness varies along the channel, with swollen energy knots, sharp pinches and thinner sections after each branch point. Large bends, sharp turns and small jitter are layered with depth. The glow is drawn on camera-facing ribbons, so there is no visible tube outline. The bolt still reads clearly with glare turned off.
- **Branches.** Primary branches are spread along the top, middle and bottom of the channel. Each grows, connects, breaks up and fades on its own schedule. Secondary branches and micro-branches split off the primary branches. Micro arcs appear at branch junctions and along the channel.
- **Impact.** A low, explosive burst of sharp shards and upward spikes, with a cracked star-shaped flash on the ground. There is no glowing sphere.
- **Ground discharge.** Thirteen irregular arms grow outward at different speeds. They carry side branches and short upward discharges.
- **Shockwave.** A thin band with a torn, uneven outline and varying density. Currents ride the front and short currents are left behind it.
- **Sparks.** Three tiers with short trails and drag. Primary sparks come from the impact. Secondary sparks follow the ground currents. Micro sparks are mixed between the two.
- **Residual energy.** Ground currents break and reconnect while they retreat. A few slow motes rise.
- **Animation.** The animation is continuous in time. Nothing is randomly regenerated each frame.
- **Dynamic lights.** Eight animated lights follow the energy:
  - the sky origin
  - the upper and lower bolt
  - the impact
  - three lights that travel outward with the major ground arms
  - the residue
- **Reflections.** EEVEE screen-space ray tracing on a semi-gloss charcoal grid floor. The bolt's zig-zag stays recognisable in the reflection.
- **Game exports.** Static FBX and GLB meshes with vertex colours, plus two transparent flipbooks.
- **Sound effects.** Two one-shot strike sounds and the showcase soundtrack, as WAV files. They are synthesised from noise by the included script, timed to the effect, with no samples or recordings. The thunder is computed from the path of each bolt.

## Requirements

- Blender 5.2 (tested with 5.2.2 LTS on Windows 10). Older versions have not been tested. The file relies on Blender 5.x Geometry Nodes and driver features.
- EEVEE with ray tracing for the showcase look. A GPU that runs EEVEE is recommended.
- For the game files: any engine or tool that reads FBX, glTF 2.0 (GLB) or PNG. See [compatibility](Documentation/COMPATIBILITY.md).

## Quick Start

1. Open `LightningStrike.blend` and press Play, or switch the viewport to Rendered and go to frame 49, the impact.
2. Select **LS_Controller**. It is a sphere empty at the impact point. Change the values under **Object Properties → Custom Properties**.
3. Render with **Render → Render Animation**. The showcase settings are 1080 × 1920, 60 fps, frames 1–360.

To use the effect in another file, choose **File → Append**, open `LightningStrike.blend` → `Collection`, and pick `LIGHTNING_STRIKE`. Then move LS_Controller to where the bolt should hit. The effect follows the scene's frame rate.

## Customization

All parameters are custom properties on LS_Controller. The main groups are:

| Group | Properties |
| --- | --- |
| Shape | `bolt_height`, `bolt_width`, `effect_scale`, `impact_radius`, `jag`, `seed` |
| Branches | `branch_count`, `branch_length`, `branch_intensity`, `micro_branches`, `arc_density` |
| Timing | `start_frame`, `speed`, `duration`, `loop_period`, `loop_seed_step` |
| Impact | `spark_count`, `spark_speed`, `shockwave_strength`, `shockwave_enable`, `ground_discharge_enable` |
| Light and colour | `emission`, `dynamic_lights_enable`, `light_intensity`, `core_color`, `inner_color`, `outer_color`, `accent_color`, `residue_color` |
| Cost | `profile_resolution`, `glow_shells` |

Two presets are stored in the text block `LS_Presets.py`: **SHOWCASE** and **GAME_FRIENDLY**. GAME_FRIENDLY uses fewer branches, arcs and sparks, four-sided tubes and one glow layer. Open the Text Editor, set `PRESET` and press **Run Script**.

The [user guide](Documentation/USER_GUIDE.md) explains every property. The [technical guide](Documentation/TECHNICAL_GUIDE.md) describes the node groups, materials, drivers and render settings.

## Game Engine Compatibility

The procedural effect runs in Blender only. For engines, the project provides:

- `Game/LightningStrike_GameMeshes.fbx` and `.glb`: three bolt variations, a ground discharge and an impact burst. They are baked from the GAME_FRIENDLY preset, with colour and energy in the vertex colour.
- `Flipbooks/LightningStrike_Bolt_8x4.png`: a side-view billboard.
- `Flipbooks/LightningStrike_GroundDecal_8x8.png`: a top-view floor decal.
- `Audio/LightningStrike_OneShot_A.wav` and `_B.wav`: 4-second strike sounds that start with the effect. The impact lands at 0.598 s.

The files were re-imported and checked in Blender 5.2. They have **not** been tested in Unity, Unreal Engine, Godot or any other engine. Engine performance has not been measured. See [COMPATIBILITY.md](Documentation/COMPATIBILITY.md) for formats, set-up notes and limits, and [VALIDATION.md](Documentation/VALIDATION.md) for what was checked.

## License

- `LightningStrike.blend`, the game meshes, flipbooks, sound effects, preview images and documentation are covered by the **Lightning Strike Asset License v1.0**. It permits commercial use with attribution.
- The Python scripts in `Source/` are GPL-3.0-or-later.

See [LICENSE.md](LICENSE.md) and [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

## Credits

Lightning Strike — Dotmoss. Developed with AI assistance.
