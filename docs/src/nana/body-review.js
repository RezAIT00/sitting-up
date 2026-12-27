// Only loaded by the local look harness. Every tile is sampled from the game's
// own camera, lighting, exposure and post-processing. No image corrections.
const frame=()=>new Promise(resolve=>requestAnimationFrame(resolve));
export async function gallery(g,views=8){
  const ctx=g.ctx,body=ctx.body;
  await body.ready;await g.settle();
  ctx.nana.setMode('scripted');
  ctx.nana.place(ctx.P(1.37,2.35,2.95),0,'lie');
  ctx.nana.show(false);
  g.teleport({pos:[2.95,2.35,4.56],yaw:180,pitch:-4,fov:58});
  ctx.lights.set('nana','lamps',1);ctx.lights.set('nana','candle',0);
  ctx.lights.master?.(ctx.scares?.beats?.caught?.behind??.1);ctx.lights.snap();
  ctx.player.torch(true);
  ctx.engine.exposure.fixed=ctx.scares?.beats?.caught?.faceEv??3.5;
  const strip=document.createElement('canvas'),cols=views===8?4:2;
  strip.width=cols*1056;strip.height=1188;
  const paint=strip.getContext('2d');
  for(let i=0;i<12;i++)await frame();
  for(let i=0;i<views;i++){
    body.caught(i%4,.157,views===8?i:undefined);
    for(let j=0;j<5;j++)await frame();
    const tile=ctx.canvas;
    const width=Math.min(tile.width,tile.height*16/9),height=width*9/16;
    paint.drawImage(tile,(tile.width-width)*.5,(tile.height-height)*.5,width,height,
      i%cols*1056,Math.floor(i/cols)*594,1056,594);
  }
  body.caught(null);ctx.nana.setMode('bed');ctx.lights.master?.(1);ctx.player.torch(false);ctx.engine.exposure.fixed=null;
  strip.style.cssText='position:fixed;inset:0;width:100vw;height:100vh;z-index:999999;pointer-events:none';
  document.body.appendChild(strip);
}

// Readability of the face at impact, before the mouth moves, and on release.
export async function cabinet(g){
  const c=g.ctx;
  await c.cloth.ready;await g.settle();
  g.teleport({pos:[5.455,8,4.559],yaw:180,pitch:-2,fov:58});
  c.lights.set('bath','lamps',1);c.lights.snap();
  c.cloth.cover('bath',1,{instant:true});
  const plate=document.createElement('canvas');plate.width=2560;plate.height=900;
  const paint=plate.getContext('2d');
  for(let i=0;i<2;i++){
    c.cloth.pressPose('bath',i===0?{press:.75,mouth:0}:{press:1,mouth:.97});
    for(let j=0;j<10;j++)await frame();
    const tile=c.canvas,w=tile.height*1280/900;
    paint.drawImage(tile,(tile.width-w)*.5,0,w,tile.height,i*1280,0,1280,900);
  }
  plate.style.cssText='position:fixed;inset:0;width:100vw;height:100vh;z-index:999999;pointer-events:none';
  document.body.appendChild(plate);
}

// Separate stills through the eye closure. Every picture uses a 58° vertical field.
export async function eyes(g){
  const c=g.ctx,b=c.body;
  await b.ready;await g.settle();
  c.player.torch(false);b.caught(null);c.nana.setMode('bed');c.nana.show(true);
  g.teleport({pos:[.785,2.366,4.073],yaw:184,pitch:-75,fov:58});
  c.lights.set('nana','candle',1);c.lights.set('nana','lamps',.065);c.lights.snap();
  b.face(1);b.penny(1,false);b.penny(2,false);
  const plate=document.createElement('canvas');plate.width=3600;plate.height=900;
  const paint=plate.getContext('2d');
  for(let i=0;i<3;i++){
    b.eyes(i===1?0:.35);b.penny(1,i===2);b.update(0);
    for(let j=0;j<9;j++)await frame();
    const tile=c.canvas,w=tile.height*1200/900;
    paint.drawImage(tile,(tile.width-w)*.5,0,w,tile.height,i*1200,0,1200,900);
  }
  plate.style.cssText='position:fixed;inset:0;width:100vw;height:100vh;z-index:999999;pointer-events:none';
  document.body.appendChild(plate);
}

// Nine views in a single live game, from unmodified rendered frames.
export async function handStudies(g,poses){
  const c=g.ctx,h=c.hands;
  await Promise.all([c.body.ready,c.cloth.ready]);await g.settle();
  const strip=document.createElement('canvas'),paint=strip.getContext('2d');
  strip.width=2592;strip.height=1620;
  const tile=c.canvas;
  for(const [i,p] of poses.entries()){
    await p();
    for(let j=0;j<8;j++)await frame();
    const width=Math.min(tile.width,tile.height*1.6),height=width/1.6;
    paint.drawImage(tile,(tile.width-width)*.5,(tile.height-height)*.5,width,height,
      i%3*864,Math.floor(i/3)*540,864,540);
  }
  h.reset();
  strip.style.cssText='position:fixed;inset:0;width:100vw;height:100vh;z-index:999999;pointer-events:none';
  document.body.appendChild(strip);
}
