# The 21 models: prompts and settings

![All the models](guide/cast.jpg)

Every model starts as one picture. These are the exact picture prompts from the film. The models themselves are not in this
repository: make your own from the same prompts, they will be a little different and that is fine.

## The settings

1. Open [Tripo Studio](https://tripo.pxf.io/vDM3zj?p.invite_code=CUYAVQ) (code `CUYAVQ`, 500 bonus credits; partner link).
2. **Generate Image**: paste a prompt from below. Take the picture where the whole object is visible and nothing is cut off.
3. **Generate HD Model** from that picture: model **H3.5**, **500k** triangles (5M for the dragon), **8K** texture, **PBR** on.
4. **Export** as **GLB** with 4K textures. Save it into the `glb` folder under the name in the heading: `glb/knight.glb`, `glb/helmet.glb`...
5. `python make.py --check` tells you which ones are still missing.

## How to write a picture prompt that becomes a good model

- **One object, whole, with a margin.** "Whole object visible with 10 percent margin." What is outside of the picture has to be guessed.
- **Flat light, plain grey background.** "Even soft studio light, plain light grey background." Strong shadows get painted into the texture.
- **Nothing that is not solid.** No fire, no smoke, no glow. Those are added in the engine.
- **Say what is empty.** "HEADLESS and hollow: no helmet, no head, no person." Otherwise somebody will be inside.
- **Separate what has to move.** "All four legs clearly separated", "fingers separated with gaps". Two things that touch become one piece.
- **One sentence of style in every prompt.** Here it is "Premium animated feature film, realistic physically based materials, crisp detail". That is
  what makes 21 separate objects look like one film.
- **Parts of one creature come from one picture.** Give the first picture as a reference and start with "Make a detail asset of the SAME dragon".

## The knight

### `knight`

The hero has to be empty: the reveal happens inside the collar. Arms away from the body, fingers apart, so a skeleton can go in.

```text
One full suit of medieval plate armor standing alone, completely EMPTY and HEADLESS: there is no helmet, no head, no person, only a wide open round steel collar at the top through which you look into the dark hollow chest. Front view, perfectly symmetrical A-pose, arms straight and held 45 degrees away from the body, legs apart, fingers of the gauntlets separated. Stocky heroic proportions: huge barrel-shaped breastplate, big layered pauldrons, short strong legs, large sabatons. Polished but battle-worn steel with scratches, dents and soot, engraved dragon-hunt relief along the edges, brass rivets, brass trim, brown leather straps with buckles, chainmail visible at elbows, armpits and knees, short torn dark-red cloth tassets at the waist. No cape, no weapon. Premium animated feature film character design, realistic physically based materials, crisp hard surface detail. Entire figure from the collar to the soles visible with 10 percent margin. Even soft studio light, plain light grey background, no shadow on the wall, no text.
```

### `helmet`

A separate model, because a claw takes it off.

```text
One medieval knight great helmet, a big rounded steel helm with a closed visor: one long narrow horizontal eye slit, rows of small breathing holes, brass cross-shaped reinforcement, brass rivets, engraved relief of vines and flames along the edges, a tall dark-red feather plume flowing back from the crest. Polished but battle-worn steel with scratches, dents and soot. Empty, hollow, open at the bottom, no head, no neck, no armor below. Three-quarter front view, whole helmet and plume visible with 10 percent margin. Premium animated feature film prop, realistic physically based materials, crisp hard surface detail. Even soft studio light, plain light grey background, no text.
```

### `sword`

In the film it bends into an L. A row of small bones along the blade does it.

```text
One medieval knight longsword standing perfectly vertical, blade up, wide straight steel blade with a fuller and tiny engraved runes, nicks along the edge, heavy brass crossguard shaped like two dragon heads, grip wrapped in dark-red leather with brass wire, round brass pommel with a garnet. Flat front view, whole sword visible with 8 percent margin. Premium animated feature film prop, realistic physically based materials, crisp hard surface detail. Even soft studio light, plain light grey background, no text.
```

### `shield`

Glows red after the fire. The glow is a shader on top of this texture.

```text
One heavy medieval knight shield, large heater shape, curved forged steel plate with thick riveted brass rim, embossed relief of a rearing dragon in the middle, dark-red enamel field chipped and scratched, dents, burn marks, soot at the top edge. Front view slightly turned to three-quarter so that the curvature and thickness are visible, whole object with 10 percent margin. Premium animated feature film prop, realistic physically based materials, crisp hard surface detail. Even soft studio light, plain light grey background, no text.
```

## The dragon

### `dragon`

The only model made at 5 million triangles. Everything has to be clearly separated: legs, wings, tail.

```text
One enormous ancient dragon, full body, strict side view three-quarter turned slightly to camera, standing calmly on four thick legs in a neutral rigging pose, all four legs clearly separated, long S-shaped neck, massive heavy head with swept back horns, jaw slightly open showing teeth, long tapering tail stretched straight back, two large leathery wings raised and half open, clearly separated from the body and from each other. Broad barrel chest with big overlapping golden-bronze belly plates that look like layered armor plates. Scales are very dark emerald green, almost black on the back, worn old gold on the belly, throat and horns, ember-orange glow only in the eyes. Extremely detailed: thousands of individual overlapping scales, scars, broken horn tip, torn wing membrane edges, wrinkles around the eyes, heavy claws. Majestic and frightening. Premium animated feature film creature design, realistic physically based materials. The whole body with tail tip and wing tips visible with 8 percent margin. Even soft studio light, plain light grey background, no fire, no smoke, no text.
```

### `dragon_head`

Made from the picture of the dragon as a reference, for the close-ups and the roar.

```text
Make a detail asset of the SAME dragon: only its HEAD with the first half meter of the neck, cut cleanly at the neck like a bust, no body, no legs, no wings. Exactly the same horns, dark emerald and gold scales, spikes and orange eyes as in the picture. Mouth opened WIDE in a roar, about 45 degrees, upper and lower jaw clearly separated, every tooth separate, big dark-red tongue lying in the lower jaw, throat visible as a dark tunnel. Strict side view turned slightly to the camera. Extremely crisp scales, wrinkles around the eyes, nostrils, scars. The head fills the frame with 8 percent margin. Even soft studio light, plain light grey background, no fire, no smoke, no text.
```

### `claw`

Same reference. This hand lifts the knight and takes the helmet off.

```text
Make a detail asset of the SAME dragon: only its FRONT FOREARM with the PAW, cut cleanly above the elbow, no body. Same dark emerald scales and old gold accents. The forearm hangs down from the top of the frame, the paw is relaxed and slightly open like a hand: one long index finger with a big curved golden-bronze claw pointing down and stretched forward, the other three fingers and thumb half curled, all fingers clearly separated with gaps between them. Extremely crisp overlapping scales, knuckle wrinkles, chipped claws. Side view turned slightly to the camera, whole object with 8 percent margin. Even soft studio light, plain light grey background, no text.
```

### `cockpit`

Same reference. Generated with the doors open; closing them is animation.

```text
Make a detail asset of the SAME dragon: only the front of its CHEST, strict FRONT view, cut out like a round hatch section, no head, no legs, no wings. The gold-bronze belly plates in the middle are swung OPEN to the left and right like two double doors on heavy brass hinges, showing that the dragon is a machine: inside the chest is a cozy hollow round cockpit cabin like a tiny steampunk submarine: worn red leather pilot seat in the middle, EMPTY, nobody inside, many round brass gauges, two long levers with round wooden knobs, copper pipes, valves, pull chains, small warm glowing lamps, a tiny shelf with a teacup, riveted copper walls. The opening is surrounded by a ring of the same dark emerald scales. Symmetrical, deep hollow interior clearly visible, whole object with 8 percent margin. Extremely crisp detail. Even soft studio light, plain light grey background, no text.
```

## The treasure

### `teapot`

The treasure. It must look like a holy relic for 50 seconds and like a teapot for the last 15.

```text
One magical ancient golden teapot, tall and ornate like a legendary treasure, full round belly on a decorated foot, long elegant curved spout on the left, big curved handle on the right, domed lid with a dragon-shaped knob, rich engraved relief of knights and dragons around the body, inlaid deep red garnets and small emeralds, polished warm gold with darker patina in the grooves. Side view, whole object visible with 10 percent margin, spout and handle clearly separated from the body. Premium animated feature film prop, realistic physically based materials, crisp engraved detail. Even soft studio light, plain light grey background, no text.
```

### `goblet`

The tea cups.

```text
One ornate medieval golden goblet cup, wide open round bowl, short stem, decorated foot, engraved dragon band, set with dark red garnets, warm polished gold with darker patina in the grooves, EMPTY inside, thick rim. Three-quarter view slightly from above so the inside is visible, whole object with 12 percent margin. Premium animated feature film prop, realistic physically based materials, crisp engraved detail. Even soft studio light, plain light grey background, no text.
```

### `chest`

```text
One big old treasure chest, lid open, overflowing with gold coins, a golden crown, pearl strings, gemstones and small golden cups. Dark carved oak, thick iron bands with dragon-shaped hinges, heavy lock hanging open. Three-quarter front view, whole object visible with 10 percent margin, nothing lying around it. Premium animated feature film prop, realistic physically based materials, crisp detail. Even soft studio light, plain light grey background, no text.
```

### `goldpile`

Only for the edges and the summit. The 467,000 coins of the hill are code.

```text
One low wide mound of treasure: hundreds of thick gold coins, mixed with golden plates, goblets, a candelabra, a jeweled dagger, pearl strings, gemstones, a small golden idol. Every coin crisp and separate with an embossed dragon face. Three-quarter view slightly from above, whole mound visible with 8 percent margin, clean edge, nothing else. Premium animated feature film asset, realistic physically based materials, extremely crisp detail. Even soft studio light, plain light grey background, no text.
```

## The fallen knights

### `dead_a`

Empty as well: somebody will look out of it.

```text
One empty old suit of medieval armor SITTING on the ground like a fallen warrior, back slumped, legs stretched forward, arms hanging down to the sides with gauntlets resting on the ground. HEADLESS and hollow: no helmet, no head, no person, no skeleton, only an open round steel collar into the dark hollow chest. Blackened steel with bronze edges, dust, rust, cobwebs, old dents, claw scratches on the breastplate, faded torn dark-green cloth. Stocky heroic proportions, big barrel breastplate. Three-quarter front view, whole figure visible with 10 percent margin. Premium animated feature film asset, realistic physically based materials, crisp hard surface detail. Even soft studio light, plain light grey background, no text.
```

### `dead_b`

```text
One empty old suit of ornate medieval armor KNEELING on one knee, both gauntlets resting on the pommel of a rusty broadsword stuck into the ground in front of it, shoulders bowed. HEADLESS and hollow: no helmet, no head, no person, no skeleton, only an open round steel collar into the dark hollow chest. Tarnished silver-bronze gothic fluted plate, dust, rust, cobwebs, burn marks, torn faded purple cloth cape remnant on the back. Stocky heroic proportions, big barrel breastplate. Three-quarter front view, whole figure visible with 10 percent margin. Premium animated feature film asset, realistic physically based materials, crisp hard surface detail. Even soft studio light, plain light grey background, no text.
```

### `helm_b`

It pops open like a lid. Two bodies and two helmets, mixed, make six different fallen knights.

```text
One old medieval knight helmet, pointed bascinet with a long conical dog-face visor closed, blackened steel with bronze edges, many small breathing holes, narrow eye slits, dust, rust, dents, a claw scratch. Empty, hollow, open at the bottom, no head, no neck, no armor below. Three-quarter front view, whole object visible with 12 percent margin. Premium animated feature film prop, realistic physically based materials, crisp hard surface detail. Even soft studio light, plain light grey background, no text.
```

### `helm_c`

With the body of the hero under it, this is also the next knight in the doorway.

```text
One old medieval horned knight helmet, round heavy bucket helm with two short curved bull horns, a T-shaped narrow slit, thick riveted bronze bands, tarnished silver steel, dust, rust, dents, burn marks, one horn chipped. Empty, hollow, open at the bottom, no head, no neck, no armor below. Three-quarter front view, whole object visible with 12 percent margin. Premium animated feature film prop, realistic physically based materials, crisp hard surface detail. Even soft studio light, plain light grey background, no text.
```

## The temple

### `column`

Cut into drums and stumps by a script, so one model gives a whole ruined hall.

```text
One colossal ancient temple column from an underground dwarven-like hall, square carved stone base, thick round shaft covered with weathered relief of dragons and knights in spiral bands, massive capital with four carved stone dragon heads, cracks, chipped edges, moss and mineral deposits, faint traces of gold leaf in the grooves, dark blue-grey basalt. Straight vertical, front view, whole column from base to capital visible with 6 percent margin. Premium animated feature film environment asset, realistic physically based materials, crisp carved detail. Even soft studio light, plain light grey background, no text.
```

### `gate`

```text
One monumental ruined stone gateway of an underground temple, tall pointed arch OPEN and empty in the middle, thick jambs carved with dragons fighting knights, a huge dragon skull relief above the arch, broken steps in front, cracks, fallen edges, moss, roots, mineral streaks, dark blue-grey basalt with traces of gold leaf. Symmetrical front view, whole gateway visible with 6 percent margin. Premium animated feature film environment asset, realistic physically based materials, crisp carved detail. Even soft studio light, plain light grey background, no text.
```

### `statue`

```text
One colossal ancient stone guardian statue of an armored king sitting on a throne, hands resting on a giant stone sword, face hidden under a stone crown helmet, carved from dark blue-grey basalt, weathered, cracked, missing pieces, moss and mineral streaks, traces of gold leaf in the engraved armor. Symmetrical front view, whole statue with throne and base visible with 6 percent margin. Premium animated feature film environment asset, realistic physically based materials, crisp carved detail. Even soft studio light, plain light grey background, no text.
```

### `brazier`

No flames in the prompt. The fire is volumetric and is added in three.js.

```text
One tall ancient iron brazier standing on three dragon-claw legs, wide bowl filled with glowing coals and charred wood, wrought iron chains and dragon heads around the bowl, bronze trim, soot, rust. Front view, whole object visible with 10 percent margin, no flames, no smoke. Premium animated feature film prop, realistic physically based materials, crisp detail. Even soft studio light, plain light grey background, no text.
```

### `rock`

```text
One large jagged cave rock formation, a cluster of dark blue-grey basalt boulders and sharp stalagmites growing from one wide base, wet glossy patches, mineral veins, a few small pale mushrooms, cracks, layered strata. Three-quarter view, whole formation visible with 8 percent margin. Premium animated feature film environment asset, realistic physically based materials, extremely crisp rock detail. Even soft studio light, plain light grey background, no text.
```
