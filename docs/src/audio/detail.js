import { amp } from './acoustics.js';

// Resonance of the room air and how much outside sound the furnishings absorb.
const tone = {
  hall:[183,3.8,5240], kitchen:[490,4.7,7600], living:[125,5.3,2360],
  mudroom:[364,4.6,8100], landing:[242,4.1,6100], closet:[710,5.6,1580],
  nana:[151,5.2,3100], sewing:[894,3.8,4120], bath:[1160,6.2,9450],
  basement:[78,6.7,1710]
};
export function roomColor(ac) {
  const bell=ac.createBiquadFilter(), top=ac.createBiquadFilter();
  bell.type='peaking'; bell.Q.value=1.45;
  top.type='lowpass'; top.Q.value=-3;
  bell.connect(top);
  let current;
  return {input:bell,output:top,enter(name) {
    if (name===current) return;
    const [f,dB,cut]=tone[name]||tone.hall;
    for (const [param,value] of [[bell.frequency,f],[bell.gain,dB],[top.frequency,cut]]) {
      if (!current) param.value=value;
      else param.setTargetAtTime(value,ac.currentTime,.24);
    }
    current=name;
  }};
}

// First an involuntary slight loss of top end on one side, then slow recovery.
// Only the house is affected. Leave dialogue and the breath at the listener's ear clear.
export function shockChain(ac,effects,destination,curve,close) {
  const split=ac.createChannelSplitter(2),join=ac.createChannelMerger(2);
  const field=ac.createGain();
  field.channelCount=2; field.channelCountMode='explicit';
  effects.connect(field).connect(split);
  const ears=[0,1].map(i=>{
    const eq=ac.createBiquadFilter();
    eq.type='highshelf'; eq.frequency.value=1370;eq.gain.value=0;
    split.connect(eq,i); eq.connect(join,0,i);
    return eq.gain;
  });
  join.connect(destination);
  // Control the direct hit after its transient has been shaped. This preserves the
  // relative impact of the first 10 ms at either setting, even for the double bell.
  const impact=ac.createGain(), limiter=ac.createWaveShaper(), trim=ac.createGain(), send=ac.createGain();
  limiter.curve=curve;limiter.oversample='2x';
  // Give the contact a little headroom over the broad, sustained pressure.
  // The master stays last, including for the first 9 ms.
  const pressure=ac.createGain();
  impact.connect(limiter).connect(pressure).connect(trim).connect(effects);
  function contact(when,rate){
    const g=pressure.gain;
    g.cancelScheduledValues(when);
    g.setValueAtTime(1.36,when);
    g.setValueAtTime(1.36,when+.009/rate);
    g.linearRampToValueAtTime(.875,when+.013/rate);
    g.setValueAtTime(.875,when+.39/rate);
    g.linearRampToValueAtTime(1,when+.45/rate);
  }
  // A hand hitting the cloth over the player's face is on the listener side
  // of the sheet. Its room return still travels through the muffled air.
  const palm=ac.createWaveShaper(),inside=ac.createGain();
  palm.curve=curve;palm.oversample='2x';
  palm.connect(inside).connect(close);
  let soft=false;
  function clear(){
    pressure.gain.cancelScheduledValues(ac.currentTime);
    pressure.gain.setValueAtTime(1,ac.currentTime);
    for(const ear of ears){
      ear.cancelScheduledValues(ac.currentTime);
      ear.setTargetAtTime(0,ac.currentTime,.04);
    }
  }
  return {impact,palm,send,clear,contact,reduce(value) {
    if (soft===!!value) return;
    soft=!!value;
    if (soft) clear();
    for (const node of [trim,send,inside]) {
      const gain=soft?amp(-10):1;
      // Finish the fade even if the impact bus goes idle between setting and playback.
      const t=ac.currentTime;
      node.gain.cancelAndHoldAtTime(t);
      if (t) node.gain.linearRampToValueAtTime(gain,t+.012);
      else node.gain.setValueAtTime(gain,t);
    }
  },ring(when,side) {
    const ear=ears[side],at=when+.155;
    ear.cancelScheduledValues(at);
    ear.setTargetAtTime(-7.5,at,.065);
    ear.setTargetAtTime(0,at+.59,.44);
  }};
}
export const fallout={
  hit_cloth_face:['after_cloth',.49,0],hit_sheet_over:['after_cloth',.61,1],
  hit_mirror_stairs:['after_frame',.42,1],hit_glass_crack:['after_glass',.415,0],
  hit_chair:['after_spring',.48,1],hit_ice:['after_ice',.58,0],
  hit_situp:['after_spring',.852,0],hit_caught:['after_catch',.47,1]
};

const memories=[
  ['greeting',"You've reached Opal. I'm either out in the garden or I can't find the phone. Leave a message, sweetheart."],
  ['memory_birthday',"It's your birthday, sugar. I saved you the corner with all the icing. Don't tell Ruth."],
  ['memory_sugar',"Honey, I told you a cup of sugar. I meant a spoonful. I hope you haven't made it yet."],
  ['memory_hat',"Wear your hat. You can take it off around the corner. I know you do."]
];
export function memoryDeck(ctx,play) {
  let next=0,live;
  function playMemory(index,at) {
    const i=Number.isInteger(index)?((index%memories.length)+memories.length)%memories.length:next;
    next=(i+1)%memories.length;
    const [id,words]=memories[i];
    live?.stop(.055);
    play('machine_beep',{at,delay:.105,gain:.53});
    const voice=play('voice_'+id,{at,delay:.4,bus:'voice'});
    const end=play('machine_beep',{at,delay:.51+voice.duration,gain:.45});
    const seconds=.51+voice.duration+end.duration;
    ctx.ui?.subtitle?.(words,{who:'NANA',seconds});
    live={id,seconds,stop(fade){voice.stop(fade);end.stop(fade);},ended:end.ended};
    return live;
  }
  return playMemory;
}

