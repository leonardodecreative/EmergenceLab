'use strict';
// Playground wrapper. The archived observer and native core are not edited.
const fs=require('node:fs'), path=require('node:path'), Module=require('node:module');
const f=path.resolve(__dirname,'frozen/peer/peer/RSMA_Theta_Full_Peer_Audit/observer/replay.cjs');
const m=new Module(f,module); m.filename=f; m.paths=module.paths;
m._compile(fs.readFileSync(f,'utf8')+'\nObject.assign(module.exports,{newWorld,advance,observe,STIM,QUIET,sha});',f);
const r=m.exports;
const core=require('./frozen/peer/peer/RSMA_Theta_Full_Peer_Audit/rsma-llm-preflight/vendor/cockpit-core.cjs');
function run({history,peer=true,frames=true}){
 if(!Array.isArray(history)||history.length>40||history.some(b=>!Array.isArray(b)||b.length!==24||b.some(v=>!Number.isInteger(v)||v<0||v>15)))throw Error('Invalid bin history (max 40 calls)');
 const w=r.newWorld(42), journal=[], series=[]; let origin=0,opening=r.sha(w), arrivals=0;
 function frame(){return {tick:w.tick,nodes:w.nodes.map(n=>({id:n.id,x:n.x,y:n.y,energy:n.E,X:n.X.length,evidence:n.X.reduce((s,a)=>s+a.evidence.length,0),Y:n.Y.length,z1:n.z1.angle,z1Active:n.z1.ticket!==null,z2:n.z2.angle,z2Mode:n.z2.mode,theta:n.theta,range:n.range})),boundary:w.ledger.boundary,residual:core.balance(w).residual,peerArrivals:arrivals};}
 function step(b,n,collect){for(let j=0;j<n;j++){const a=r.advance(w,b,!peer,1);journal.push(...a.journal);arrivals+=a.tally.peerInReach;if(collect&&frames)series.push(frame());}}
 for(let i=0;i<history.length;i++){
  origin=w.tick;opening=r.sha(w);
  if(i===1){const a=w.config.policy.flatMap(x=>x.do).filter(a=>a.op==='pickup');if(a.length!==1||Object.hasOwn(a[0],'order'))throw Error('Unexpected pickup policy');a[0].order='newest';}
  step(history[i],r.STIM,i===history.length-1);
  if(i>0)step(null,r.QUIET,i===history.length-1);
 }
 const hash=r.sha(w), ob=r.observe(w,journal,origin);
 if(r.sha(w)!==hash)throw Error('Observation modified state');
 if(Math.abs(w.ledger.boundary-history.length*3.84)>1e-7||Math.abs(core.balance(w).residual)>1e-8)throw Error('Native accounting failed');
 return {hash,opening,tick:w.tick,features:ob.values.X.concat(ob.values.X_trace),ledger:w.ledger,frame:frame(),frames:series};
}
try {const req=JSON.parse(fs.readFileSync(0,'utf8'));process.stdout.write(JSON.stringify(run(req)));}catch(e){console.error(e.stack);process.exitCode=1;}
