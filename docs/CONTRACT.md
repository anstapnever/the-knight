# The contract

One page that every agent got before the work started. It is the reason why the cave, the gold, the fire and the sound could be built at the same time.

A 71 s film, three.js r170, 1920x1080, 24 fps, no words, no voice. The exact times are in `src/timeline.js`.
**Goal: the viewer must not believe this is code.** Unreal detail of locations: every square metre has a story. Expensive animated feature, real materials, shapes a bit bolder than life.

## Look
An ancient underground temple, half natural cave, half carved by giants; a dragon's hoard. Dark blue-green cold air + hot gold and orange fire. One pale shaft of daylight falls through a hole in the vault onto the vessel on top of the gold. High contrast, but shadows stay readable (never a black hole), rich colour, no grey mud.

## World (one scene, 1 unit = 1 metre)
- x right, y up, +z toward the entrance and the usual camera. `src/land.js` holds the shared shape: HALL, POT (the vessel on the summit), SUN, HOLE, PUDDLE, BRAZ, COLS, GATE, `gold(x,z)`, `floor(x,z)`, `ground(x,z)`. Visible ground must follow `ground()` within ~5 cm where characters walk (|x|<7, z -14..14); loose things may stick out a little.
- Knight 1.9 m, dragon 14 m long stands around (-1, 0, 1), yaw about 20 degrees, head at 3..7 m; dead armours lie at the foot of the gold (the director places them, keep these spots free of tall things, radius 1.1): (-6.2,-3.2) (6.8,-2.6) (5.0,-9) (-7.6,3.2) (8.8,3.4) (-5.2,-9.6). The knight's paths (keep free): x -5..6, z -4..14 on the floor; climb from (4.5,-5) to the vessel.
- Cameras work mostly inside x -9..9, y .2..9, z -12..16 and look every way, also toward the entrance; wide shots stand near z 14..20.

## Engine
- `src/engine.js`: a film frame = average of 16..64 exposures; each has its own moment, lens point, sun point, sky direction and one of the fires (real shadow maps, soft by averaging). Never fake or bake shadows/AO. `K.lights` = fires (see `src/light.js`), at most 6 at once. The air pass draws the shaft of light and the glow around fires.
- `E.sunOnly(mesh)`: an invisible blocker for the sun only: the vault must not shade the ambient light, so real vault/walls have castShadow = false, and a sunOnly slab with the hole makes the shaft.
- Everything is a **pure function of t** (called out of order, sub-frame times). No Math.random / Date: `rng(seed)` from `src/lib/util.js`. `update(t,i,n,cam)` runs ~50 times per frame: < 1 ms, no allocation in big loops.
- Materials: `src/lib/mat.js` `surf({glsl})` for procedural looks; Tripo models: `src/assets.js` `model(name)`, `geo(name)`, `mat(name)`; Poly Haven CC0 textures in `tex/`. For metal the environment map matters: scene.environment is captured from the scene itself.
- Bevel everything. Roughness variation and history (dust, soot, drips, wear, wax, footprints) matter more than colour. Albedo .03 .. .8. Orange #D97757 belongs to the mascot only.
- GPU: RTX 3060 Ti, only ~3 GB free. New textures at most 2K and few. Triangles visible at once < 12 M in total.
- Tripo models (all in `models/`, unit = bounding box about 1, foot at y=0, front +z, thumbnails: run the turn film below): statue, column, gate, rock, brazier, goldpile, chest, goblet, teapot (vessel), sword, shield, helm_b, helm_c, helmet, dead_a (sitting), dead_b (kneeling), knight, dragon, dragon_head, claw, cockpit. The rock, column, gate, statue textures are rather saturated blue: tint through material.color / onBeforeCompile so everything belongs to one place.

## How to look at your work (often, with Read on the picture)
`PROF=<your name> python tools/shot.py dev/<you> <t1,t2> tmp/<you>_ 1280 720 24 "view=a"`; `src/dev/<you>.js` uses `stage()` from `src/dev/stage.js` (views by name or `&cam=px,py,pz,lx,ly,lz,fov,Lr`). Model sheet: `... tools/shot.py turn 0 tmp/<you>_m 400 400 1 "m=rock,gate"`. The GPU is shared by several people: one render at a time, each < 1 minute. Temporary files only in `tmp/`. Do not touch other people's files; shared files (engine, land, light, timeline, assets, lib) only through the director: say in the final report what you would change.

## Notes
- shot.py uses ANGLE d3d11 (OpenGL lost its context on this machine). Always set PROF to your own name.
- `K.lights` give the light of fires; visible flames are drawn by `src/fx`. The sun is dark outside of its shadow map.
