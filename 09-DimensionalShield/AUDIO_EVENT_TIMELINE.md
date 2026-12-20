# DIMENSIONAL SHIELD · Dotmoss

## Shared cue sheet

All three edits run at 60 fps, 480 frames, exactly 8 seconds. Use the same track once in each version. The upper and lower impacts represent the same hit. Frame 0 is the first image. Ranges are half-open. At 48 kHz each frame spans 800 samples. The last sample of a loop is 383999.

Use HIT starts for the 27 contact transients. IN starts at launch. The head enters each crop at the separate frames in the table. A trail or rim light may appear earlier. The secondary rows mark the main visual envelopes. Their intensity is relative, on a 0–1 scale. Exact overlap IDs and per-frame approach coordinates are in the JSON.

All positions use normalized x,y from the upper left. Positions on reactions show the contact anchor. The split x,y values already include the vertical offset. RETURN ends immediately before WELL.

## Contact index

| Group | Launch | Head enters solo / split | Contact | Seconds | Power | Shape and hue |
|---|---:|---:|---:|---:|---:|---|
| H01 | 14 | 24 / 20 | 27 | 0.4500 | 0.78 | rose-violet ringed lance |
| H02 | 37 | 42 / 40 | 45 | 0.7500 | 0.39 | rose-violet dart |
| H03 | 42 | 48 / 46 | 52 | 0.8667 | 0.50 | violet woven bolt |
| H04 | 66 | 75 / 72 | 77 | 1.2833 | 0.57 | ice blue woven bolt |
| H05 | 76 | 82 / 79 | 83 | 1.3833 | 0.32 | ice blue dart |
| H06 | 102 | 111 / 113 | 121 | 2.0167 | 0.96 | violet orb with spinning hoops |
| H07 | 126 | 132 / 129 | 135 | 2.2500 | 0.44 | rose-violet dart |
| H08 | 132 | 138 / 136 | 140 | 2.3333 | 0.39 | ice blue dart |
| H09 | 136 | 144 / 141 | 146 | 2.4333 | 0.54 | ice blue woven bolt |
| H10 | 155 | 161 / 158 | 166 | 2.7667 | 0.60 | violet woven bolt |
| H11 | 178 | 187 / 183 | 194 | 3.2333 | 0.86 | ice blue orb with spinning hoops |
| H12 | 188 | 195 / 193 | 197 | 3.2833 | 0.49 | ice blue woven bolt |
| H13 | 199 | 206 / 203 | 207 | 3.4500 | 0.46 | rose-violet dart |
| H14 | 228 | 232 / 232 | 245 | 4.0833 | 1.00 | ice blue orb with spinning hoops |
| H15 | 257 | 265 / 262 | 268 | 4.4667 | 0.59 | violet woven bolt |
| H16 | 269 | 273 / 273 | 276 | 4.6000 | 0.42 | rose-violet dart |
| H17 | 277 | 287 / 283 | 289 | 4.8167 | 0.68 | violet woven bolt |
| H18 | 282 | 289 / 286 | 292 | 4.8667 | 0.58 | violet woven bolt |
| H19 | 305 | 314 / 311 | 321 | 5.3500 | 0.82 | rose-violet orb with spinning hoops |
| H20 | 324 | 329 / 329 | 332 | 5.5333 | 0.43 | ice blue dart |
| H21 | 330 | 335 / 334 | 339 | 5.6500 | 0.51 | rose-violet woven bolt |
| H22 | 335 | 341 / 339 | 343 | 5.7167 | 0.46 | violet dart |
| H23 | 350 | 359 / 356 | 360 | 6.0000 | 0.56 | rose-violet woven bolt |
| H24 | 376 | 380 / 381 | 392 | 6.5333 | 0.82 | ice blue orb with spinning hoops |
| H25 | 390 | 396 / 394 | 398 | 6.6333 | 0.46 | ice blue dart |
| H26 | 406 | 414 / 411 | 417 | 6.9500 | 0.56 | rose-violet woven bolt |
| H27 | 420 | 424 / 422 | 429 | 7.1500 | 0.46 | rose-violet dart |

## Event windows

| ID | Type | Frames [in, out) | Seconds [in, out) | Duration s | Intensity | Solo | Upper | Lower | Overlap count | Visual cue |
|---|---|---|---|---:|---:|---|---|---|---:|---|
| LOCK | fragment_assembly | 0–22 | 0.0000–0.3667 | 0.3667 | 0.82 | 0.500, 0.500 | 0.500, 0.250 | 0.500, 0.750 | 2 | 58 swept plates pivot and close around the iris. Eight crests seat at the rim. |
| WELL | barrier_formation | 0–23 | 0.0000–0.3833 | 0.3833 | 0.71 | 0.500, 0.500 | 0.500, 0.250 | 0.500, 0.750 | 2 | Open well gathers into a refractive shell. |
| H01-IN | energy_approach | 14–27 | 0.2333–0.4500 | 0.2167 | 0.53 | 0.689, 0.438 | 0.609, 0.214 | 0.609, 0.714 | 2 | rose-violet ringed lance. Position denotes target. The head enters later than the simulated launch. |
| H01-BREAK | fracture_growth | 27–36 | 0.4500–0.6000 | 0.1500 | 0.68 | 0.689, 0.438 | 0.609, 0.214 | 0.609, 0.714 | 7 | Radial branching and torn seams extend from the contact. |
| H01-CAM | camera_recoil | 27–41 | 0.4500–0.6833 | 0.2333 | 0.25 | 0.689, 0.438 | 0.609, 0.214 | 0.609, 0.714 | 9 | Brief camera recoil follows the heavy contact. |
| H01-HIT | impact | 27–30 | 0.4500–0.5000 | 0.0500 | 0.78 | 0.689, 0.438 | 0.609, 0.214 | 0.609, 0.714 | 7 | Contact with rose-violet ringed lance. Flash and local dent. |
| H01-SHIFT | fragment_separation | 27–42 | 0.4500–0.7000 | 0.2500 | 0.60 | 0.689, 0.438 | 0.609, 0.214 | 0.609, 0.714 | 9 | The surrounding plates lift and twist on their own pivots. |
| H01-SPRAY | impact_fragments | 27–70 | 0.4500–1.1667 | 0.7167 | 0.55 | 0.689, 0.438 | 0.609, 0.214 | 0.609, 0.714 | 26 | Tangential sparks and chips fan out. Individual lifetimes vary. |
| H01-VIB | shield_vibration | 27–57 | 0.4500–0.9500 | 0.5000 | 0.53 | 0.689, 0.438 | 0.609, 0.214 | 0.609, 0.714 | 24 | Damped body response. Strong strikes also deflect the lens. |
| H01-WAVE | shockwave | 27–63 | 0.4500–1.0500 | 0.6000 | 0.72 | 0.689, 0.438 | 0.609, 0.214 | 0.609, 0.714 | 25 | Cyan double front traverses the curved surface and fades. |
| H01-FLOW | energy_transfer | 28–76 | 0.4667–1.2667 | 0.8000 | 0.58 | 0.689, 0.438 | 0.609, 0.214 | 0.609, 0.714 | 26 | Six moving arcs carry energy across seams and draw back. |
| H01-HEAL | spatial_repair | 37–76 | 0.6167–1.2667 | 0.6500 | 0.44 | 0.689, 0.438 | 0.609, 0.214 | 0.609, 0.714 | 24 | Raised plates return at staggered times and the fracture front retracts. |
| H02-IN | energy_approach | 37–45 | 0.6167–0.7500 | 0.1333 | 0.27 | 0.370, 0.461 | 0.425, 0.227 | 0.425, 0.727 | 8 | rose-violet dart. Position denotes target. The head enters later than the simulated launch. |
| H03-IN | energy_approach | 42–52 | 0.7000–0.8667 | 0.1667 | 0.34 | 0.423, 0.576 | 0.455, 0.294 | 0.455, 0.794 | 12 | violet woven bolt. Position denotes target. The head enters later than the simulated launch. |
| H02-BREAK | fracture_growth | 45–54 | 0.7500–0.9000 | 0.1500 | 0.34 | 0.370, 0.461 | 0.425, 0.227 | 0.425, 0.727 | 18 | Radial branching and torn seams extend from the contact. |
| H02-HIT | impact | 45–48 | 0.7500–0.8000 | 0.0500 | 0.39 | 0.370, 0.461 | 0.425, 0.227 | 0.425, 0.727 | 11 | Contact with rose-violet dart. Flash and local dent. |
| H02-SHIFT | fragment_separation | 45–60 | 0.7500–1.0000 | 0.2500 | 0.30 | 0.370, 0.461 | 0.425, 0.227 | 0.425, 0.727 | 19 | The surrounding plates lift and twist on their own pivots. |
| H02-SPRAY | impact_fragments | 45–88 | 0.7500–1.4667 | 0.7167 | 0.27 | 0.370, 0.461 | 0.425, 0.227 | 0.425, 0.727 | 36 | Tangential sparks and chips fan out. Individual lifetimes vary. |
| H02-WAVE | shockwave | 45–81 | 0.7500–1.3500 | 0.6000 | 0.36 | 0.370, 0.461 | 0.425, 0.227 | 0.425, 0.727 | 29 | Cyan double front traverses the curved surface and fades. |
| H02-FLOW | energy_transfer | 46–94 | 0.7667–1.5667 | 0.8000 | 0.29 | 0.370, 0.461 | 0.425, 0.227 | 0.425, 0.727 | 37 | Six moving arcs carry energy across seams and draw back. |
| H03-BREAK | fracture_growth | 52–61 | 0.8667–1.0167 | 0.1500 | 0.43 | 0.423, 0.576 | 0.455, 0.294 | 0.455, 0.794 | 17 | Radial branching and torn seams extend from the contact. |
| H03-HIT | impact | 52–55 | 0.8667–0.9167 | 0.0500 | 0.50 | 0.423, 0.576 | 0.455, 0.294 | 0.455, 0.794 | 16 | Contact with violet woven bolt. Flash and local dent. |
| H03-SHIFT | fragment_separation | 52–67 | 0.8667–1.1167 | 0.2500 | 0.39 | 0.423, 0.576 | 0.455, 0.294 | 0.455, 0.794 | 19 | The surrounding plates lift and twist on their own pivots. |
| H03-SPRAY | impact_fragments | 52–95 | 0.8667–1.5833 | 0.7167 | 0.35 | 0.423, 0.576 | 0.455, 0.294 | 0.455, 0.794 | 35 | Tangential sparks and chips fan out. Individual lifetimes vary. |
| H03-VIB | shield_vibration | 52–82 | 0.8667–1.3667 | 0.5000 | 0.34 | 0.423, 0.576 | 0.455, 0.294 | 0.455, 0.794 | 27 | Damped body response. Strong strikes also deflect the lens. |
| H03-WAVE | shockwave | 52–88 | 0.8667–1.4667 | 0.6000 | 0.47 | 0.423, 0.576 | 0.455, 0.294 | 0.455, 0.794 | 34 | Cyan double front traverses the curved surface and fades. |
| H03-FLOW | energy_transfer | 53–101 | 0.8833–1.6833 | 0.8000 | 0.37 | 0.423, 0.576 | 0.455, 0.294 | 0.455, 0.794 | 35 | Six moving arcs carry energy across seams and draw back. |
| H02-HEAL | spatial_repair | 55–92 | 0.9167–1.5333 | 0.6167 | 0.22 | 0.370, 0.461 | 0.425, 0.227 | 0.425, 0.727 | 32 | Raised plates return at staggered times and the fracture front retracts. |
| H03-HEAL | spatial_repair | 62–99 | 1.0333–1.6500 | 0.6167 | 0.28 | 0.423, 0.576 | 0.455, 0.294 | 0.455, 0.794 | 30 | Raised plates return at staggered times and the fracture front retracts. |
| H04-IN | energy_approach | 66–77 | 1.1000–1.2833 | 0.1833 | 0.39 | 0.726, 0.575 | 0.631, 0.294 | 0.631, 0.794 | 14 | ice blue woven bolt. Position denotes target. The head enters later than the simulated launch. |
| H05-IN | energy_approach | 76–83 | 1.2667–1.3833 | 0.1167 | 0.21 | 0.767, 0.477 | 0.655, 0.236 | 0.655, 0.736 | 17 | ice blue dart. Position denotes target. The head enters later than the simulated launch. |
| H04-BREAK | fracture_growth | 77–86 | 1.2833–1.4333 | 0.1500 | 0.49 | 0.726, 0.575 | 0.631, 0.294 | 0.631, 0.794 | 22 | Radial branching and torn seams extend from the contact. |
| H04-HIT | impact | 77–80 | 1.2833–1.3333 | 0.0500 | 0.57 | 0.726, 0.575 | 0.631, 0.294 | 0.631, 0.794 | 16 | Contact with ice blue woven bolt. Flash and local dent. |
| H04-SHIFT | fragment_separation | 77–92 | 1.2833–1.5333 | 0.2500 | 0.44 | 0.726, 0.575 | 0.631, 0.294 | 0.631, 0.794 | 23 | The surrounding plates lift and twist on their own pivots. |
| H04-SPRAY | impact_fragments | 77–120 | 1.2833–2.0000 | 0.7167 | 0.40 | 0.726, 0.575 | 0.631, 0.294 | 0.631, 0.794 | 25 | Tangential sparks and chips fan out. Individual lifetimes vary. |
| H04-VIB | shield_vibration | 77–107 | 1.2833–1.7833 | 0.5000 | 0.39 | 0.726, 0.575 | 0.631, 0.294 | 0.631, 0.794 | 25 | Damped body response. Strong strikes also deflect the lens. |
| H04-WAVE | shockwave | 77–113 | 1.2833–1.8833 | 0.6000 | 0.53 | 0.726, 0.575 | 0.631, 0.294 | 0.631, 0.794 | 25 | Cyan double front traverses the curved surface and fades. |
| H04-FLOW | energy_transfer | 78–126 | 1.3000–2.1000 | 0.8000 | 0.42 | 0.726, 0.575 | 0.631, 0.294 | 0.631, 0.794 | 33 | Six moving arcs carry energy across seams and draw back. |
| H05-BREAK | fracture_growth | 83–92 | 1.3833–1.5333 | 0.1500 | 0.28 | 0.767, 0.477 | 0.655, 0.236 | 0.655, 0.736 | 19 | Radial branching and torn seams extend from the contact. |
| H05-HIT | impact | 83–86 | 1.3833–1.4333 | 0.0500 | 0.32 | 0.767, 0.477 | 0.655, 0.236 | 0.655, 0.736 | 18 | Contact with ice blue dart. Flash and local dent. |
| H05-SHIFT | fragment_separation | 83–98 | 1.3833–1.6333 | 0.2500 | 0.24 | 0.767, 0.477 | 0.655, 0.236 | 0.655, 0.736 | 20 | The surrounding plates lift and twist on their own pivots. |
| H05-SPRAY | impact_fragments | 83–126 | 1.3833–2.1000 | 0.7167 | 0.22 | 0.767, 0.477 | 0.655, 0.236 | 0.655, 0.736 | 29 | Tangential sparks and chips fan out. Individual lifetimes vary. |
| H05-WAVE | shockwave | 83–119 | 1.3833–1.9833 | 0.6000 | 0.29 | 0.767, 0.477 | 0.655, 0.236 | 0.655, 0.736 | 21 | Cyan double front traverses the curved surface and fades. |
| H05-FLOW | energy_transfer | 84–132 | 1.4000–2.2000 | 0.8000 | 0.23 | 0.767, 0.477 | 0.655, 0.236 | 0.655, 0.736 | 31 | Six moving arcs carry energy across seams and draw back. |
| H04-HEAL | spatial_repair | 87–125 | 1.4500–2.0833 | 0.6333 | 0.32 | 0.726, 0.575 | 0.631, 0.294 | 0.631, 0.794 | 27 | Raised plates return at staggered times and the fracture front retracts. |
| H05-HEAL | spatial_repair | 93–129 | 1.5500–2.1500 | 0.6000 | 0.18 | 0.767, 0.477 | 0.655, 0.236 | 0.655, 0.736 | 23 | Raised plates return at staggered times and the fracture front retracts. |
| H06-IN | energy_approach | 102–121 | 1.7000–2.0167 | 0.3167 | 0.66 | 0.516, 0.404 | 0.509, 0.194 | 0.509, 0.694 | 9 | violet orb with spinning hoops. Position denotes target. The head enters later than the simulated launch. |
| H06-BREAK | fracture_growth | 121–130 | 2.0167–2.1667 | 0.1500 | 0.84 | 0.516, 0.404 | 0.509, 0.194 | 0.509, 0.694 | 13 | Radial branching and torn seams extend from the contact. |
| H06-CAM | camera_recoil | 121–135 | 2.0167–2.2500 | 0.2333 | 0.31 | 0.516, 0.404 | 0.509, 0.194 | 0.509, 0.694 | 15 | Brief camera recoil follows the heavy contact. |
| H06-HIT | impact | 121–124 | 2.0167–2.0667 | 0.0500 | 0.96 | 0.516, 0.404 | 0.509, 0.194 | 0.509, 0.694 | 12 | Contact with violet orb with spinning hoops. Flash and local dent. |
| H06-SHIFT | fragment_separation | 121–136 | 2.0167–2.2667 | 0.2500 | 0.74 | 0.516, 0.404 | 0.509, 0.194 | 0.509, 0.694 | 20 | The surrounding plates lift and twist on their own pivots. |
| H06-SPRAY | impact_fragments | 121–164 | 2.0167–2.7333 | 0.7167 | 0.67 | 0.516, 0.404 | 0.509, 0.194 | 0.509, 0.694 | 39 | Tangential sparks and chips fan out. Individual lifetimes vary. |
| H06-VIB | shield_vibration | 121–151 | 2.0167–2.5167 | 0.5000 | 0.66 | 0.516, 0.404 | 0.509, 0.194 | 0.509, 0.694 | 37 | Damped body response. Strong strikes also deflect the lens. |
| H06-WAVE | shockwave | 121–157 | 2.0167–2.6167 | 0.6000 | 0.90 | 0.516, 0.404 | 0.509, 0.194 | 0.509, 0.694 | 39 | Cyan double front traverses the curved surface and fades. |
| H06-FLOW | energy_transfer | 122–170 | 2.0333–2.8333 | 0.8000 | 0.71 | 0.516, 0.404 | 0.509, 0.194 | 0.509, 0.694 | 46 | Six moving arcs carry energy across seams and draw back. |
| H07-IN | energy_approach | 126–135 | 2.1000–2.2500 | 0.1500 | 0.30 | 0.595, 0.624 | 0.555, 0.322 | 0.555, 0.822 | 11 | rose-violet dart. Position denotes target. The head enters later than the simulated launch. |
| H06-HEAL | spatial_repair | 131–171 | 2.1833–2.8500 | 0.6667 | 0.54 | 0.516, 0.404 | 0.509, 0.194 | 0.509, 0.694 | 40 | Raised plates return at staggered times and the fracture front retracts. |
| H08-IN | energy_approach | 132–140 | 2.2000–2.3333 | 0.1333 | 0.27 | 0.683, 0.583 | 0.606, 0.298 | 0.606, 0.798 | 15 | ice blue dart. Position denotes target. The head enters later than the simulated launch. |
| H07-BREAK | fracture_growth | 135–144 | 2.2500–2.4000 | 0.1500 | 0.38 | 0.595, 0.624 | 0.555, 0.322 | 0.555, 0.822 | 19 | Radial branching and torn seams extend from the contact. |
| H07-HIT | impact | 135–138 | 2.2500–2.3000 | 0.0500 | 0.44 | 0.595, 0.624 | 0.555, 0.322 | 0.555, 0.822 | 13 | Contact with rose-violet dart. Flash and local dent. |
| H07-SHIFT | fragment_separation | 135–150 | 2.2500–2.5000 | 0.2500 | 0.34 | 0.595, 0.624 | 0.555, 0.322 | 0.555, 0.822 | 27 | The surrounding plates lift and twist on their own pivots. |
| H07-SPRAY | impact_fragments | 135–178 | 2.2500–2.9667 | 0.7167 | 0.31 | 0.595, 0.624 | 0.555, 0.322 | 0.555, 0.822 | 38 | Tangential sparks and chips fan out. Individual lifetimes vary. |
| H07-WAVE | shockwave | 135–171 | 2.2500–2.8500 | 0.6000 | 0.41 | 0.595, 0.624 | 0.555, 0.322 | 0.555, 0.822 | 37 | Cyan double front traverses the curved surface and fades. |
| H07-FLOW | energy_transfer | 136–184 | 2.2667–3.0667 | 0.8000 | 0.33 | 0.595, 0.624 | 0.555, 0.322 | 0.555, 0.822 | 38 | Six moving arcs carry energy across seams and draw back. |
| H09-IN | energy_approach | 136–146 | 2.2667–2.4333 | 0.1667 | 0.37 | 0.770, 0.542 | 0.656, 0.274 | 0.656, 0.774 | 19 | ice blue woven bolt. Position denotes target. The head enters later than the simulated launch. |
| H08-BREAK | fracture_growth | 140–149 | 2.3333–2.4833 | 0.1500 | 0.34 | 0.683, 0.583 | 0.606, 0.298 | 0.606, 0.798 | 24 | Radial branching and torn seams extend from the contact. |
| H08-HIT | impact | 140–143 | 2.3333–2.3833 | 0.0500 | 0.39 | 0.683, 0.583 | 0.606, 0.298 | 0.606, 0.798 | 16 | Contact with ice blue dart. Flash and local dent. |
| H08-SHIFT | fragment_separation | 140–155 | 2.3333–2.5833 | 0.2500 | 0.30 | 0.683, 0.583 | 0.606, 0.298 | 0.606, 0.798 | 25 | The surrounding plates lift and twist on their own pivots. |
| H08-SPRAY | impact_fragments | 140–183 | 2.3333–3.0500 | 0.7167 | 0.27 | 0.683, 0.583 | 0.606, 0.298 | 0.606, 0.798 | 36 | Tangential sparks and chips fan out. Individual lifetimes vary. |
| H08-WAVE | shockwave | 140–176 | 2.3333–2.9333 | 0.6000 | 0.36 | 0.683, 0.583 | 0.606, 0.298 | 0.606, 0.798 | 34 | Cyan double front traverses the curved surface and fades. |
| H08-FLOW | energy_transfer | 141–189 | 2.3500–3.1500 | 0.8000 | 0.29 | 0.683, 0.583 | 0.606, 0.298 | 0.606, 0.798 | 37 | Six moving arcs carry energy across seams and draw back. |
| H07-HEAL | spatial_repair | 145–182 | 2.4167–3.0333 | 0.6167 | 0.25 | 0.595, 0.624 | 0.555, 0.322 | 0.555, 0.822 | 34 | Raised plates return at staggered times and the fracture front retracts. |
| H09-BREAK | fracture_growth | 146–155 | 2.4333–2.5833 | 0.1500 | 0.47 | 0.770, 0.542 | 0.656, 0.274 | 0.656, 0.774 | 22 | Radial branching and torn seams extend from the contact. |
| H09-HIT | impact | 146–149 | 2.4333–2.4833 | 0.0500 | 0.54 | 0.770, 0.542 | 0.656, 0.274 | 0.656, 0.774 | 21 | Contact with ice blue woven bolt. Flash and local dent. |
| H09-SHIFT | fragment_separation | 146–161 | 2.4333–2.6833 | 0.2500 | 0.42 | 0.770, 0.542 | 0.656, 0.274 | 0.656, 0.774 | 24 | The surrounding plates lift and twist on their own pivots. |
| H09-SPRAY | impact_fragments | 146–189 | 2.4333–3.1500 | 0.7167 | 0.38 | 0.770, 0.542 | 0.656, 0.274 | 0.656, 0.774 | 34 | Tangential sparks and chips fan out. Individual lifetimes vary. |
| H09-VIB | shield_vibration | 146–176 | 2.4333–2.9333 | 0.5000 | 0.37 | 0.770, 0.542 | 0.656, 0.274 | 0.656, 0.774 | 31 | Damped body response. Strong strikes also deflect the lens. |
| H09-WAVE | shockwave | 146–182 | 2.4333–3.0333 | 0.6000 | 0.51 | 0.770, 0.542 | 0.656, 0.274 | 0.656, 0.774 | 33 | Cyan double front traverses the curved surface and fades. |
| H09-FLOW | energy_transfer | 147–195 | 2.4500–3.2500 | 0.8000 | 0.40 | 0.770, 0.542 | 0.656, 0.274 | 0.656, 0.774 | 41 | Six moving arcs carry energy across seams and draw back. |
| H08-HEAL | spatial_repair | 150–187 | 2.5000–3.1167 | 0.6167 | 0.22 | 0.683, 0.583 | 0.606, 0.298 | 0.606, 0.798 | 30 | Raised plates return at staggered times and the fracture front retracts. |
| H10-IN | energy_approach | 155–166 | 2.5833–2.7667 | 0.1833 | 0.41 | 0.333, 0.537 | 0.403, 0.272 | 0.403, 0.772 | 18 | violet woven bolt. Position denotes target. The head enters later than the simulated launch. |
| H09-HEAL | spatial_repair | 156–193 | 2.6000–3.2167 | 0.6167 | 0.30 | 0.770, 0.542 | 0.656, 0.274 | 0.656, 0.774 | 28 | Raised plates return at staggered times and the fracture front retracts. |
| H10-BREAK | fracture_growth | 166–175 | 2.7667–2.9167 | 0.1500 | 0.52 | 0.333, 0.537 | 0.403, 0.272 | 0.403, 0.772 | 21 | Radial branching and torn seams extend from the contact. |
| H10-HIT | impact | 166–169 | 2.7667–2.8167 | 0.0500 | 0.60 | 0.333, 0.537 | 0.403, 0.272 | 0.403, 0.772 | 21 | Contact with violet woven bolt. Flash and local dent. |
| H10-SHIFT | fragment_separation | 166–181 | 2.7667–3.0167 | 0.2500 | 0.46 | 0.333, 0.537 | 0.403, 0.272 | 0.403, 0.772 | 23 | The surrounding plates lift and twist on their own pivots. |
| H10-SPRAY | impact_fragments | 166–209 | 2.7667–3.4833 | 0.7167 | 0.42 | 0.333, 0.537 | 0.403, 0.272 | 0.403, 0.772 | 48 | Tangential sparks and chips fan out. Individual lifetimes vary. |
| H10-VIB | shield_vibration | 166–196 | 2.7667–3.2667 | 0.5000 | 0.41 | 0.333, 0.537 | 0.403, 0.272 | 0.403, 0.772 | 32 | Damped body response. Strong strikes also deflect the lens. |
| H10-WAVE | shockwave | 166–202 | 2.7667–3.3667 | 0.6000 | 0.55 | 0.333, 0.537 | 0.403, 0.272 | 0.403, 0.772 | 40 | Cyan double front traverses the curved surface and fades. |
| H10-FLOW | energy_transfer | 167–215 | 2.7833–3.5833 | 0.8000 | 0.44 | 0.333, 0.537 | 0.403, 0.272 | 0.403, 0.772 | 48 | Six moving arcs carry energy across seams and draw back. |
| H10-HEAL | spatial_repair | 176–214 | 2.9333–3.5667 | 0.6333 | 0.33 | 0.333, 0.537 | 0.403, 0.272 | 0.403, 0.772 | 41 | Raised plates return at staggered times and the fracture front retracts. |
| H11-IN | energy_approach | 178–194 | 2.9667–3.2333 | 0.2667 | 0.58 | 0.606, 0.496 | 0.561, 0.248 | 0.561, 0.748 | 16 | ice blue orb with spinning hoops. Position denotes target. The head enters later than the simulated launch. |
| H12-IN | energy_approach | 188–197 | 3.1333–3.2833 | 0.1500 | 0.34 | 0.277, 0.422 | 0.371, 0.205 | 0.371, 0.705 | 18 | ice blue woven bolt. Position denotes target. The head enters later than the simulated launch. |
| H11-BREAK | fracture_growth | 194–203 | 3.2333–3.3833 | 0.1500 | 0.75 | 0.606, 0.496 | 0.561, 0.248 | 0.561, 0.748 | 22 | Radial branching and torn seams extend from the contact. |
| H11-CAM | camera_recoil | 194–208 | 3.2333–3.4667 | 0.2333 | 0.28 | 0.606, 0.496 | 0.561, 0.248 | 0.561, 0.748 | 29 | Brief camera recoil follows the heavy contact. |
| H11-HIT | impact | 194–197 | 3.2333–3.2833 | 0.0500 | 0.86 | 0.606, 0.496 | 0.561, 0.248 | 0.561, 0.748 | 14 | Contact with ice blue orb with spinning hoops. Flash and local dent. |
| H11-SHIFT | fragment_separation | 194–209 | 3.2333–3.4833 | 0.2500 | 0.66 | 0.606, 0.496 | 0.561, 0.248 | 0.561, 0.748 | 30 | The surrounding plates lift and twist on their own pivots. |
| H11-SPRAY | impact_fragments | 194–237 | 3.2333–3.9500 | 0.7167 | 0.60 | 0.606, 0.496 | 0.561, 0.248 | 0.561, 0.748 | 32 | Tangential sparks and chips fan out. Individual lifetimes vary. |
| H11-VIB | shield_vibration | 194–224 | 3.2333–3.7333 | 0.5000 | 0.58 | 0.606, 0.496 | 0.561, 0.248 | 0.561, 0.748 | 31 | Damped body response. Strong strikes also deflect the lens. |
| H11-WAVE | shockwave | 194–230 | 3.2333–3.8333 | 0.6000 | 0.80 | 0.606, 0.496 | 0.561, 0.248 | 0.561, 0.748 | 32 | Cyan double front traverses the curved surface and fades. |
| H11-FLOW | energy_transfer | 195–243 | 3.2500–4.0500 | 0.8000 | 0.64 | 0.606, 0.496 | 0.561, 0.248 | 0.561, 0.748 | 31 | Six moving arcs carry energy across seams and draw back. |
| H12-BREAK | fracture_growth | 197–206 | 3.2833–3.4333 | 0.1500 | 0.43 | 0.277, 0.422 | 0.371, 0.205 | 0.371, 0.705 | 19 | Radial branching and torn seams extend from the contact. |
| H12-HIT | impact | 197–200 | 3.2833–3.3333 | 0.0500 | 0.49 | 0.277, 0.422 | 0.371, 0.205 | 0.371, 0.705 | 18 | Contact with ice blue woven bolt. Flash and local dent. |
| H12-SHIFT | fragment_separation | 197–212 | 3.2833–3.5333 | 0.2500 | 0.38 | 0.277, 0.422 | 0.371, 0.205 | 0.371, 0.705 | 26 | The surrounding plates lift and twist on their own pivots. |
| H12-SPRAY | impact_fragments | 197–240 | 3.2833–4.0000 | 0.7167 | 0.34 | 0.277, 0.422 | 0.371, 0.205 | 0.371, 0.705 | 28 | Tangential sparks and chips fan out. Individual lifetimes vary. |
| H12-VIB | shield_vibration | 197–227 | 3.2833–3.7833 | 0.5000 | 0.34 | 0.277, 0.422 | 0.371, 0.205 | 0.371, 0.705 | 27 | Damped body response. Strong strikes also deflect the lens. |
| H12-WAVE | shockwave | 197–233 | 3.2833–3.8833 | 0.6000 | 0.46 | 0.277, 0.422 | 0.371, 0.205 | 0.371, 0.705 | 28 | Cyan double front traverses the curved surface and fades. |
| H12-FLOW | energy_transfer | 198–246 | 3.3000–4.1000 | 0.8000 | 0.36 | 0.277, 0.422 | 0.371, 0.205 | 0.371, 0.705 | 35 | Six moving arcs carry energy across seams and draw back. |
| H13-IN | energy_approach | 199–207 | 3.3167–3.4500 | 0.1333 | 0.32 | 0.795, 0.429 | 0.671, 0.209 | 0.671, 0.709 | 19 | rose-violet dart. Position denotes target. The head enters later than the simulated launch. |
| H11-HEAL | spatial_repair | 204–243 | 3.4000–4.0500 | 0.6500 | 0.48 | 0.606, 0.496 | 0.561, 0.248 | 0.561, 0.748 | 25 | Raised plates return at staggered times and the fracture front retracts. |
| H12-HEAL | spatial_repair | 207–244 | 3.4500–4.0667 | 0.6167 | 0.28 | 0.277, 0.422 | 0.371, 0.205 | 0.371, 0.705 | 23 | Raised plates return at staggered times and the fracture front retracts. |
| H13-BREAK | fracture_growth | 207–216 | 3.4500–3.6000 | 0.1500 | 0.40 | 0.795, 0.429 | 0.671, 0.209 | 0.671, 0.709 | 21 | Radial branching and torn seams extend from the contact. |
| H13-HIT | impact | 207–210 | 3.4500–3.5000 | 0.0500 | 0.46 | 0.795, 0.429 | 0.671, 0.209 | 0.671, 0.709 | 21 | Contact with rose-violet dart. Flash and local dent. |
| H13-SHIFT | fragment_separation | 207–222 | 3.4500–3.7000 | 0.2500 | 0.36 | 0.795, 0.429 | 0.671, 0.209 | 0.671, 0.709 | 22 | The surrounding plates lift and twist on their own pivots. |
| H13-SPRAY | impact_fragments | 207–250 | 3.4500–4.1667 | 0.7167 | 0.32 | 0.795, 0.429 | 0.671, 0.209 | 0.671, 0.709 | 31 | Tangential sparks and chips fan out. Individual lifetimes vary. |
| H13-WAVE | shockwave | 207–243 | 3.4500–4.0500 | 0.6000 | 0.43 | 0.795, 0.429 | 0.671, 0.209 | 0.671, 0.709 | 23 | Cyan double front traverses the curved surface and fades. |
| H13-FLOW | energy_transfer | 208–256 | 3.4667–4.2667 | 0.8000 | 0.34 | 0.795, 0.429 | 0.671, 0.209 | 0.671, 0.709 | 31 | Six moving arcs carry energy across seams and draw back. |
| H13-HEAL | spatial_repair | 217–254 | 3.6167–4.2333 | 0.6167 | 0.26 | 0.795, 0.429 | 0.671, 0.209 | 0.671, 0.709 | 23 | Raised plates return at staggered times and the fracture front retracts. |
| H14-IN | energy_approach | 228–245 | 3.8000–4.0833 | 0.2833 | 0.68 | 0.418, 0.582 | 0.453, 0.298 | 0.453, 0.798 | 12 | ice blue orb with spinning hoops. Position denotes target. The head enters later than the simulated launch. |
| H14-BREAK | fracture_growth | 245–254 | 4.0833–4.2333 | 0.1500 | 0.87 | 0.418, 0.582 | 0.453, 0.298 | 0.453, 0.798 | 11 | Radial branching and torn seams extend from the contact. |
| H14-CAM | camera_recoil | 245–259 | 4.0833–4.3167 | 0.2333 | 0.32 | 0.418, 0.582 | 0.453, 0.298 | 0.453, 0.798 | 13 | Brief camera recoil follows the heavy contact. |
| H14-HIT | impact | 245–248 | 4.0833–4.1333 | 0.0500 | 1.00 | 0.418, 0.582 | 0.453, 0.298 | 0.453, 0.798 | 11 | Contact with ice blue orb with spinning hoops. Flash and local dent. |
| H14-SHIFT | fragment_separation | 245–260 | 4.0833–4.3333 | 0.2500 | 0.77 | 0.418, 0.582 | 0.453, 0.298 | 0.453, 0.798 | 13 | The surrounding plates lift and twist on their own pivots. |
| H14-SPRAY | impact_fragments | 245–288 | 4.0833–4.8000 | 0.7167 | 0.70 | 0.418, 0.582 | 0.453, 0.298 | 0.453, 0.798 | 31 | Tangential sparks and chips fan out. Individual lifetimes vary. |
| H14-VIB | shield_vibration | 245–275 | 4.0833–4.5833 | 0.5000 | 0.68 | 0.418, 0.582 | 0.453, 0.298 | 0.453, 0.798 | 21 | Damped body response. Strong strikes also deflect the lens. |
| H14-WAVE | shockwave | 245–281 | 4.0833–4.6833 | 0.6000 | 0.93 | 0.418, 0.582 | 0.453, 0.298 | 0.453, 0.798 | 29 | Cyan double front traverses the curved surface and fades. |
| H14-FLOW | energy_transfer | 246–294 | 4.1000–4.9000 | 0.8000 | 0.74 | 0.418, 0.582 | 0.453, 0.298 | 0.453, 0.798 | 44 | Six moving arcs carry energy across seams and draw back. |
| H14-HEAL | spatial_repair | 255–295 | 4.2500–4.9167 | 0.6667 | 0.56 | 0.418, 0.582 | 0.453, 0.298 | 0.453, 0.798 | 40 | Raised plates return at staggered times and the fracture front retracts. |
| H15-IN | energy_approach | 257–268 | 4.2833–4.4667 | 0.1833 | 0.40 | 0.724, 0.397 | 0.630, 0.191 | 0.630, 0.691 | 7 | violet woven bolt. Position denotes target. The head enters later than the simulated launch. |
| H15-BREAK | fracture_growth | 268–277 | 4.4667–4.6167 | 0.1500 | 0.51 | 0.724, 0.397 | 0.630, 0.191 | 0.630, 0.691 | 17 | Radial branching and torn seams extend from the contact. |
| H15-HIT | impact | 268–271 | 4.4667–4.5167 | 0.0500 | 0.59 | 0.724, 0.397 | 0.630, 0.191 | 0.630, 0.691 | 12 | Contact with violet woven bolt. Flash and local dent. |
| H15-SHIFT | fragment_separation | 268–283 | 4.4667–4.7167 | 0.2500 | 0.45 | 0.724, 0.397 | 0.630, 0.191 | 0.630, 0.691 | 21 | The surrounding plates lift and twist on their own pivots. |
| H15-SPRAY | impact_fragments | 268–311 | 4.4667–5.1833 | 0.7167 | 0.41 | 0.724, 0.397 | 0.630, 0.191 | 0.630, 0.691 | 39 | Tangential sparks and chips fan out. Individual lifetimes vary. |
| H15-VIB | shield_vibration | 268–298 | 4.4667–4.9667 | 0.5000 | 0.40 | 0.724, 0.397 | 0.630, 0.191 | 0.630, 0.691 | 36 | Damped body response. Strong strikes also deflect the lens. |
| H15-WAVE | shockwave | 268–304 | 4.4667–5.0667 | 0.6000 | 0.55 | 0.724, 0.397 | 0.630, 0.191 | 0.630, 0.691 | 38 | Cyan double front traverses the curved surface and fades. |
| H15-FLOW | energy_transfer | 269–317 | 4.4833–5.2833 | 0.8000 | 0.43 | 0.724, 0.397 | 0.630, 0.191 | 0.630, 0.691 | 39 | Six moving arcs carry energy across seams and draw back. |
| H16-IN | energy_approach | 269–276 | 4.4833–4.6000 | 0.1167 | 0.28 | 0.395, 0.389 | 0.439, 0.186 | 0.439, 0.686 | 12 | rose-violet dart. Position denotes target. The head enters later than the simulated launch. |
| H16-BREAK | fracture_growth | 276–285 | 4.6000–4.7500 | 0.1500 | 0.36 | 0.395, 0.389 | 0.439, 0.186 | 0.439, 0.686 | 18 | Radial branching and torn seams extend from the contact. |
| H16-HIT | impact | 276–279 | 4.6000–4.6500 | 0.0500 | 0.42 | 0.395, 0.389 | 0.439, 0.186 | 0.439, 0.686 | 17 | Contact with rose-violet dart. Flash and local dent. |
| H16-SHIFT | fragment_separation | 276–291 | 4.6000–4.8500 | 0.2500 | 0.32 | 0.395, 0.389 | 0.439, 0.186 | 0.439, 0.686 | 26 | The surrounding plates lift and twist on their own pivots. |
| H16-SPRAY | impact_fragments | 276–319 | 4.6000–5.3167 | 0.7167 | 0.29 | 0.395, 0.389 | 0.439, 0.186 | 0.439, 0.686 | 36 | Tangential sparks and chips fan out. Individual lifetimes vary. |
| H16-WAVE | shockwave | 276–312 | 4.6000–5.2000 | 0.6000 | 0.39 | 0.395, 0.389 | 0.439, 0.186 | 0.439, 0.686 | 36 | Cyan double front traverses the curved surface and fades. |
| H16-FLOW | energy_transfer | 277–325 | 4.6167–5.4167 | 0.8000 | 0.31 | 0.395, 0.389 | 0.439, 0.186 | 0.439, 0.686 | 44 | Six moving arcs carry energy across seams and draw back. |
| H17-IN | energy_approach | 277–289 | 4.6167–4.8167 | 0.2000 | 0.47 | 0.740, 0.546 | 0.639, 0.276 | 0.639, 0.776 | 18 | violet woven bolt. Position denotes target. The head enters later than the simulated launch. |
| H15-HEAL | spatial_repair | 278–316 | 4.6333–5.2667 | 0.6333 | 0.33 | 0.724, 0.397 | 0.630, 0.191 | 0.630, 0.691 | 35 | Raised plates return at staggered times and the fracture front retracts. |
| H18-IN | energy_approach | 282–292 | 4.7000–4.8667 | 0.1667 | 0.40 | 0.357, 0.587 | 0.417, 0.300 | 0.417, 0.800 | 23 | violet woven bolt. Position denotes target. The head enters later than the simulated launch. |
| H16-HEAL | spatial_repair | 286–323 | 4.7667–5.3833 | 0.6167 | 0.23 | 0.395, 0.389 | 0.439, 0.186 | 0.439, 0.686 | 39 | Raised plates return at staggered times and the fracture front retracts. |
| H17-BREAK | fracture_growth | 289–298 | 4.8167–4.9667 | 0.1500 | 0.59 | 0.740, 0.546 | 0.639, 0.276 | 0.639, 0.776 | 26 | Radial branching and torn seams extend from the contact. |
| H17-HIT | impact | 289–292 | 4.8167–4.8667 | 0.0500 | 0.68 | 0.740, 0.546 | 0.639, 0.276 | 0.639, 0.776 | 19 | Contact with violet woven bolt. Flash and local dent. |
| H17-SHIFT | fragment_separation | 289–304 | 4.8167–5.0667 | 0.2500 | 0.53 | 0.740, 0.546 | 0.639, 0.276 | 0.639, 0.776 | 28 | The surrounding plates lift and twist on their own pivots. |
| H17-SPRAY | impact_fragments | 289–332 | 4.8167–5.5333 | 0.7167 | 0.48 | 0.740, 0.546 | 0.639, 0.276 | 0.639, 0.776 | 40 | Tangential sparks and chips fan out. Individual lifetimes vary. |
| H17-VIB | shield_vibration | 289–319 | 4.8167–5.3167 | 0.5000 | 0.47 | 0.740, 0.546 | 0.639, 0.276 | 0.639, 0.776 | 29 | Damped body response. Strong strikes also deflect the lens. |
| H17-WAVE | shockwave | 289–325 | 4.8167–5.4167 | 0.6000 | 0.64 | 0.740, 0.546 | 0.639, 0.276 | 0.639, 0.776 | 38 | Cyan double front traverses the curved surface and fades. |
| H17-FLOW | energy_transfer | 290–338 | 4.8333–5.6333 | 0.8000 | 0.51 | 0.740, 0.546 | 0.639, 0.276 | 0.639, 0.776 | 47 | Six moving arcs carry energy across seams and draw back. |
| H18-BREAK | fracture_growth | 292–301 | 4.8667–5.0167 | 0.1500 | 0.51 | 0.357, 0.587 | 0.417, 0.300 | 0.417, 0.800 | 24 | Radial branching and torn seams extend from the contact. |
| H18-HIT | impact | 292–295 | 4.8667–4.9167 | 0.0500 | 0.58 | 0.357, 0.587 | 0.417, 0.300 | 0.417, 0.800 | 23 | Contact with violet woven bolt. Flash and local dent. |
| H18-SHIFT | fragment_separation | 292–307 | 4.8667–5.1167 | 0.2500 | 0.45 | 0.357, 0.587 | 0.417, 0.300 | 0.417, 0.800 | 26 | The surrounding plates lift and twist on their own pivots. |
| H18-SPRAY | impact_fragments | 292–335 | 4.8667–5.5833 | 0.7167 | 0.41 | 0.357, 0.587 | 0.417, 0.300 | 0.417, 0.800 | 43 | Tangential sparks and chips fan out. Individual lifetimes vary. |
| H18-VIB | shield_vibration | 292–322 | 4.8667–5.3667 | 0.5000 | 0.40 | 0.357, 0.587 | 0.417, 0.300 | 0.417, 0.800 | 33 | Damped body response. Strong strikes also deflect the lens. |
| H18-WAVE | shockwave | 292–328 | 4.8667–5.4667 | 0.6000 | 0.54 | 0.357, 0.587 | 0.417, 0.300 | 0.417, 0.800 | 35 | Cyan double front traverses the curved surface and fades. |
| H18-FLOW | energy_transfer | 293–341 | 4.8833–5.6833 | 0.8000 | 0.43 | 0.357, 0.587 | 0.417, 0.300 | 0.417, 0.800 | 51 | Six moving arcs carry energy across seams and draw back. |
| H17-HEAL | spatial_repair | 299–337 | 4.9833–5.6167 | 0.6333 | 0.38 | 0.740, 0.546 | 0.639, 0.276 | 0.639, 0.776 | 39 | Raised plates return at staggered times and the fracture front retracts. |
| H18-HEAL | spatial_repair | 302–340 | 5.0333–5.6667 | 0.6333 | 0.33 | 0.357, 0.587 | 0.417, 0.300 | 0.417, 0.800 | 44 | Raised plates return at staggered times and the fracture front retracts. |
| H19-IN | energy_approach | 305–321 | 5.0833–5.3500 | 0.2667 | 0.56 | 0.349, 0.471 | 0.413, 0.233 | 0.413, 0.733 | 18 | rose-violet orb with spinning hoops. Position denotes target. The head enters later than the simulated launch. |
| H19-BREAK | fracture_growth | 321–330 | 5.3500–5.5000 | 0.1500 | 0.71 | 0.349, 0.471 | 0.413, 0.233 | 0.413, 0.733 | 19 | Radial branching and torn seams extend from the contact. |
| H19-CAM | camera_recoil | 321–335 | 5.3500–5.5833 | 0.2333 | 0.26 | 0.349, 0.471 | 0.413, 0.233 | 0.413, 0.733 | 27 | Brief camera recoil follows the heavy contact. |
| H19-HIT | impact | 321–324 | 5.3500–5.4000 | 0.0500 | 0.82 | 0.349, 0.471 | 0.413, 0.233 | 0.413, 0.733 | 18 | Contact with rose-violet orb with spinning hoops. Flash and local dent. |
| H19-SHIFT | fragment_separation | 321–336 | 5.3500–5.6000 | 0.2500 | 0.63 | 0.349, 0.471 | 0.413, 0.233 | 0.413, 0.733 | 28 | The surrounding plates lift and twist on their own pivots. |
| H19-SPRAY | impact_fragments | 321–364 | 5.3500–6.0667 | 0.7167 | 0.57 | 0.349, 0.471 | 0.413, 0.233 | 0.413, 0.733 | 52 | Tangential sparks and chips fan out. Individual lifetimes vary. |
| H19-VIB | shield_vibration | 321–351 | 5.3500–5.8500 | 0.5000 | 0.56 | 0.349, 0.471 | 0.413, 0.233 | 0.413, 0.733 | 44 | Damped body response. Strong strikes also deflect the lens. |
| H19-WAVE | shockwave | 321–357 | 5.3500–5.9500 | 0.6000 | 0.76 | 0.349, 0.471 | 0.413, 0.233 | 0.413, 0.733 | 45 | Cyan double front traverses the curved surface and fades. |
| H19-FLOW | energy_transfer | 322–370 | 5.3667–6.1667 | 0.8000 | 0.60 | 0.349, 0.471 | 0.413, 0.233 | 0.413, 0.733 | 51 | Six moving arcs carry energy across seams and draw back. |
| H20-IN | energy_approach | 324–332 | 5.4000–5.5333 | 0.1333 | 0.29 | 0.515, 0.367 | 0.508, 0.173 | 0.508, 0.673 | 18 | ice blue dart. Position denotes target. The head enters later than the simulated launch. |
| H21-IN | energy_approach | 330–339 | 5.5000–5.6500 | 0.1500 | 0.34 | 0.652, 0.446 | 0.588, 0.219 | 0.588, 0.719 | 21 | rose-violet woven bolt. Position denotes target. The head enters later than the simulated launch. |
| H19-HEAL | spatial_repair | 331–370 | 5.5167–6.1667 | 0.6500 | 0.46 | 0.349, 0.471 | 0.413, 0.233 | 0.413, 0.733 | 45 | Raised plates return at staggered times and the fracture front retracts. |
| H20-BREAK | fracture_growth | 332–341 | 5.5333–5.6833 | 0.1500 | 0.37 | 0.515, 0.367 | 0.508, 0.173 | 0.508, 0.673 | 26 | Radial branching and torn seams extend from the contact. |
| H20-HIT | impact | 332–335 | 5.5333–5.5833 | 0.0500 | 0.43 | 0.515, 0.367 | 0.508, 0.173 | 0.508, 0.673 | 18 | Contact with ice blue dart. Flash and local dent. |
| H20-SHIFT | fragment_separation | 332–347 | 5.5333–5.7833 | 0.2500 | 0.33 | 0.515, 0.367 | 0.508, 0.173 | 0.508, 0.673 | 33 | The surrounding plates lift and twist on their own pivots. |
| H20-SPRAY | impact_fragments | 332–375 | 5.5333–6.2500 | 0.7167 | 0.30 | 0.515, 0.367 | 0.508, 0.173 | 0.508, 0.673 | 44 | Tangential sparks and chips fan out. Individual lifetimes vary. |
| H20-WAVE | shockwave | 332–368 | 5.5333–6.1333 | 0.6000 | 0.40 | 0.515, 0.367 | 0.508, 0.173 | 0.508, 0.673 | 43 | Cyan double front traverses the curved surface and fades. |
| H20-FLOW | energy_transfer | 333–381 | 5.5500–6.3500 | 0.8000 | 0.32 | 0.515, 0.367 | 0.508, 0.173 | 0.508, 0.673 | 45 | Six moving arcs carry energy across seams and draw back. |
| H22-IN | energy_approach | 335–343 | 5.5833–5.7167 | 0.1333 | 0.31 | 0.688, 0.585 | 0.609, 0.299 | 0.609, 0.799 | 24 | violet dart. Position denotes target. The head enters later than the simulated launch. |
| H21-BREAK | fracture_growth | 339–348 | 5.6500–5.8000 | 0.1500 | 0.44 | 0.652, 0.446 | 0.588, 0.219 | 0.588, 0.719 | 26 | Radial branching and torn seams extend from the contact. |
| H21-HIT | impact | 339–342 | 5.6500–5.7000 | 0.0500 | 0.51 | 0.652, 0.446 | 0.588, 0.219 | 0.588, 0.719 | 19 | Contact with rose-violet woven bolt. Flash and local dent. |
| H21-SHIFT | fragment_separation | 339–354 | 5.6500–5.9000 | 0.2500 | 0.39 | 0.652, 0.446 | 0.588, 0.219 | 0.588, 0.719 | 29 | The surrounding plates lift and twist on their own pivots. |
| H21-SPRAY | impact_fragments | 339–382 | 5.6500–6.3667 | 0.7167 | 0.35 | 0.652, 0.446 | 0.588, 0.219 | 0.588, 0.719 | 38 | Tangential sparks and chips fan out. Individual lifetimes vary. |
| H21-VIB | shield_vibration | 339–369 | 5.6500–6.1500 | 0.5000 | 0.34 | 0.652, 0.446 | 0.588, 0.219 | 0.588, 0.719 | 36 | Damped body response. Strong strikes also deflect the lens. |
| H21-WAVE | shockwave | 339–375 | 5.6500–6.2500 | 0.6000 | 0.47 | 0.652, 0.446 | 0.588, 0.219 | 0.588, 0.719 | 37 | Cyan double front traverses the curved surface and fades. |
| H21-FLOW | energy_transfer | 340–388 | 5.6667–6.4667 | 0.8000 | 0.38 | 0.652, 0.446 | 0.588, 0.219 | 0.588, 0.719 | 37 | Six moving arcs carry energy across seams and draw back. |
| H20-HEAL | spatial_repair | 342–379 | 5.7000–6.3167 | 0.6167 | 0.24 | 0.515, 0.367 | 0.508, 0.173 | 0.508, 0.673 | 34 | Raised plates return at staggered times and the fracture front retracts. |
| H22-BREAK | fracture_growth | 343–352 | 5.7167–5.8667 | 0.1500 | 0.40 | 0.688, 0.585 | 0.609, 0.299 | 0.609, 0.799 | 23 | Radial branching and torn seams extend from the contact. |
| H22-HIT | impact | 343–346 | 5.7167–5.7667 | 0.0500 | 0.46 | 0.688, 0.585 | 0.609, 0.299 | 0.609, 0.799 | 21 | Contact with violet dart. Flash and local dent. |
| H22-SHIFT | fragment_separation | 343–358 | 5.7167–5.9667 | 0.2500 | 0.35 | 0.688, 0.585 | 0.609, 0.299 | 0.609, 0.799 | 24 | The surrounding plates lift and twist on their own pivots. |
| H22-SPRAY | impact_fragments | 343–386 | 5.7167–6.4333 | 0.7167 | 0.32 | 0.688, 0.585 | 0.609, 0.299 | 0.609, 0.799 | 33 | Tangential sparks and chips fan out. Individual lifetimes vary. |
| H22-WAVE | shockwave | 343–379 | 5.7167–6.3167 | 0.6000 | 0.42 | 0.688, 0.585 | 0.609, 0.299 | 0.609, 0.799 | 33 | Cyan double front traverses the curved surface and fades. |
| H22-FLOW | energy_transfer | 344–392 | 5.7333–6.5333 | 0.8000 | 0.34 | 0.688, 0.585 | 0.609, 0.299 | 0.609, 0.799 | 34 | Six moving arcs carry energy across seams and draw back. |
| H21-HEAL | spatial_repair | 349–386 | 5.8167–6.4333 | 0.6167 | 0.28 | 0.652, 0.446 | 0.588, 0.219 | 0.588, 0.719 | 30 | Raised plates return at staggered times and the fracture front retracts. |
| H23-IN | energy_approach | 350–360 | 5.8333–6.0000 | 0.1667 | 0.38 | 0.785, 0.457 | 0.665, 0.225 | 0.665, 0.725 | 21 | rose-violet woven bolt. Position denotes target. The head enters later than the simulated launch. |
| H22-HEAL | spatial_repair | 353–390 | 5.8833–6.5000 | 0.6167 | 0.26 | 0.688, 0.585 | 0.609, 0.299 | 0.609, 0.799 | 28 | Raised plates return at staggered times and the fracture front retracts. |
| H23-BREAK | fracture_growth | 360–369 | 6.0000–6.1500 | 0.1500 | 0.49 | 0.785, 0.457 | 0.665, 0.225 | 0.665, 0.725 | 22 | Radial branching and torn seams extend from the contact. |
| H23-HIT | impact | 360–363 | 6.0000–6.0500 | 0.0500 | 0.56 | 0.785, 0.457 | 0.665, 0.225 | 0.665, 0.725 | 22 | Contact with rose-violet woven bolt. Flash and local dent. |
| H23-SHIFT | fragment_separation | 360–375 | 6.0000–6.2500 | 0.2500 | 0.43 | 0.785, 0.457 | 0.665, 0.225 | 0.665, 0.725 | 23 | The surrounding plates lift and twist on their own pivots. |
| H23-SPRAY | impact_fragments | 360–403 | 6.0000–6.7167 | 0.7167 | 0.39 | 0.785, 0.457 | 0.665, 0.225 | 0.665, 0.725 | 40 | Tangential sparks and chips fan out. Individual lifetimes vary. |
| H23-VIB | shield_vibration | 360–390 | 6.0000–6.5000 | 0.5000 | 0.38 | 0.785, 0.457 | 0.665, 0.225 | 0.665, 0.725 | 24 | Damped body response. Strong strikes also deflect the lens. |
| H23-WAVE | shockwave | 360–396 | 6.0000–6.6000 | 0.6000 | 0.52 | 0.785, 0.457 | 0.665, 0.225 | 0.665, 0.725 | 33 | Cyan double front traverses the curved surface and fades. |
| H23-FLOW | energy_transfer | 361–409 | 6.0167–6.8167 | 0.8000 | 0.41 | 0.785, 0.457 | 0.665, 0.225 | 0.665, 0.725 | 42 | Six moving arcs carry energy across seams and draw back. |
| H23-HEAL | spatial_repair | 370–408 | 6.1667–6.8000 | 0.6333 | 0.31 | 0.785, 0.457 | 0.665, 0.225 | 0.665, 0.725 | 34 | Raised plates return at staggered times and the fracture front retracts. |
| H24-IN | energy_approach | 376–392 | 6.2667–6.5333 | 0.2667 | 0.56 | 0.619, 0.542 | 0.569, 0.274 | 0.569, 0.774 | 15 | ice blue orb with spinning hoops. Position denotes target. The head enters later than the simulated launch. |
| H25-IN | energy_approach | 390–398 | 6.5000–6.6333 | 0.1333 | 0.31 | 0.327, 0.449 | 0.400, 0.220 | 0.400, 0.720 | 14 | ice blue dart. Position denotes target. The head enters later than the simulated launch. |
| H24-BREAK | fracture_growth | 392–401 | 6.5333–6.6833 | 0.1500 | 0.72 | 0.619, 0.542 | 0.569, 0.274 | 0.569, 0.774 | 18 | Radial branching and torn seams extend from the contact. |
| H24-CAM | camera_recoil | 392–406 | 6.5333–6.7667 | 0.2333 | 0.26 | 0.619, 0.542 | 0.569, 0.274 | 0.569, 0.774 | 19 | Brief camera recoil follows the heavy contact. |
| H24-HIT | impact | 392–395 | 6.5333–6.5833 | 0.0500 | 0.82 | 0.619, 0.542 | 0.569, 0.274 | 0.569, 0.774 | 12 | Contact with ice blue orb with spinning hoops. Flash and local dent. |
| H24-SHIFT | fragment_separation | 392–407 | 6.5333–6.7833 | 0.2500 | 0.63 | 0.619, 0.542 | 0.569, 0.274 | 0.569, 0.774 | 20 | The surrounding plates lift and twist on their own pivots. |
| H24-SPRAY | impact_fragments | 392–435 | 6.5333–7.2500 | 0.7167 | 0.58 | 0.619, 0.542 | 0.569, 0.274 | 0.569, 0.774 | 36 | Tangential sparks and chips fan out. Individual lifetimes vary. |
| H24-VIB | shield_vibration | 392–422 | 6.5333–7.0333 | 0.5000 | 0.56 | 0.619, 0.542 | 0.569, 0.274 | 0.569, 0.774 | 29 | Damped body response. Strong strikes also deflect the lens. |
| H24-WAVE | shockwave | 392–428 | 6.5333–7.1333 | 0.6000 | 0.77 | 0.619, 0.542 | 0.569, 0.274 | 0.569, 0.774 | 30 | Cyan double front traverses the curved surface and fades. |
| H24-FLOW | energy_transfer | 393–441 | 6.5500–7.3500 | 0.8000 | 0.61 | 0.619, 0.542 | 0.569, 0.274 | 0.569, 0.774 | 37 | Six moving arcs carry energy across seams and draw back. |
| H25-BREAK | fracture_growth | 398–407 | 6.6333–6.7833 | 0.1500 | 0.40 | 0.327, 0.449 | 0.400, 0.220 | 0.400, 0.720 | 17 | Radial branching and torn seams extend from the contact. |
| H25-HIT | impact | 398–401 | 6.6333–6.6833 | 0.0500 | 0.46 | 0.327, 0.449 | 0.400, 0.220 | 0.400, 0.720 | 15 | Contact with ice blue dart. Flash and local dent. |
| H25-SHIFT | fragment_separation | 398–413 | 6.6333–6.8833 | 0.2500 | 0.35 | 0.327, 0.449 | 0.400, 0.220 | 0.400, 0.720 | 18 | The surrounding plates lift and twist on their own pivots. |
| H25-SPRAY | impact_fragments | 398–441 | 6.6333–7.3500 | 0.7167 | 0.32 | 0.327, 0.449 | 0.400, 0.220 | 0.400, 0.720 | 34 | Tangential sparks and chips fan out. Individual lifetimes vary. |
| H25-WAVE | shockwave | 398–434 | 6.6333–7.2333 | 0.6000 | 0.42 | 0.327, 0.449 | 0.400, 0.220 | 0.400, 0.720 | 33 | Cyan double front traverses the curved surface and fades. |
| H25-FLOW | energy_transfer | 399–447 | 6.6500–7.4500 | 0.8000 | 0.34 | 0.327, 0.449 | 0.400, 0.220 | 0.400, 0.720 | 34 | Six moving arcs carry energy across seams and draw back. |
| H24-HEAL | spatial_repair | 402–441 | 6.7000–7.3500 | 0.6500 | 0.46 | 0.619, 0.542 | 0.569, 0.274 | 0.569, 0.774 | 32 | Raised plates return at staggered times and the fracture front retracts. |
| H26-IN | energy_approach | 406–417 | 6.7667–6.9500 | 0.1833 | 0.38 | 0.695, 0.382 | 0.613, 0.181 | 0.613, 0.681 | 14 | rose-violet woven bolt. Position denotes target. The head enters later than the simulated launch. |
| H25-HEAL | spatial_repair | 408–445 | 6.8000–7.4167 | 0.6167 | 0.26 | 0.327, 0.449 | 0.400, 0.220 | 0.400, 0.720 | 27 | Raised plates return at staggered times and the fracture front retracts. |
| H26-BREAK | fracture_growth | 417–426 | 6.9500–7.1000 | 0.1500 | 0.49 | 0.695, 0.382 | 0.613, 0.181 | 0.613, 0.681 | 16 | Radial branching and torn seams extend from the contact. |
| H26-HIT | impact | 417–420 | 6.9500–7.0000 | 0.0500 | 0.56 | 0.695, 0.382 | 0.613, 0.181 | 0.613, 0.681 | 15 | Contact with rose-violet woven bolt. Flash and local dent. |
| H26-SHIFT | fragment_separation | 417–432 | 6.9500–7.2000 | 0.2500 | 0.43 | 0.695, 0.382 | 0.613, 0.181 | 0.613, 0.681 | 23 | The surrounding plates lift and twist on their own pivots. |
| H26-SPRAY | impact_fragments | 417–460 | 6.9500–7.6667 | 0.7167 | 0.39 | 0.695, 0.382 | 0.613, 0.181 | 0.613, 0.681 | 25 | Tangential sparks and chips fan out. Individual lifetimes vary. |
| H26-VIB | shield_vibration | 417–447 | 6.9500–7.4500 | 0.5000 | 0.38 | 0.695, 0.382 | 0.613, 0.181 | 0.613, 0.681 | 24 | Damped body response. Strong strikes also deflect the lens. |
| H26-WAVE | shockwave | 417–453 | 6.9500–7.5500 | 0.6000 | 0.52 | 0.695, 0.382 | 0.613, 0.181 | 0.613, 0.681 | 24 | Cyan double front traverses the curved surface and fades. |
| H26-FLOW | energy_transfer | 418–466 | 6.9667–7.7667 | 0.8000 | 0.41 | 0.695, 0.382 | 0.613, 0.181 | 0.613, 0.681 | 25 | Six moving arcs carry energy across seams and draw back. |
| H27-IN | energy_approach | 420–429 | 7.0000–7.1500 | 0.1500 | 0.32 | 0.464, 0.612 | 0.479, 0.315 | 0.479, 0.815 | 16 | rose-violet dart. Position denotes target. The head enters later than the simulated launch. |
| H26-HEAL | spatial_repair | 427–465 | 7.1167–7.7500 | 0.6333 | 0.31 | 0.695, 0.382 | 0.613, 0.181 | 0.613, 0.681 | 22 | Raised plates return at staggered times and the fracture front retracts. |
| H27-BREAK | fracture_growth | 429–438 | 7.1500–7.3000 | 0.1500 | 0.40 | 0.464, 0.612 | 0.479, 0.315 | 0.479, 0.815 | 18 | Radial branching and torn seams extend from the contact. |
| H27-HIT | impact | 429–432 | 7.1500–7.2000 | 0.0500 | 0.46 | 0.464, 0.612 | 0.479, 0.315 | 0.479, 0.815 | 18 | Contact with rose-violet dart. Flash and local dent. |
| H27-SHIFT | fragment_separation | 429–444 | 7.1500–7.4000 | 0.2500 | 0.36 | 0.464, 0.612 | 0.479, 0.315 | 0.479, 0.815 | 19 | The surrounding plates lift and twist on their own pivots. |
| H27-SPRAY | impact_fragments | 429–472 | 7.1500–7.8667 | 0.7167 | 0.32 | 0.464, 0.612 | 0.479, 0.315 | 0.479, 0.815 | 20 | Tangential sparks and chips fan out. Individual lifetimes vary. |
| H27-WAVE | shockwave | 429–465 | 7.1500–7.7500 | 0.6000 | 0.43 | 0.464, 0.612 | 0.479, 0.315 | 0.479, 0.815 | 20 | Cyan double front traverses the curved surface and fades. |
| H27-FLOW | energy_transfer | 430–478 | 7.1667–7.9667 | 0.8000 | 0.34 | 0.464, 0.612 | 0.479, 0.315 | 0.479, 0.815 | 20 | Six moving arcs carry energy across seams and draw back. |
| H27-HEAL | spatial_repair | 439–476 | 7.3167–7.9333 | 0.6167 | 0.26 | 0.464, 0.612 | 0.479, 0.315 | 0.479, 0.815 | 15 | Raised plates return at staggered times and the fracture front retracts. |
| RETURN | loop_join | 458–480 | 7.6333–8.0000 | 0.3667 | 0.42 | 0.500, 0.500 | 0.500, 0.250 | 0.500, 0.750 | 7 | The vanes reopen. Continue into WELL at frame 0 without padding. |
