// CHECK: noises written down for people who can't hear them or play without sound, with where they come from. "Behind you  Bare feet on wood"
// Off by default: Settings, Noises in words. Listens to ctx.audio.play, so nobody else has to do anything.
const T = {
  her_step_wood: 'Bare feet on wood', her_step_carpet: 'Bare feet on carpet', her_step_lino: 'Bare feet', her_step_tile: 'Bare feet on tile', her_step_concrete: 'Bare feet on stone', her_step_stair: 'Bare feet on the stairs', her_step_stairs: 'Bare feet on the stairs', her_step_ceiling: 'A step', her_hem: 'Cloth drags over the floor', her_toe: 'A bare toe on wood',
  her_breath_far: 'Somebody breathes', her_breath_ear_l: 'Breath at your ear', her_breath_ear_L: 'Breath at your ear', her_breath_ear_r: 'Breath at your ear', her_breath_ear_R: 'Breath at your ear', her_breath_sheet: 'Breath through cloth', her_blow: 'Somebody blows', her_sigh: 'A sigh', her_knuckle: 'A knuckle on glass', her_hum: 'A woman hums', her_stop: 'The steps stop',
  stair4_groan: 'A stair groans', board_landing: 'A floorboard', joist: 'The house creaks', door_creak: 'A door creaks', door_hinge: 'A hinge', door_slam: 'A door slams', door_rattle: 'A door knob turns', front_shut: 'The front door shuts', bolt_slide: 'A bolt slides', letter_slot: 'The letter slot', bed_spring: 'Bed springs', recliner_creak: 'The armchair creaks', chair_scrape_small: 'A chair scrapes', curtain_rings: 'Curtain rings', receiver_cord_swing: 'The telephone swings on its cord',
  phone_ring: 'The telephone rings', phone_buzz: 'Your phone buzzes', phone_crackle: 'Crackling on the line', machine_beep: 'The answering machine beeps', clock_tick: 'A clock ticks', clock_stop_grandfather: 'The big clock stops', clock_stop_mantel: 'The clock stops', clock_stop_kitchen: 'The clock stops', musicbox_three_notes: 'Three notes of a music box', water_drop: 'Water drips', drip: 'Water drips', tv_static_burst: 'The television hisses', bulb_flicker: 'A bulb buzzes', bulb_die: 'A bulb goes out', power_down: 'The power goes out', power_partial: 'Something electric hums', arc_far: 'Electricity cracks, far away',
  ice_slide: 'Ice slides down the roof', ice_rumble: 'Ice slides down the roof', cloth_brush: 'Cloth brushes past', cloth_tear: 'Cloth tears', glass_crack: 'Glass cracks', penny_drop: 'A penny falls', penny_roll: 'A penny rolls', lamp_sway: 'A lamp swings', bird: 'A bird', flue_gust: 'Wind in the chimney',
  hit_cloth_face: 'A scream through cloth', hit_mirror_stairs: 'A scream on the stairs', hit_sheet_over: 'Cloth falls over you', hit_chair: 'A chair crashes', hit_situp: 'Bed springs, a gasp', hit_caught: 'She screams', hit_glass_crack: 'Glass breaks', hit_ice: 'Ice crashes off the roof',
};
export function makeCaptions(ctx, root) {
  const el = document.createElement('div'); el.className = 'sub cap'; root.append(el); let until = 0, t = 0; const last = new Map();
  // the way it comes from, seen from the eyes
  function where(id, at) {
    if (/ear_[lL]$/.test(id)) return 'Left'; if (/ear_[rR]$/.test(id)) return 'Right'; const p = ctx.player; if (!at || !p?.eye) return ''; const x = at.x - p.eye.x, y = at.y - p.eye.y, z = at.z - p.eye.z, flat = Math.hypot(x, z);
    if (y > 1 && y > flat * .5) return 'Above you'; if (y < -2.2) return 'Below you'; if (flat < .5) return 'Right here'; const f = p.forward, fl = Math.hypot(f.x, f.z) || 1, a = Math.atan2((-f.z * x + f.x * z) / fl, (f.x * x + f.z * z) / fl) * 57.3, b = Math.abs(a);   // right hand = (-fz, fx)
    return b < 32 ? 'In front of you' : b > 138 ? 'Behind you' : `${b > 98 ? 'Behind you, ' : ''}${a > 0 ? 'right' : 'left'}`.replace(/^./, (c) => c.toUpperCase());
  }
  function heard(id, o = {}) {
    if (!ctx.settings.get('soundCaptions') || !ctx.game?.running) return; const text = T[id] ?? T[String(id).replace(/_concrete$/, '')]; if (!text) return; if (o.at && ctx.player?.eye && ctx.player.eye.distanceTo(o.at) > (ctx.audio.radius?.(id) ?? 13)) return;
    const w = where(id, o.at), key = text + w; if (t - (last.get(key) ?? -99) < 5 && !/^hit/.test(id)) return; last.set(key, t); el.textContent = ''; if (w) { const b = document.createElement('b'); b.textContent = w; el.append(b); } el.append(document.createTextNode(text)); el.classList.add('on'); until = t + (/^hit/.test(id) ? 3 : 2.4);
  }
  const A = ctx.audio, play = A?.play; if (typeof play === 'function') try { A.play = function (id, o) { try { heard(id, o); } catch { /* never in the way of a sound */ } return play.apply(this, arguments); }; } catch { /* read-only */ }
  return { heard, where, update(dt) { t += dt; if (until && t > until) { until = 0; el.classList.remove('on'); } } };
}
