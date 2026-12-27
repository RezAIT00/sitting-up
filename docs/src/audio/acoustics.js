// Reverb time, high frequency retention, send level and sound of the outside air.
// A wet bathroom, low masonry vault and soft bedclothes have very different tails.
export const rooms = {
  hall:     [.58, .51, .21, .58], living: [.35, .34, .14, .68],
  kitchen:  [.54, .68, .19, .8],  mudroom:[.46, .57, .18, .9],
  landing:  [.57, .49, .20, .96], closet: [.18, .24, .09, .29],
  nana:     [.29, .32, .12, .86], sewing: [.37, .39, .15, .77],
  bath:     [.77, .87, .28, .62], basement:[1.06,.58, .27, .21],
};
export const amp = db => 10 ** (db / 20);
export const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b,v));

// Image sources for first-order wall bounces, then a decorrelated, damped diffuse tail.
// Keep these independent of the story's random stream.
function impulse(ac, plan, room) {
  const [rt, bright] = rooms[room];
  const { rect:[x,y,u,v], h } = plan.rooms[room];
  const sr = ac.sampleRate, ir = ac.createBuffer(2,Math.ceil(sr * rt),sr);
  let seed = Math.round((rt + bright + h + x) * 13337);
  const random = () => ((seed = Math.imul(seed,1664525) + 1013904223 >>> 0) / 4294967296) * 2 - 1;
  for (let ch=0; ch<2; ch++) {
    const data = ir.getChannelData(ch);
    let color = 0, total = 0;
    for (let i=Math.floor(.015*sr); i<data.length; i++) {
      const t = i / sr;
      color += (random()-color) * bright / (1+6*t);
      data[i] = color * Math.exp(-6.91*t/rt);
      total += data[i] ** 2;
    }
    const scale = .72 / Math.sqrt(total);
    for (let i=0; i<data.length; i++) data[i] *= scale;
    const spans = [u-x,v-y,h];
    for (let j=0; j<6; j++) {
      const delay = (spans[j%3]*(j<3 ? .85 :1.53) + .45 + random()*.36) / 343;
      data[Math.round(delay*sr)] += (j%2?-1:1) * (.42-.033*j);
    }
  }
  return ir;
}

export function roomReturn(ac, plan, output) {
  const input=ac.createGain(), cache=new Map();
  let current;
  // Only two convolvers. Crossfade instead of reassigning the live response in a doorway.
  const slots=[0,1].map(() => {
    const conv=ac.createConvolver(), level=ac.createGain();
    conv.normalize=false;
    level.gain.value=0;
    input.connect(conv).connect(level).connect(output);
    return {conv,level};
  });
  return {input, enter(room) {
    if (!rooms[room] || current?.name===room) return;
    const next=current===slots[0]?slots[1]:slots[0];
    if (!cache.has(room)) cache.set(room,impulse(ac,plan,room));
    next.name=room;
    next.conv.buffer=cache.get(room);
    current?.level.gain.setTargetAtTime(0,ac.currentTime,.052);
    next.level.gain.setTargetAtTime(rooms[room][2],ac.currentTime,.046);
    current=next;
  }};
}

// A floorboard excites the ceiling under the actual strike. Routing that sound through
// the stairwell would put every footstep and both pennies in the same place.
export function trace(world, src, ear, def, muffle=0) {
  const direct=src.distanceTo(ear);
  const {distance,walls,floors,closedDoors,portal}=world.soundPath(src,ear);
  const structure=def.overhead && floors>0 && src.y>ear.y && direct<9;
  const aperture=structure?0:clamp((distance-direct)*.42,0,.86);
  const position=src.clone().lerp(portal,aperture);
  const far=Math.max(0,(structure?direct:direct*.61+distance*.39)-1.3);
  const loss=1/(1+far*2.85/def.radius);
  const layers=structure ? .27 *floors+.16*walls:closedDoors+.42*walls+.83*floors;
  const cutoff=structure?(def.signature?4250:1950):17500/(1+6.8*layers);
  const gain=loss*amp(-5.8*layers-5*muffle);
  return {position, gain:def.focus?Math.max(.55,gain):gain,
    freq:clamp(Math.max(def.focus?6200:490,cutoff)/(1+8*muffle),360,18500),
    wet:clamp(.51+far*.16+layers*.24,.51,1.86)};
}

