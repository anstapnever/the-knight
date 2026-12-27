<p align="center">
  <img src="docs/stills/hero.jpg" alt="The Knight: a dragon holds a small knight in the air by the neck">
</p>

<h1 align="center">THE KNIGHT</h1>

<p align="center">
  A 71-second animated film about a knight, a dragon and the wrong treasure.<br>
  Models from Tripo. Everything else is code: the cave, the gold, the fire, the acting, the camera and every sound.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/made_with-Opus_5.6-D97757?style=for-the-badge" alt="Made with Opus 5.6">
  <img src="https://img.shields.io/badge/3D_models-Tripo-c9962f?style=for-the-badge" alt="3D models: Tripo">
  <img src="https://img.shields.io/badge/three.js-r170-1f3f3a?style=for-the-badge&logo=threedotjs&logoColor=white" alt="three.js r170">
  <img src="https://img.shields.io/badge/coins-467,000-8a6a1c?style=for-the-badge" alt="467,000 coins">
</p>

<p align="center">
  <b><a href="docs/GUIDE.md">The guide</a></b> ·
  <a href="PROMPT.md">The prompt</a> ·
  <a href="docs/MODELS.md">21 model prompts</a> ·
  <a href="film/the-knight.mp4">Watch the film</a> ·
  <a href="#make-your-own">Make your own</a> ·
  <a href="#run-it">Run it</a>
</p>

---

<p align="center"><img src="docs/preview.webp" alt="Preview of the film" width="100%"></p>

## What is here

| | |
|---|---|
| **[The guide](docs/GUIDE.md)** | the whole way in 12 steps, from one page of story to the finished file, with everything that went wrong |
| **[The prompt](PROMPT.md)** | paste it into Opus 5.6 in Claude Code |
| **[The 21 models](docs/MODELS.md)** | the exact picture prompt and the Tripo settings for every one of them |
| **The source** | camera, light, gold, fire, skeletons, acting, sound and the scripts that check it all |

## The story

| | |
|---|---|
| ![Fire on the shield](docs/stills/hook.jpg) | ![The dragon](docs/stills/head.jpg) |
| A knight comes for the treasure of a dragon. | The dragon does not agree. |
| ![The climb](docs/stills/climb.jpg) | ![The vessel](docs/stills/reach.jpg) |
| No shield, no sword, but the way up is free. | One more centimetre... |
| ![The roar](docs/stills/roar.jpg) | ![Inside the armour](docs/stills/reveal.jpg) |
| ...and that is the end of the knight. | Or not. Somebody lives in the armour. |
| ![Inside the dragon](docs/stills/cockpit.jpg) | ![The tea party](docs/stills/tea.jpg) |
| Somebody lives in the dragon too. | And the treasure is a teapot. |

## The models

<p align="center"><img src="docs/guide/cast.jpg" alt="All 21 models of the film" width="100%"></p>

Each one was a text prompt, then a picture, then a model with half a million triangles (5 million for the dragon). They are not in this repository, because the
idea is that you make your own: all 21 prompts are in **[MODELS.md](docs/MODELS.md)**.

## Make your own

1. Install [Python](https://www.python.org/), Chrome, [ffmpeg](https://ffmpeg.org/) and [Blender](https://www.blender.org/) (only for making meshes lighter).
2. Make the models in [Tripo Studio](https://tripo.pxf.io/vDM3zj?p.invite_code=CUYAVQ) with the prompts from [MODELS.md](docs/MODELS.md) and put them into a folder `glb`.
3. Open Opus 5.6 in Claude Code in the same folder and paste **[PROMPT.md](PROMPT.md)**.

For your own film, change four parts of the prompt: **THE STORY**, **THE MODELS**, **THE PLACE** and **THE SHOTS**. The rest is about light, camera, weight, sound
and checks, and it works for any story. You will get your own version, not a copy of this one frame by frame.

## How it works

| Part | How it is made |
|---|---|
| The camera | every frame is the average of 96 exposures, each with its own moment, lens point, lamp point and sky direction ([`engine.js`](src/engine.js)) |
| The models | Tripo H3.5, then made lighter and welded by a script ([`prep.py`](tools/prep.py)) |
| The skeletons | 27 bones for the knight, 56 for the dragon, weights measured along the surface ([`rig.py`](tools/rig.py), [`rig.js`](src/rig.js)) |
| The acting | every pose as a function of time ([`act.js`](src/act.js)), every camera ([`shots.js`](src/shots.js)) |
| The gold | 467,000 coins that lie on each other, take tracks and slide ([`gold`](src/gold)) |
| The fire | volumetric, marched through step by step, it breaks on the shield ([`fx`](src/fx)) |
| The cave | a rock shell from a formula, carved walls, water, banners, candles ([`cave`](src/cave)) |
| The small ones | fur in shells and a face with emotions, all code ([`mascot`](src/mascot)) |
| The sound | one tune in many costumes and every clang, synthesized with numpy ([`audio`](audio)) |

Everything is a pure function of time, so frames render in any order, and the render can stop and go on.

**Numbers:** 26 shots and a title, 1704 frames at 24 fps, 1920x1080, about an hour of rendering on one RTX 3060 Ti.

## Run it

You need Python 3.11+, Chrome, ffmpeg, Blender, a GPU with 8 GB and your 21 models in `glb`.

```bash
pip install -r requirements.txt
python make.py --check
python make.py --draft
python make.py
```

The first line after the install tells you which models are missing. The draft is a small quick version. The last one makes the full film in `out/the-knight.mp4`.

**One thing to know:** the joints in [`rig.py`](tools/rig.py) are measured on my models. Yours will be a little different, so ask Opus to measure them again
([step 5 of the guide](docs/GUIDE.md#5-the-skeletons)).

## Credits

Made with Opus 5.6 and [Tripo](https://tripo.pxf.io/vDM3zj?p.invite_code=CUYAVQ). This project is sponsored by Tripo, and the Tripo links are partner links:
the code `CUYAVQ` gives you 500 bonus credits. Rock scan: [Poly Haven](https://polyhaven.com/), CC0. [three.js](https://threejs.org/), MIT.
