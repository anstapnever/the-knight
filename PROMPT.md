# THE KNIGHT: the prompt

First make the 21 models from [docs/MODELS.md](docs/MODELS.md) and put them into a folder `glb`. Then paste everything below the line into Opus 5.6 in Claude Code,
in the same folder. You need Chrome, ffmpeg, Blender, Python 3.11+ with `numpy`, `scipy`, `numba`, `opencv-python`, `scikit-image`, `pillow` and `playwright`, and a GPU
like an RTX 3060 Ti or better.

This is the production brief of the film, cleaned up into one piece. Want another film? Keep the rules, and replace
**THE STORY**, **THE MODELS**, **THE PLACE** and **THE SHOTS**.

---

Make a 71-second animated film, **THE KNIGHT**. three.js for the picture, Python for the music and every sound. The models in `glb` were made in Tripo. Everything
else is code: the place, the coins, fire, smoke, water, the small characters, skeletons, animation, camera, light, sound. No video model, no audio samples, no voice, no text in the
frame except the title at the end. Blender may only make meshes lighter, without a window. It never renders and never animates.

The viewer must not believe that this is code. The bar is an expensive animated feature: real materials, shapes a bit bolder than life, a place where every square metre
has a story.

Work on your own from start to finish. Do not hurry. Look at your own frames, fix what is weak, then render the final film and check it.

## WHAT TO DELIVER

1. **the-knight.mp4**: 1920x1080, 24 fps, 71 s = 1704 frames, H.264, yuv420p, BT.709, AAC 48 kHz.
2. **The source**: one command builds the meshes, the sound, the frames and the MP4.
3. All rendered frames stay on disk, so a fix never means rendering the whole film again.

## THE STORY

A knight comes for the treasure of a dragon. Fire takes the shield. The scales bend the sword. The knight runs up a hill of gold past the empty armour of those who came before,
stretches a hand out for a shining vessel, one centimetre is missing, and a claw picks the knight up by the collar like a kitten. The dragon roars and lifts the helmet off like a lid.

Inside the armour sits a small furry creature. It blinks and waves, and the empty steel arm waves with it. The pupil of the dragon goes huge. Its chest opens with steam:
inside is a cockpit, and a second creature in pilot goggles waves back. Then the helmets of the dead pop open, one after another. Everybody here is alive, everybody is a friend,
and the holy vessel is a teapot. They drink tea.

A clang at the gate: a new knight. Everybody freezes, helmets shut, armours fall down "dead", the hatch closes, the eyes of the dragon light up, and the fire comes again.

- **The end starts the beginning again.** In the third shot a "dead" helmet behind the knight snaps shut. You see it only the second time.
- The first half is a serious adventure. Never wink before the helmet comes off.

## THE MODELS

`knight` (empty, no helmet), `helmet`, `sword`, `shield`, `dragon`, `dragon_head` (roaring), `claw`, `cockpit` (chest with open doors), `teapot`, `goblet`, `chest`, `goldpile`, `dead_a` (sitting),
`dead_b` (kneeling), `helm_b`, `helm_c`, `column`, `gate`, `statue`, `brazier`, `rock`.

- **Look at each model from four sides first**, and write down its size, its front and what is wrong with it.
- What fills the frame keeps all its triangles. The rest gets lighter: 60,000 to 200,000, the dragon 700,000. Weld the points before you decimate, or the seams open.
- **Skeletons are your own work.** Draw every character on a grid with numbers, read the joints from it, give each piece of the surface to the nearest bone along the surface, not through the air.
  Armour plates are stiff with a border of a few millimetres. The dragon is soft. Colour every bone, look at it, bend every joint to its limit, look again.
- The head, the claw and the cockpit are detailed parts for close-ups. They sit on the skeleton of the big dragon, and the body hides under them. Never show the moment of a swap:
  use a cut or a burst of steam.
- Pull all materials into one place: the same dust in the hollows, the same moss, the same stone colour. 21 separate objects must look like one world.

## THE HEROES

- **The knight**: 1.9 m, heavy, brave, a bit clumsy. The plume and the cloth are always half a second late.
- **The dragon**: 14 m. Slow, because it is big. It moves the head first, then the neck, then the body. The eye is its face.
- **The small ones**: a blocky felt creature in warm terracotta (#D97757), one soft box for head and body, two stubby arms, real fur in shells, a knitted scarf, big glossy eyes.
  This orange belongs only to them. It must be the friendliest thing in the film.

## THE PLACE

An underground temple, half cave, half carved by giants. Dark blue-green cold air against hot gold and orange fire. One pale shaft of daylight falls through a hole in the vault onto the
vessel on the hill of gold. Shadows stay readable, never a black hole.

- **The gold is real.** Hundreds of thousands of coins, each one with an edge, a face and wear, each one lying on the coins below. Feet and the tail leave tracks. A landslide is
  calculated coin by coin. Between the coins: goblets, a crown, swords, chests.
- **The fire has a body.** March through a cloud with a temperature: white-yellow core, orange, dark red, soot. It hits the shield, spreads around it and lights the whole cave.
- **The cave has a history.** Ruined columns, wall reliefs, banners, candles with wax, puddles that reflect the fire, dust, old camps of old knights.
- One scale: 1 unit = 1 m.

## THE SHOTS

| time | shot |
|---|---|
| 0.0 - 2.6 | **Fire.** Low, next to the shield. The stream hits it, the knight slides back over the coins, the edge of the shield glows. |
| 2.6 - 4.6 | **The head.** Over the shoulder of the knight. Out of the smoke comes a head as big as the knight. |
| 4.6 - 6.4 | **The peek.** Close on the helmet. Far behind, out of focus, a dead helmet snaps shut. |
| 6.4 - 8.8 | **The wish.** Wide. The hill of gold, the shaft of light, the vessel on top, the dragon in between. |
| 8.8 - 10.4 | **The shield.** Red hot, it falls into a puddle. Steam. |
| 10.4 - 14.2 | **The run.** From the side. The tail sweeps the coins, the knight rolls under it. |
| 14.2 - 16.6 | **The sword.** It hits the scales and bends into an L. The knight shakes with it. |
| 16.6 - 18.0 | **The eye.** It looks down at the sword. The pupil gets narrow. |
| 18.0 - 23.5 | **The climb.** Two shots. The gold slides under the feet, the armour of the dead looks on. |
| 23.5 - 26.5 | **One centimetre.** A steel hand, a shining vessel, a shadow. |
| 26.5 - 29.0 | **Caught.** Hanging from a claw, legs still running. |
| 29.0 - 32.5 | **The roar.** Mouth against helmet. Plume, cloth and coins fly. |
| 32.5 - 35.0 | **The lid.** The claw lifts the helmet off. Silence. |
| 35.0 - 39.5 | **The reveal.** Somebody small looks out of the collar, blinks, waves. The steel arm waves too. |
| 39.5 - 41.5 | **The eye again.** Narrow, then huge. |
| 41.5 - 47.0 | **The chest.** Click, steam, two doors, a cockpit, a pilot in goggles who waves back. |
| 47.0 - 49.0 | **Two of them.** They look at each other. |
| 49.0 - 54.0 | **The dead.** The camera passes the armours, and the helmets pop open one by one. |
| 54.0 - 60.0 | **Tea.** Two shots. Everybody on the gold, the vessel pours, the goblets clink. |
| 60.0 - 62.5 | **The gate.** A clang. A new knight against the light. Everybody freezes. |
| 62.5 - 65.5 | **The scramble.** Three fast shots: helmets shut, armours fall, the hatch closes, the eyes light up. |
| 65.5 - 67.5 | **Through the eyes of the new knight.** The fire fills the frame. |
| 67.5 - 71.0 | **The title.** |

## THE PICTURE

- **One film frame is the average of 96 exposures.** Each has its own moment inside the shutter, its own point on the lens, its own sub-pixel offset, its own point on the lamp and one direction
  of the sky, with real shadow maps. Motion blur, depth of field, soft shadows and clean edges all come from this one honest average.
- The fires are real lights with shadows, at most six at once.
- For metal the reflections are everything: capture the surroundings from the scene itself.
- The camera stands where a person with a camera could stand. Low and close for the knight, far and calm for the dragon.
- When it flies past several things, it slows down at each of them.
- Filmic tone curve, fine grain, a light vignette, a little glow around fire.

## THE LAW OF MOVEMENT

- Weight goes before the move: wind-up, effort, stop, settle. After it something still swings.
- Every action has a visible result. A step moves coins, a hit makes sparks, a roar bends the plume.
- Feet do not slide. Steps are driven by distance, not by time.
- A joke needs a pause before it. Hold it one second longer than feels right.
- Nothing appears or changes in the middle of a shot. If a thing is in the hand, it is there from the first frame.
- Judge motion on strips of consecutive frames, never on one beautiful still.

## SOUND

All synthesized with numpy, no samples. -17 LUFS, true peak under -1 dBTP.

- One tune in many costumes: glass for the vessel, horns for danger, a big climb, a music box for the reveal, a canon for the helmets, a waltz for the tea. Write your own notes.
- Every accent of the music sits on a moment of the picture.
- Fire is a deep roar with crackle, the cave answers with a long echo, coins ring in many sizes, steel is heavy.
- When the helmet comes off, take almost everything away.

## HOW TO BUILD IT

- **One clock.** One file, `timeline.js`, holds the shots and every event. Picture, fire, coins, sound and checks all read it.
- **Everything is a pure function of time**, so any frame can be rendered alone and several browsers can render at once.
- **Stand-ins first.** The whole film as a strip with rough poses. Fix the staging there.
- **Write a contract.** Scale, axes, free paths, budgets and rules on one page. Then the cave, the gold, the fire and the sound can be built at the same time by agents that never
  touch the same file. Skeletons, acting and cameras stay in one hand.
- The GPU has 8 GB. Heroes get 4K textures, the rest 2K.

## CHECKS

- Read the whole film with the sound off. If one moment is not clear, change the acting, not the sound.
- A script measures who is inside whom, in centimetres, through the whole film. Fix everything that the camera can see.
- A script looks for sudden jumps between neighbouring frames that are not cuts.
- The eyes look at what they should look at, in every shot.
- Look at sheets of all 1704 frames, not at a selection.
- If the render dies, it goes on with the frame it stopped at.
- Check the finished file: 1704 frames, 71 s, no black or frozen frames, loudness, and every sound on its frame. Say honestly what you could not check.
