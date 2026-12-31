export function mesh(){ return {p:[],i:[]}; }
// floor quad, normals up
export function floor(m,x0,z0,x1,z1,y=0){ const n=m.p.length/3;
  m.p.push(x0,y,z0, x0,y,z1, x1,y,z1, x1,y,z0); m.i.push(n,n+1,n+2, n,n+2,n+3); }
export function box(m,x0,z0,x1,z1,h){ const n=m.p.length/3;
  for(const y of [0,h]) m.p.push(x0,y,z0, x1,y,z0, x1,y,z1, x0,y,z1);
  const f=[[4,7,6],[4,6,5],[0,4,5],[0,5,1],[1,5,6],[1,6,2],[2,6,7],[2,7,3],[3,7,4],[3,4,0]];
  for(const t of f) m.i.push(...t.map(k=>n+k)); }
export function rng(seed){ return ()=>{seed=(seed+0x6D2B79F5)|0; let t=Math.imul(seed^seed>>>15,1|seed);
  t^=t+Math.imul(t^t>>>7,61|t); return ((t^t>>>14)>>>0)/4294967296;}; }
