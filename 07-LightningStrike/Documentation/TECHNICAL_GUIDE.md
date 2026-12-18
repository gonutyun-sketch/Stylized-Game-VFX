# Lightning Strike — Technical Guide

This guide describes how the effect is built in `LightningStrike.blend`. The scene is generated from an empty file by the scripts in `Source/`. Every node group, material, driver and setting below is created by `Source/build.py`.

## 1. Data flow

```
LS_Controller (custom properties)
  ├─ driver → ls_time   effect clock in seconds; loops and rescales the fade
  ├─ driver → ls_seed   seed + loop index × loop_seed_step
  ├─ drivers → Geometry Nodes modifier inputs on every effect object
  ├─ drivers → light energy, colour and position
  └─ drivers → RGB nodes in the shader group "LS Heat Color"
```

Each effect object is an empty mesh with a Geometry Nodes modifier. The modifier builds the curves for that part, writes per-point attributes and converts them to meshes through **LS Energy**. The materials read the attributes. Nothing is cached or simulated, so any frame can be evaluated on its own. Randomness is driven only by the seed, the curve index and the effect time.

### Timing envelopes

Each phase has an envelope, a short expression of the effect time `t`: main, impact, focus, ground, shock, arcs, residue and others. The same expressions are compiled twice:

- into Geometry Nodes math (see `Source/fx.py`, `ENV`)
- into the light drivers

This keeps the light and geometry peaks in sync. A long envelope is split across custom properties `ls_env0…` on the light object, because Blender's simple-expression drivers are limited in length.

## 2. Geometry Nodes groups

![Overview of the generated LS Primary Lightning node group](images/nodes_primary.png)

| Group | Purpose |
| --- | --- |
| LS Jag | Displaces a resampled curve sideways. It uses four non-harmonic octaves with shifted cell borders, a random kink position and a random strength per cell. This gives large bends, sharp medium turns and small jitter. An optional slow crawl adds time-continuous movement. |
| LS Bolt Path | The main channel, from a leaning origin at the bolt height down to the impact point (128 points). |
| LS Energy | Converts curves to meshes. It builds a core tube (circle profile, radius from `ls_r`) and up to two camera-facing glow ribbons (3.2× and 7× the radius, capped at 7 cm and 16 cm). It can add a flat floor ribbon for light spill. It writes `ls_layer`, `ls_v` (position across the ribbon), `ls_s` (arc length) and `ls_t` (time). |
| LS Primary Lightning | The leader grows from the top. The width profile adds energy knots and pinches. It brightens at branch roots and gathers energy at the bottom before contact. Segments break up during the fade. |
| LS Secondary Branches | Primary branches stratified along the channel, secondary branches sampled on them and micro-branches on those. Each has its own start time, growth, decay and break-up. |
| LS Micro Arcs | Short, briefly living arcs. 70 % are anchored at branch junctions and the rest along the channel. |
| LS Sky Crackle | Arcs around the sky origin during the charge and the restrike. |
| LS Impact Core | A low burst of shards, a crown of steeper spikes, precharge streamers and the cracked impact flash on the ground. |
| LS Ground Discharge | Thirteen radial arms. Arms 0, 4 and 8 are long major arms that carry the moving ground lights. The arms grow at individual speeds with a bright leading edge. They carry 56 side branches and 14 short upward discharges. |
| LS Shockwave | A torn band on the floor, 16 jagged currents riding the front and 14 residual currents left where the front has passed. |
| LS Sparks | Three tiers: 14 primary, 40 secondary and 90 micro sparks at `spark_count` 1. Each spark is a 7-point trail with drag and a floor bounce. A second, smaller burst follows the restrike. |
| LS Residual Energy | Ground currents that break, reconnect and retreat, plus rising motes. |

![Output end of LS Energy: core tube, glow ribbons, floor ribbon and materials](images/nodes_energy.png)

### Attributes

| Attribute | Meaning |
| --- | --- |
| `ls_e` | Energy. It drives emission and fades. It also shrinks the radius, so weak currents disappear instead of turning dark. |
| `ls_heat` | 0–1 colour selector: residue → violet accent → electric blue → cyan → white core. |
| `ls_r` | Core radius in metres. |
| `ls_layer` | 0 core, 1 inner glow, 2 outer haze, 3 floor glow. |
| `ls_v`, `ls_s`, `ls_t` | Ribbon coordinate, arc length and effect time, used for falloff and noise. |
| `ls_uv`, `ls_time`, `ls_p` | Impact flash coordinates, time, and shockwave progress. |

## 3. Materials

![Overview of the LS_Glow shader](images/nodes_glow.png)

| Material | Render method | Description |
| --- | --- | --- |
| LS_Core | Dithered | Emission × `ls_e`. The colour moves from white in the centre to cyan at the tube's silhouette (Layer Weight → Facing). Alpha fades weak currents. This is the part the floor reflects. |
| LS_Glow | Blended | Camera-facing ribbons. Gaussian falloff across `ls_v` with a noise offset for an uneven outline, noise along the current, and a window so every layer reaches zero before the ribbon edge. |
| LS_ImpactFlash | Blended | Star-shaped cracked flash. A radial noise outline and Voronoi cracks animate in 4D. |
| LS_ShockBand | Blended | A sharp outer edge and a softer inner layer. Noise tears gaps that widen as the wave expands. |
| Floor_Charcoal | — | Principled BSDF, base colour about 0.005 linear, roughness 0.05–0.09 from two noise layers. |
| Grid_Line | — | Thin grid strips, 1 m spacing. |

All effect colours come from the shader group **LS Heat Color**. Its five RGB nodes are driven by the controller's colour properties.

## 4. Lights

All lights are point lights in OPTIONAL_LIGHTS with **specular 0**, so they light the floor without drawing highlight blobs. Their energy is `base × dynamic_lights_enable × light_intensity × emission × effect_scale² × envelope`. The ground lights are also multiplied by `ground_discharge_enable`. Their colour is driven from the palette.

| Light | Follows |
| --- | --- |
| LS_Light_Sky | Charge crackle and the main peak at the origin |
| LS_Light_Bolt_Upper / Lower | The channel at 30 % and 75 % of its height. They follow the lean of the bolt path. |
| LS_Light_Impact | The impact envelope. It rises fast and decays quickly. |
| LS_Light_Ground_A / B / C | The fronts of ground arms 0, 4 and 8. They move outward as the arms grow. |
| LS_Light_Residue | A weak violet light during the residual phase |

After the effect ends, every light is at 0 W.

## 5. Render settings (showcase)

| Setting | Value |
| --- | --- |
| Engine | EEVEE, 64 samples (renders in this project used 48) |
| Ray tracing | Screen-trace method, resolution 1:1, max roughness 0.6, quality 1.0, thickness 0.4. A thicker trace turns the thin bolt into a vertical smear in the reflection. |
| Light probes | One sphere probe for the floor. Effect objects are excluded from probes. |
| Shadows | 2 rays, 8 steps, pool 1024 MB |
| Colour | Khronos PBR Neutral, look None, exposure −0.3 |
| Compositor | "LS Compositor": Glare, Fog Glow, high quality, threshold 1.2, strength 0.35, size 0.55 |
| Motion blur | Off |
| Output | 1080 × 1920, 60 fps, frames 1–360 |
| Camera | 22 mm on a 24 mm vertical sensor, 11.5 m from the impact, 3.2 m high, 33° around. The impact sits 67 % down the frame. |

## 6. Rebuilding from source

The scripts in `Source/` need Blender 5.2 and, for `atlas.py`, Python 3 with NumPy and Pillow.

| Script | Command | Output |
| --- | --- | --- |
| `build.py` | `blender -b --factory-startup -P Source/build.py -- LightningStrike.blend` | The full scene (uses `dsl.py`, `fx.py`, `presets.py`) |
| `export.py` | `blender -b LightningStrike.blend -P Source/export.py -- Game` | FBX and GLB game meshes |
| `flipbook.py` | `blender -b LightningStrike.blend -P Source/flipbook.py -- frames` | Flipbook frames |
| `atlas.py` | `python Source/atlas.py frames Flipbooks` | The two PNG atlases |

A rebuilt `.blend` records the folder it was saved from in its internal data, as any Blender file does. Check before sharing a rebuilt copy.
