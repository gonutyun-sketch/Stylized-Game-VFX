# Attack Up

[Download Unity URP package](AttackUp_URP.unitypackage?raw=true) · [Unity guide](Unity_EN.md) · [Unity 한국어](Unity_KO.md)

The Unity package includes four 3D mesh effects, a character overlay and a demo gallery. The comparison video was rendered offline. Unity Editor playback has not been verified.

<img src="Preview.jpg" width="360" alt="Attack Up comparison">

[Blender](AttackUp.blend?raw=true) · [PNG flipbooks](Flipbooks/) · [Silent comparison](AttackUp.mp4?raw=true)

Four attack buffs share a satin grey capsule, a grid floor and a pulsing amber rim. Open AttackUp.blend and pick a scene from the top bar. Switch to Rendered view and scrub to frame 94 to see the effect. The timeline runs at 60 fps for four seconds. The silent comparison plays this cycle twice.

| Number | Scene | Animation |
| --- | --- | --- |
| 1 | Power Rise | Three columns of ascending chevrons lock into stacks. |
| 2 | Overdrive | Curved flame tongues surge out of two ignition rings. |
| 3 | Surge | Angular electric arcs orbit three bolt emblems. |
| 4 | Twin Rush | Two tapered crescents spin in opposite directions. |

## Reuse

Append a numbered collection from AttackUp.blend. Instance it at the character's feet and scale the instance uniformly to match the 1.838-unit reference height. The animated material Power Aura is a separate asset. Append it onto a copy of the player mesh to preview its rim and vertical pulse. It contains the grey base material.

The four transparent PNGs in Flipbooks contain only the moving effects. Split each into an 8 by 8 grid of 256 px cells starting at the top left, moving across each row. Play once at 24 fps for roughly 2.67 seconds. Use straight alpha on an unlit billboard with clamp sampling. The foot anchor is halfway across and about 23% from the bottom. The PNGs omit the capsule, surface aura, shadows and depth occlusion. Engine playback has not been tested.

The preview combines a Cycles base render with an independent CPU mesh pass for dynamic lighting and bloom. Direct Blender renders will look different. See Source/README.md for rebuild instructions. The bundled Inter Bold font includes its OFL notice in Source/fonts.

Developed with AI assistance. [Asset license](LICENSE.md) · [Third-party notices](THIRD_PARTY_NOTICES.md)
