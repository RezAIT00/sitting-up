// Every number that decides whether somebody jumps. Milliseconds unless the name says otherwise. Change here, nowhere else.
// Live in the page: __game.ctx.scares.beats.bath_face.hitAfterDone = 900
export default {
  arrive: { soundFirst: 700, board: 5000 },
  ice_slab: { rumble: 900, silenceAfter: 700, expoMs: 90, kick: 0.9, gain: 0.6, size: 0.35 },      // a false alarm after the second clock, not a shock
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
    tube: 0.3,     // the lamp over the mirror drops and buzzes while she is in the cloth, back when it is empty
    out: 80, hold: 460, back: 180, sway: 1200, leanBack: 430,   // he stays close until the face goes back
    lean: 0.72,                // nearer than that and her hands and chin leave the picture
    curtain: 850,              // after the hit your back meets the shower curtain
    gazeDeg: 30, waitForGaze: 2600, quietBulge: 700,
    fear: 3, expo: 0.4,
  },
  vanity: { firstLook: 400, awayFor: 800, noticed: 700, headTurn: 1600, turn: 0.36, settle: 800, max: 12000, candleLow: 400, lean: 0.9 },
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
    nearer: 320, nearerSteps: 3, waitForGlass: 2500, letGoDark: 700, max: 240000, fearGlass: 0.8,
    turnDeg: 34, direct: 900,                                  // that far from the glass = he turns; that long he may look at her on the stairs
    nothing: 500, near: [0.38, 0.36, 0.46], raise: 0.21, ready: 90, face: 520, climb: -7,     // his light goes, no sound, then she is 40 cm in front of his eyes
    faceEv: 3.5, fov: 38, lamp: 0.012, lampAt: [0.24, 0.26, 0.26], lampTo: 0.04, fill: 0, flare: 350, dies: 150, lookUp: 0,     // a lamp above her and to one side: eyes and mouth are holes, the wall stays black. From below it made a white beard of the cloth. fill = the real lamp of the room, 0 = off
    doorSticks: 20000,         // the basement door at most; it comes free as soon as he has seen her
  },
  breaker: { flash3: 450, flash6: 600, flash9: 900, flashDelay: 90, shadowDelay: 180 },
  // the 9th breaker spits out the penny that was behind the fuse: it falls, rolls past him and stops at her toes
  feet: { max: 12000, stepAt: 0.6, pennyAfter: 260, fall: 420, roll: 1650, spin: 620, gaze: 1, gazeAfter: 240, still: 1300, blink: 260, pennyMax: 0.75, pennyFromHim: 0.62, toe: 0.13, torch: 0.5, ev: -0.6,
deep: 0, bend: 2.6, eye: 0.36, from: 0.78, down: 1300, still: 1200, heel: 420, heelDeg: 20, dark: 300, look: 700, up: 2200, nobody: 1200 },      // he bends down, the beam runs into two bare feet, they stand, a heel lifts, dark, the sheet falls, nobody
  breakers_done: { light: 250 },
  sheet_over: { hush: 320, hitAfterTouch: 450, fall: 160, suck: 850, headFrom: 620, headFor: 1500, hand: 2380, handIn: 90, hitIn: 45, off: 3050, offFor: 240, clear: 520, print: 2300, drop: 380, door: 700, fear: 1.2, max: 90000 },
  hunt_start: { arm: 6000, stand: 1500, blink: 400, penny: 1200 },
  photo: { tv: 250, lens: 600 },
  hunt_end: { nothing: 3000, breathe: 1600, furnace: 1200 },
  caught: {
    faceEv: 3.5,                                               // exposure for her face, the same in every room: NANA's light on it never changes
    breathAt: 0, sink: 0.35, white: 350, window: 1200, turnDeg: 62,
    wrong: 210, wrongDark: 70,                                 // something is wrong: the light goes once, her breath stops, no sound at all. Then the face
    face: 400, saved: 700,
    black: 1200, ear: 950,                                     // nothing. Then her breath at his ear, still in the dark. Then the chair
    behind: 0.02,            // room light behind NANA's face, which has its own light from below: everything else is black
    dead: 1300, faceLast: 260,          // the fourth time: dark first, she blows, it is over ... and then the face
    wakeMax: 5200, wakeBlink: 380,      // so long at most she lies there differently when he wakes
  },
  message: { after: 2500 },
  kitchen_chair: { screenOff: 1000, see: 2800, headTurn: 700, headFor: 1300, rise: 900, gone: 260, near: 620, turn: 420, sink: 2300, look: 2800, fear: 2.6, lamp: 0.16, rim: 0.3, room: 0.05, ev: -1.2, after: 0.8, zoom: 40, faceLamp: 0.045, lampLow: 0.42, aimUp: 0, phoneNear: 0.5, behind: 0.42, gloom: 0.12, torchFirst: 0.012, torchLate: 3000, torchMax: 0.11, dim: -0.8, sheet: true, still: 1000, fall: 900, cardigan: [3.36, 6.42, 0], cardiganTurn: 0.7, pull: 0.45, pullTurn: 25 },
  vigil: { blue: 22000, grey: 22000, gold: 24000, callAt: 58000 },
  bed_sits_up: { hello: 1200, look: 2600, hush: 900, hit: 3500, up: 900, head: 160, headDelay: 120, breath: 200, black: 4920, title: 1450, gazeDeg: 32, waitForGaze: 4000 },
  mirror_finale: {
    firstFeet: 1700, stations: [15, 12, 9, 7, 5, 3, 1, 0],     // the stair she stands on, one per pulse of the dying lamp
    lampOn: [520, 360], lampOff: [420, 210], lampLevel: 0.34, ev: -0.4, evRange: [-3, 4], empty: 0.7,   // first and last pulse; every other pulse shows an empty staircase
    house: 0.05, night: 0.55, torch: 0.02,                     // what is left of the light everywhere else
    mercy: 750, mercyMax: 1500,                                // every time she got him here she breathes that much longer the next time
    still: 1500,                                               // the lamp stays out, no sound at all, before her face
    stand: 0.7, wait: 2000,                                    // THE numbers: she stands this many metres behind him, this long, then the hand
    face: { beside: 0.2, back: 0.19, under: -0.05, yaw: -6, roll: 5, light: 0.05, lamp: 0.34, night: 0.12, ev: -0.2, fov: 29, zoom: 1300, hold: 1500, lean: 0.5, smile: 1 },      // the last picture: over his shoulder, uncovered
    side: 0.42, asideFrom: 3, asideUnseen: 250, asideSeen: 700, // stepping aside counts from stair 3 down, seen or not
    earlyFrom: 8, early: 1200, tooEarlyBack: 5, savedBack: 5,
    away: 7000, awayLeash: 1.3, awayPatience: 14000, awayBack: 9, stare: 6000,       // he leaves the mark: she comes after him; stared at for so long she is back on the stairs
    meet: 500, trueFace: 1500, tear: 500, crack: 90, quiet: 4000, clocks: 2500, max: 120000,
  },
  // She is under-lit and half hidden in every picture until the very end: lamps in her room and his own flashlight sink around her
  gloom: { lamps: 0.36, near: 2.5, far: 7.5, torchNear: 0.34, torchFar: 0.85, cone: 24, fall: 3.2, rise: 0.8 },
  reflection_stays: { turn: 1800, door: 2300, spot: [6.45, 1.15], look: [6.37, 0.27, 1.5], hand: [0.2, -0.1, -0.42], stays: 1400, drop: 600, head: 900, black: 700 },
};
