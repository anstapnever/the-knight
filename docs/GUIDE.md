# How to make a film like THE KNIGHT

One person, one computer with an RTX 3060 Ti, Opus 5.6 in Claude Code and Tripo Studio. From the first picture prompt to the finished
file it took about four hours, and about one of them was the final render. Here is the whole way, step by step, with the things that went wrong.

| step | you get |
|---|---|
| [1. The story](#1-the-story-on-one-page) | one page, every shot with its time |
| [2. The list of models](#2-the-list-of-models) | what has to be made, and what does not |
| [3. The models](#3-the-models-in-tripo) | 21 GLB files |
| [4. Lighter meshes](#4-lighter-meshes) | files a browser can hold |
| [5. The skeletons](#5-the-skeletons) | models that can move |
| [6. One clock](#6-one-clock-and-one-contract) | the skeleton of the film |
| [7. The camera and the light](#7-the-camera-and-the-light) | pictures that look filmed |
| [8. The place, the gold, the fire](#8-the-place-the-gold-the-fire) | a world around the models |
| [9. The acting](#9-the-acting) | characters, not puppets |
| [10. The sound](#10-the-sound) | music and every step |
| [11. The checks](#11-the-checks) | mistakes found before the render |
| [12. The render](#12-the-render) | the film |

You do not have to write code. You give Opus 5.6 the [prompt](../PROMPT.md) and the models, look at the pictures, and say what is wrong. This guide shows
what to ask for and what to look at.

## 1. The story on one page

Write a table: time, what the camera sees, what happens. No code yet. The film needs four things:

- **The first second is already the middle of something.** Here fire hits a shield on frame 1.
- **A wish you can see.** One golden vessel shines on top of the hill of gold.
- **Three tries, each one ends worse.** The shield burns, the sword bends, the dragon catches the knight.
- **A turn that explains the beginning again.** At 0:05 a "dead" helmet behind the knight snaps shut. You notice it only when you watch the film a second time.

Then read the table to somebody who knows nothing. If they do not laugh or worry in the right place, change the table, not the picture.

## 2. The list of models

Go through the table and write down every object. Then split the list:

| make it in Tripo | make it in code |
|---|---|
| things with a character: armour, dragon, teapot, statue | things there are thousands of: coins, embers, dust |
| things the camera comes close to | things that change all the time: fire, smoke, steam, water |
| things with carving, engraving, wear | the big shape of the place: cave walls, floor, the hill |

And two rules that save work:

- **A close-up needs its own model.** The whole dragon is 14 m long, so its head is soft when it fills the frame. The film has a separate head, paw and chest,
  and swaps them in for the close shots.
- **One model can play many parts.** Two bodies and two helmets make six fallen knights. One column, cut by a script, makes a ruined hall.

## 3. The models in Tripo

![All 21 models](guide/cast.jpg)

Picture prompt, picture, HD model, GLB. The exact 21 prompts, the settings and the rules for writing your own are in **[MODELS.md](MODELS.md)**.

Look at every model from four sides before you go on. The repository has a page for that:

```bash
python tools/shot.py turn 0 out/look_ 420 420 1 "m=knight,helmet,dragon"
```

Check three things: is it hollow where it should be, is anything glued together that has to move, is the back as good as the front.

## 4. Lighter meshes

The models come with 500,000 triangles, the dragon with 5 million. That is great for a close-up and too much for 21 models at once.

- What the camera touches keeps everything: knight, helmet, head, paw, cockpit, teapot.
- The rest goes down to 60,000 to 200,000. The dragon goes from 5 million to 700,000.
- Things that lie in the gold go down again, to 6,000 to 36,000.

[`tools/prep.py`](../tools/prep.py) does it. It uses Blender without a window, for this one job. Weld the points before you decimate, or the
texture seams open up and you see small holes. Everything after this step is three.js.

## 5. The skeletons

![The parts of the knight, one colour for each bone](guide/rig-knight.jpg)

Automatic rigging is made for lighter meshes, so the skeletons here come from a script: [`tools/rig.py`](../tools/rig.py). The idea is simple:

1. Draw the model on a grid with numbers (the picture above).
2. Read the positions of the joints from the grid.
3. Give each piece of the surface to the nearest bone, and measure the distance **along the surface**, not through the air. Then an arm that hangs next to the hip does
   not pull the hip.
4. Armour is stiff. The border between two plates is only a few millimetres soft. The dragon is an animal, there the border is wide.

![The dragon with 56 bones](guide/rig-dragon.jpg)

The knight has 27 bones, the dragon 56. **The numbers in `rig.py` belong to my models.** Yours will have the joints in other places. Give Opus the grid pictures of your
models and ask it to measure the joints again; the rest of the script stays the same.

## 6. One clock and one contract

- [`src/timeline.js`](../src/timeline.js) holds every cut and every event: when the sword hits, when the pupil narrows, when the helmet closes. Picture, fire, coins and sound
  all read this one file. Move a number and everything moves together.
- **Everything is a pure function of time.** Ask for second 31.4 and you always get the same frame. That is why two browsers can render at once and why you can fix one shot
  without rendering the film again.
- [`docs/CONTRACT.md`](CONTRACT.md) is one page about scale, axes, free paths and limits. With it several agents can build the cave, the gold, the fire and the sound
  at the same time and never touch the same file.

## 7. The camera and the light

This is the step that turns "a 3D scene" into "a film". In [`src/engine.js`](../src/engine.js) **one frame is the average of 96 exposures**. Each exposure has its own moment, its own
point on the lens, its own point on the lamp and its own piece of sky, with a real shadow map. Motion blur, soft focus and soft shadows come out of the average, nobody has to fake them.

- Dark blue-green air against hot gold and orange fire. Two colours, one fight.
- One pale shaft of daylight falls on the vessel, so the eye knows where to go.
- The fires really light the scene, and there are never more than six at once.
- Black is never empty. There is always a little light in the shadows.
- The lens is close and low for the knight, and it never flies around just because it can.

## 8. The place, the gold, the fire

![The hill of gold](stills/climb.jpg)

- **The cave** ([`src/cave`](../src/cave)): a rock shell from a formula, carved walls, floor slabs, water, banners. The stone models were bluer than the walls, so a shader pulls all
  of them to one colour and adds the same dust and moss. **Do this with every model.** It is what puts them in one place.
- **The gold** ([`src/gold`](../src/gold)): 467,000 coins, each one lies on the ones below. The feet of the knight and the tail of the dragon leave tracks in them, and the landslide is calculated
  coin by coin.
- **The fire** ([`src/fx`](../src/fx)): not pictures of fire but a cloud with a temperature, and the camera looks through it step by step. It hits the shield, spreads, and leaves soot in the air.

![The fire and the shield](stills/hook.jpg)

## 9. The acting

![The reveal](stills/reveal.jpg)

[`src/act.js`](../src/act.js) holds every pose, [`src/shots.js`](../src/shots.js) every camera.

- Before a big move there is a small one the other way. After it something still swings: the plume, the cloth, the coins.
- Steps come from the distance, not from the clock, so feet do not slide.
- A pause is acting too. The helmet comes off, and for a second nothing happens.
- The small ones inside are fur, a face with a few emotions and two arms ([`src/mascot`](../src/mascot)). When the little one waves, the big empty arm of the armour waves with it.

## 10. The sound

No samples: [`audio`](../audio) builds everything with numpy. One tune in many costumes. It is danger in the horns, then a heroic climb, then a music box,
and at the end a waltz for the tea party. Every clang, coin and door takes its time from the same `timeline.js`. The finished track is at -17 LUFS.

Look at the sound too: `python audio/check.py` draws it and checks that the hits sit on their moments.

## 11. The checks

Most mistakes are invisible on a beautiful still. Look at rows of frames, and let scripts look at the numbers:

| check | what it finds |
|---|---|
| `python tools/clip.py 0.25` | who is inside whom, in centimetres |
| `python tools/jumps.py frames/final` | sudden jumps that are not cuts |
| `python tools/qa.py frames/final` | missing, dark or frozen frames |
| `python tools/strip.py frames/final out/strip.jpg 8 700 796 6` | a sheet of consecutive frames for your eyes |

What they and my eyes found in this film:

- **The chest of the dragon changed in one frame.** The body and the detailed chest are two models. Now a burst of steam covers the moment of the swap.
- **The eye looked past the knight.** The pupil was painted on the ball. Now it is placed along the line to the camera.
- **The view jerked while it flew past the helmets.** Six helmets at one speed is a blur. Now the camera slows down at each of them.
- **The goblet appeared in the hand.** It is there from the first frame of the shot now.
- **The fire turned into a flat orange wall near the lens.** The flame gets thinner there now.
- **The render died halfway.** The render script now tries again and goes on with the frame it stopped at.

## 12. The render

```bash
python make.py --draft
python make.py
```

First the small version. Watch it twice: once for the story, once for the mistakes. Fix the table, the pose or the light, delete only the frames of that shot, and run it again.
Then the full one: 1704 frames, about 27 frames a minute on an RTX 3060 Ti, about an hour.

## Make your own

Keep the engine, the clock and the checks. Change four things: **the table** (step 1), **the models** (step 3), **the poses** (step 9) and **the tune** (step 10).
Start with something small: one place, two characters, 20 seconds, 8 models.
