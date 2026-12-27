// Every number that decides whether somebody jumps. Milliseconds unless the name says otherwise. Change here, nowhere else.
// Live in the page: __game.ctx.scares.beats.bath_face.hitAfterDone = 900
export default {
  arrive: { soundFirst: 700, board: 5000 },
  ice_slab: { rumble: 900, silenceAfter: 700, expoMs: 90, kick: 1.6 },
  clock_stopped: { listen: 1200 },
  house_silent: { nothing: 2500, second: 900, wind: 1600 },
  machine_dies: { dip: 700, depth: 0.85, brown: 0.82 },
  nana_door: { lean: 900, hold: 1600 },
  bath_unlock: { minDistance: 3 },
  bath_cabinet: { dripAfter: 900 },
  mirror_hold: { mantelRock: 0.45, chevalTip: 0.5 },          // at which part of the hold it happens (0..1)
  bath_face: {
    settle: 1050,              // both palms still on the cloth after "done"
    hush: 450,                 // how long before the hit all sound is gone
    hitAfterDone: 1100,        // THE number
    out: 90, hold: 330, back: 180, sway: 1200, leanBack: 430,   // he stays close until the face goes back
    lean: 0.85, mouthDelay: 60,
    curtain: 850,              // after the hit your back meets the shower curtain
    gazeDeg: 30, waitForGaze: 2600, quietBulge: 700,
    fear: 3, expo: 0.4,
  },
  vanity: { firstLook: 400, awayFor: 800, noticed: 700, headTurn: 1600, settle: 800, max: 12000, candleLow: 400, lean: 0.9 },
  penny_first: { silence: 6500, sigh: 3200 },
  phone_ring: { holdFrom: 0.45, holdTo: 0.65, hush: 800, eyeOpen: 100, eyeFor: 380, candleLow: 0.25, candleBack: 420, ring: 2000, pause: 4000, fear: 2.4 },
  phone_call: {
    crackle: 2000, line2: 7800, deadLine: 1200,
    penny1: 2200, penny2: 3200, spring: 2800, firstStep: 1200, stepEvery: 850,
    follow: 11000, followLag: 350, extraStep: 420, nothing: 3000, knockThenGo: 1800, stepGainUp: 1.0,
  },
  door_feet: { fromStep: 6, toStep: 8, leave: 900 },
  bed_empty: { look: 2500, latest: 6000, arc: [[60, 1], [40, 0.2], [150, 0.9]], candleOut: 3400, black: 2400, after: 1500 },
  stairs_mirror: {
    clothSlides: 12, heapSettles: 9, feetFrom: 4,              // stair numbers
    behind: 3,                                                 // how many steps above you she is
    answer: 120,                                               // her foot lands this much after yours
    stopThenGroan: 550, hush: 350, hitAfterGroan: 620,         // THE numbers
    arc: [[50, 1], [40, 0.25], [70, 1], [140, 0.7]],
    nearer: 320, nearerSteps: 3, waitForGlass: 2500, learn: 1600, letGoDark: 700, max: 240000, fear: 2.6,
  },
  breaker: { flash3: 450, flash6: 600, flash9: 900, flashDelay: 90, shadowDelay: 180 },
  // the 9th breaker spits out the penny that was behind the fuse: it falls, rolls past him and stops at her toes
  feet: { max: 12000, stepAt: 0.6, pennyAfter: 260, fall: 420, roll: 1650, spin: 620, gaze: 0.8, gazeAfter: 320, still: 1700, blink: 230, pennyMax: 0.75, pennyFromHim: 0.62, toe: 0.13 },
  breakers_done: { light: 250 },
  sheet_over: { hush: 300, hitAfterTouch: 450, fall: 120, suck: 850, headFrom: 620, headFor: 1500, hand: 2380, handIn: 110, off: 2980, offFor: 300, door: 1300, fear: 2.4, max: 90000 },
  hunt_start: { arm: 6000, stand: 1500, blink: 400, penny: 1200 },
  photo: { tv: 250, lens: 600 },
  hunt_end: { nothing: 3000, breathe: 1600, furnace: 1200 },
  caught: {
    breathAt: 0, sink: 0.35, white: 350, window: 1200, turnDeg: 62,
    face: 400, black: 500, saved: 700, dead: 1300,
    behind: 0.1,            // room light behind NANA's face, which has its own light from below: everything else is black
    faceLast: 260,          // the fourth time: dark first, she blows, it is over ... and then the face
  },
  message: { after: 2500 },
  kitchen_chair: { screenDims: 0, screenOff: 1000, see: 1800, rise: 900, hitAfterRise: 900, turnView: 30, fear: 2.8, wayOut: 9000 },
  vigil: { blue: 22000, grey: 22000, gold: 24000, callAt: 58000 },
  bed_sits_up: { hello: 1200, look: 2600, hush: 900, hit: 3500, up: 900, head: 160, headDelay: 120, breath: 200, black: 4920, title: 1450, gazeDeg: 32, waitForGaze: 4000 },
  mirror_finale: {
    firstFeet: 2500, slow: 1150, quick: 560, floorStep: 520, floorStride: 0.34,
    mercy: 500, mercyMax: 1500,                                // every time she got him here she breathes that much longer the next time
    stand: 0.7, wait: 1900,                                    // THE numbers: she stands this many metres behind him, this long, then the hand
    side: 0.42, asideFrom: 3, asideUnseen: 250, asideSeen: 700, // stepping aside counts from stair 3 down, seen or not
    earlyFrom: 8, early: 1200, tooEarlyBack: 5, savedBack: 5,
    away: 7000, awayLeash: 1.3, awayPatience: 14000, awayBack: 9, stare: 6000,       // he leaves the mark: she comes after him; stared at for so long she is back on the stairs
    meet: 500, trueFace: 700, tear: 500, crack: 90, quiet: 4000, clocks: 2500, max: 120000,
  },
  reflection_stays: { turn: 1800, turnDeg: 35, stays: 1400, head: 900, black: 700 },
};
