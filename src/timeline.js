// THE KNIGHT. Shots and the exact moments everything else (picture, fx, sound) hangs on. Seconds.
export const SHOTS = [['hook', 0, 2.6], ['head', 2.6, 4.6], ['helm', 4.6, 6.4], ['wide', 6.4, 8.8], ['puddle', 8.8, 10.4], ['tail', 10.4, 14.2], ['sword', 14.2, 16.6], ['eye', 16.6, 18], ['climb1', 18, 20.8], ['climb2', 20.8, 23.5], ['reach', 23.5, 26.5], ['lift', 26.5, 29], ['roar', 29, 32.5], ['lid', 32.5, 35], ['reveal', 35, 39.5], ['eye2', 39.5, 41.5], ['chest', 41.5, 47], ['two', 47, 49], ['all', 49, 54], ['tea', 54, 57.2], ['tea2', 57.2, 60], ['clang', 60, 62.5], ['scram1', 62.5, 63.5], ['scram2', 63.5, 64.5], ['scram3', 64.5, 65.5], ['pov', 65.5, 67.5], ['title', 67.5, 71]].map(([id, a, b]) => ({ id, a, b }));
export const DUR = 71;
export const shotAt = (t) => SHOTS.find(s => t < s.b) || SHOTS[SHOTS.length - 1];
export const T = {
  FIRE0: -.6, FIRE1: 2.15,           // breath on the shield (already burning on frame 1), dies out by FIRE1
  SMOKE: 2.6, HEADOUT: 3.1,          // the head comes out of the smoke
  PEEK: 4.9, VISOR: 5.75,            // he peeks over the shield; behind him a dead helmet quickly shuts (easter egg)
  DROP: 8.95, HISS: 9.25,            // red-hot shield falls into the puddle, steam
  RUN2: 10.5, TAIL0: 11.7, TAILHIT: 12.35, ROLL: 12.2, UP2: 13.3,   // tail sweeps the coins, he rolls under it
  SWING: 14.6, CLANG: 14.95, BEND: 15.0, VIB: 15.0,                 // sword meets the scales, bends into an L, he shakes with it
  EYEMOVE: 16.75, PUPIL: 17.2,       // the eye looks down at the sword, the pupil narrows
  CLIMB: 18, SLIDE: 19.9, SLIDE2: 21.6,  // coin landslides under his feet
  REACH: 23.8, ALMOST: 25.6, SHADOW: 25.9, HOOK: 26.45, // one centimetre away from the vessel; a claw hooks him by the scruff
  LEGS: 26.7, ROAR0: 29.7, ROAR1: 31.9,  // legs paddle in the air; the roar
  LID0: 33.0, LID1: 34.2,            // the claw lifts the helmet off like a lid
  BLINK1: 36.0, WAVE1: 37.0, WAVE1E: 39.2,  // the mascot in the collar blinks, waves, the armour's arm waves too
  PUPILBIG: 40.3,                    // the pupil goes huge
  CLICK: 42.0, STEAM: 42.2, DOORS0: 42.5, DOORS1: 44.0, WAVE2: 45.0, // chest plates unlock, open; second mascot in goggles waves
  LOOK: 47.6,
  OPEN: [49.5, 50.2, 50.8, 51.3, 51.7, 52.1], // dead helmets pop open one after another
  POUR0: 55.0, POUR1: 57.0, CLINK: 58.3,
  CLANGFAR: 60.35, FREEZE: 60.5,     // armoured step in the doorway, everybody freezes
  SHUT: [62.6, 62.8, 62.95, 63.1, 63.25], FLOP: 63.6, HATCH: 64.55, EYESON: 64.95,
  FIRE2: 66.2, TITLE: 67.7,
};
