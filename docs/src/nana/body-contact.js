// Swept test against the cushion in the bedroom. At the fastest part of the
// sit-up a fold can move through the near corner *between* two clean samples.
// All coordinates are local metres from the centre of the bed.
export function clearPillow(x,y,z){
  if(y<.023&&Math.abs(x)<.615){
    // Let the edge drop only after it rounds the mattress piping.
    const w=Math.min(1,Math.max(0,(.615-Math.abs(x))/.054));
    const h=.0088+.0041*Math.exp(-((Math.abs(x)-.397)**2/.018));
    y+=w*w*(3-2*w)*Math.max(0,h-y);
  }
  if(y>.20||z>-.29||Math.abs(x)>.465)return y;
  const a=(z+.63)/.272,b=x/.373;
  const k=Math.max(Math.abs(a),Math.abs(b));
  if(k>=1.202)return y;
  const f=Math.pow(Math.max(0,1-a*a)*Math.max(0,1-b*b),.405);
  const dent=.085*Math.exp(-((z+.65)**2/.017+x*x/.020));
  const roll=Math.min(1,(1.202-k)/.207);
  const height=(.069+.014*a*b+f*(.095-dent))*roll*roll*(3-2*roll);
  const d=y-height;
  return d>.009?y:height+.5*(d+Math.sqrt(d*d+.000003));
}
