'use strict';
const readline = require('node:readline');
const crypto = require('node:crypto');
const core = require('../rsma-llm-preflight/vendor/cockpit-core.cjs');

const COUNT = 24, STIM = 8, QUIET = 16, PULSE = 0.02;
const traceKinds = new Set(['Y retained frequency','Z₂ at Y','Z₂ copied Y','Z₂ arrived at X',
  'X incorporated','X redundant delivery','X rejected loaded attempt','Y FIFO eviction','Y trace deteriorated']);
const xKinds = ['X incorporated','X redundant delivery','X rejected loaded attempt'];
const sha = value => crypto.createHash('sha256').update(JSON.stringify(value)).digest('hex');
const histogram = count => Array(count).fill(0);
const hzIndex = (hz, count) => Math.max(0, Math.min(count-1,
  Math.round((hz * 2 * Math.PI - 0.30) / 0.30 * (count-1))));

function newWorld(seed) {
  const config = structuredClone(core.initialSetup);
  config.sources = [];
  return core.makeWorld(seed,COUNT,config);
}

function advance(world,bins,blind,ticks) {
  const journal=[];
  const tally={peerArrivals:0, peerInReach:0, peerStored:0, maxResidual:0};
  for (let i=0; i<ticks; i++) {
    if (bins!==null) {
      const opening=world.nodes.map(n=>({id:n.id,x:n.x,y:n.y,range:n.range}));
      for (const [j,node] of world.nodes.entries()) {
        world.ledger.boundary+=PULSE;
        core.launch(world,'LLM'+j,node,PULSE,
          {frequency:0.30+0.02*bins[j],phase:0},opening,true,node.id);
      }
    }
    if (blind) {
      for (const parcel of world.flight) {
        if (!parcel.boundary && parcel.at===world.tick+1) {
          parcel.distance=world.config.settings.reachMax+1;
        }
      }
    }
    core.tick(world);
    journal.push(...world.events.filter(e=>traceKinds.has(e.kind)));
    for (const flow of world.flows) {
      if (flow.boundary) continue;
      tally.peerArrivals++;
      if (flow.affectsTheta) tally.peerInReach++;
      tally.peerStored+=flow.storedU;
    }
    tally.maxResidual=Math.max(tally.maxResidual,Math.abs(core.balance(world).residual));
  }
  if (tally.maxResidual>1e-8 || (blind && tally.peerInReach!==0)) throw Error('Invalid replay accounting.');
  return {journal,tally};
}

function observe(world,journal,origin) {
  const values={Y:[],Z2:[],X:[],X_trace:[],X_timing:[],Theta:[],local:[]};
  const perNode=new Map(world.nodes.map(node=>[node.id,[]]));
  for (const receipt of journal) perNode.get(receipt.node)?.push(receipt);
  const xRaw=[];
  for (const n of world.nodes) {
    const yCount=histogram(16),yQuality=histogram(16),yAge=histogram(16);
    for (const trace of n.Y) {
      const bin=hzIndex(trace.value,16);
      yCount[bin]++;
      yQuality[bin]+=trace.quality;
      yAge[bin]+=world.tick-trace.t;
    }
    values.Y.push(...yCount,...yQuality,...yAge);
    const nodeEvents=perNode.get(n.id);
    const trace=n.z2.cargo?.trace;
    values.Z2.push(
      ...['empty','at-y','carrying','at-x'].map(v=>Number(n.z2.mode===v)),
      Math.sin(n.z2.angle),Math.cos(n.z2.angle),Number(Boolean(trace)),
      trace?.value ?? 0,trace ? world.tick-trace.t : 0,trace?.quality ?? 0,
      n.z2.motion?.remaining ?? 0,
    );
    const freq=histogram(64), evidenceCount=histogram(16), evidenceAge=histogram(16);
    const newestSource=histogram(16), sourceAfter=histogram(16);
    const firstArrival=histogram(16), lastArrival=histogram(16), arrivalsByTime=histogram(6);
    const outcomeCounts=histogram(3);
    for (const association of n.X) {
      freq[hzIndex(association.value,64)]++;
      const bin=hzIndex(association.value,16);
      for (const item of association.evidence) {
        evidenceCount[bin]++;
        evidenceAge[bin]+=world.tick-item.t;
        newestSource[bin]=Math.max(newestSource[bin],item.t);
        if(item.t>origin) sourceAfter[bin]++;
      }
    }
    for (const receipt of nodeEvents) {
      if (receipt.tick<=origin || !xKinds.includes(receipt.kind)) continue;
      outcomeCounts[xKinds.indexOf(receipt.kind)]++;
      if (receipt.kind!=='X incorporated') continue;
      const time=receipt.tick-origin;
      const bin=hzIndex(receipt.value,16);
      if (firstArrival[bin]===0) firstArrival[bin]=time;
      lastArrival[bin]=time;
      arrivalsByTime[Math.min(5,Math.floor((time-1)/4))]++;
    }
    values.X.push(...freq);
    values.X_trace.push(...evidenceCount,...evidenceAge,...newestSource,...sourceAfter);
    values.X_timing.push(...firstArrival,...lastArrival,...arrivalsByTime,...outcomeCounts);
    const theta=n.theta;
    values.Theta.push(Math.sin(theta.phase),Math.cos(theta.phase),theta.frequency,theta.natural,
      theta.readiness,theta.coherence);
    values.local.push(n.E,n.range,n.depth,Math.sin(n.z1.angle),Math.cos(n.z1.angle),Number(n.z1.ticket!==null));
    xRaw.push({id:n.id,associations:n.X});
  }
  return {values,xRaw};
}

// D6 wrapper. The imports, native tick stepping and observation functions above
// are copied verbatim from the archived D5 driver.
function run({seed,blind,baseline,updates,archivedHash}) {
  const checkpoint=newWorld(seed);
  const pre=advance(checkpoint,baseline,blind,STIM);
  const expectedHash=sha(checkpoint);
  if (expectedHash!==archivedHash) throw Error('Baseline does not match the archived D5 checkpoint.');
  const preReport=observe(checkpoint,pre.journal,checkpoint.tick);
  const branches={oldest:[],newest:[]};
  for (const [order,bucket] of Object.entries(branches)) {
    for (const bins of updates) {
      const world=structuredClone(checkpoint);
      const openingHash=sha(world);
      if (openingHash!==expectedHash) throw Error('Unmatched comparison fork.');
      const origin=world.tick;
      const pickups=world.config.policy.flatMap(rule=>rule.do).filter(action=>action.op==='pickup');
      if (pickups.length!==1 || (pickups[0].order ?? 'oldest')!=='oldest' || pickups[0].retry) {
        throw Error('Unexpected baseline pickup policy.');
      }
      if (order==='newest') {
        pickups[0].order='newest';
        const restored=structuredClone(world);
        const restoredPickup=restored.config.policy.flatMap(rule=>rule.do)
          .find(action=>action.op==='pickup');
        delete restoredPickup.order;
        if (sha(restored)!==expectedHash) throw Error('The intervention touched more than the pickup order.');
      }

      const stimulation=advance(world,bins,blind,STIM);
      const primary=observe(world,pre.journal.concat(stimulation.journal),origin);
      primary.xRaw=structuredClone(primary.xRaw);
      const primaryY=world.nodes.map(node=>({id:node.id,traces:node.Y.map(trace=>trace.id)}));
      const quiet=advance(world,null,blind,QUIET);
      const journal=pre.journal.concat(stimulation.journal,quiet.journal);
      const secondary=observe(world,journal,origin);
      const secondaryY=world.nodes.map(node=>({id:node.id,traces:node.Y.map(trace=>trace.id)}));
      if (Math.abs(world.ledger.boundary-7.68)>1e-8 || world.ledger.initial!==24) {
        throw Error('Input energy differs from D5 conditions.');
      }
      bucket.push({openingHash,origin,primary,secondary,primaryY,secondaryY,
                   journal:stimulation.journal.concat(quiet.journal),
                   stimulation:stimulation.tally,quiet:quiet.tally,ledger:world.ledger});
    }
  }
  const preY=checkpoint.nodes.map(node=>({id:node.id,traces:node.Y.map(trace=>trace.id)}));
  return {expectedHash,preReport,preY,baselineJournal:pre.journal,branches};
}

readline.createInterface({input:process.stdin}).on('line',line=>{
  try {process.stdout.write(JSON.stringify({result:run(JSON.parse(line))})+'\n');}
  catch (e) {process.stdout.write(JSON.stringify({error:String(e.stack)})+'\n');}
});
