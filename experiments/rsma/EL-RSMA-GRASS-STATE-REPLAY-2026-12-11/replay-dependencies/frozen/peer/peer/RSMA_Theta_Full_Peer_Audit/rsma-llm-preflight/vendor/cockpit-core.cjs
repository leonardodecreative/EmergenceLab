
"use strict";
const TAU = 2 * Math.PI;
const EPS = 1e-10;
const radians = degrees => degrees * Math.PI / 180;
const degrees = angle => angle * 180 / Math.PI;
const wrap = angle => ((angle % TAU) + TAU) % TAU;
const clamp = (value, low, high) => Math.min(high, Math.max(low, value));
const approach = (value, target, fraction) => value + fraction * (target - value);
const distance = (a, b) => Math.hypot(a.x - b.x, a.y - b.y);
const copy = value => JSON.parse(JSON.stringify(value));
const keyOf = (context, value) => JSON.stringify([context, value]);
const total = (items, select) => items.reduce((sum, item) => sum + select(item), 0);
const unique = items => [...new Set(items)].sort();
const neutralSetup = {
  settings: {
    initialU: 1, capacityU: 2, ambientU: 0, leakU: 0, tickSeconds: 1,
    pickupU: 0.1, attemptU: 0.2, presentU: 0.08, funding: "whole-attempt",
    z2UPerRadian: 0.19, z1UPerRadian: 0.20, sweepDegrees: 45,
    recoveryDegrees: 45, apertureDegrees: 2, locomotionUPerLength: 0.6,
    stepLength: 0.025, fifo: 16, pruneQuality: 0.12, qualifyQuality: 0.35,
    qualification: "routine", ordinaryAge: 4, lowerAge: 2, challengeScale: 0.4,
    challengeFloor: 0.25, depthMin: 16, depthMax: 36, depthRate: 0.08,
    reachMin: 0.28, reachMax: 0.55, reachRate: 0.08,
    launchMaxU: 0.24, launchFloorU: 0.005, routeReach: 0.65, routeAttenuation: 1.1,
    capture: 0.65, propagationLength: 0.23, phasePerLength: 2,
    referenceU: 0.08, tuningWidth: 0.25, bandWidth: 0.3, detectorLimit: 4,
    natural: 0.45, basalReadiness: 0.55, phaseGain: 0.17, basalGain: 0.3,
    supportWeight: 0.5, frequencyRate: 0.14, readinessRate: 0.16, coherenceRate: 0.18
  },
  policy: [], nodePolicies: {}, nodeFrequenciesHz: {}, sources: [], contexts: {}, features: [], pressure: []
};
const guards = {
  always: "Any local state", "empty-away": "Empty Z₂ away from Y",
  "qualified-at-y": "Qualified Y trace and an open pickup",
  "qualified-for-retry": "Qualified Y trace and an open pickup, including a previously copied trace",
  loaded: "Carrying toward X", "at-x": "Loaded arrival held at X",
  "recovery-pending": "A failed-at-X recovery ticket exists",
  "can-emit": "Local reserve can fund an excitation pulse",
  "has-contact": "A direction of incoming excitation was measured",
  "peer-excited": "A peer wave is within Θ reach this tick",
  "peer-credited": "Peer excitation added usable reserve this tick"
};
const operations = ["hold", "seek-y", "pickup", "carry", "present", "recover", "emit", "move", "choose-movement", "choose-activity"];
const movementHeadings = ["continue", "left", "right", "reverse", "toward-source", "away-source"];
const binary = new Set(["capture", "pruneQuality", "qualifyQuality", "depthRate", "reachRate",
  "basalReadiness", "basalGain", "frequencyRate", "readinessRate", "coherenceRate"]);
const discrete = new Set(["fifo", "detectorLimit"]);
const zeroAllowed = new Set(["initialU", "ambientU", "leakU", "launchFloorU", "routeAttenuation",
  "phasePerLength", "phaseGain", "challengeFloor"]);
const labels = count => Array.from({length: count}, (_, i) => i < 26 ? String.fromCharCode(65 + i) : "N" + (i + 1));
const nonnegative = value => Number.isFinite(value) && value >= 0;
const positive = value => Number.isFinite(value) && value > 0;
const scalar = value => typeof value === "string" || typeof value === "boolean" || Number.isFinite(value);
const validText = value => typeof value === "string" && value.trim().length > 0;
const record = value => value && typeof value === "object" && !Array.isArray(value);
const fail = message => { throw new Error(message); };

function validate(input, ids) {
  if (!record(input)) fail("Setup must be a JSON object.");
  for (const key of Object.keys(input)) {
    if (!Object.hasOwn(neutralSetup, key)) fail("Unknown setup entry: " + key);
  }
  for (const key of ["settings", "contexts", "nodePolicies", "nodeFrequenciesHz"]) {
    if (input[key] !== undefined && !record(input[key])) fail(key + " must be an object.");
  }
  const config = {...copy(neutralSetup), ...input, settings: {...neutralSetup.settings, ...input.settings}};
  const s = config.settings;
  for (const [name, value] of Object.entries(s)) {
    if (!Object.hasOwn(neutralSetup.settings, name)) fail("Unknown setting: " + name);
    if (name === "funding") {
      if (!["whole-attempt", "split-cost"].includes(value)) fail("Invalid funding rule.");
    } else if (name === "qualification") {
      if (!["routine", "hard-floor"].includes(value)) fail("Invalid qualification rule.");
    } else if (!Number.isFinite(value) || value < 0 || (!binary.has(name) && !zeroAllowed.has(name) && value === 0)
        || (binary.has(name) && value > 1) || (discrete.has(name) && (!Number.isSafeInteger(value) || value > 1000))) {
      fail("Out-of-range setting: " + name);
    }
  }
  if (s.initialU > s.capacityU || s.presentU >= s.attemptU || s.apertureDegrees >= 45
      || s.sweepDegrees > 360 || s.depthMin > s.depthMax || s.reachMin > s.reachMax
      || s.lowerAge > s.ordinaryAge || s.pruneQuality > s.qualifyQuality || s.qualifyQuality === 0) {
    fail("Review capacity, costs, angles, ranges, depth and qualification bounds.");
  }
  for (const key of ["policy", "pressure", "sources", "features"]) {
    if (!Array.isArray(config[key])) fail(key + " must be an array.");
  }
  for (const [id, frequency] of Object.entries(config.nodeFrequenciesHz)) {
    if (!ids.includes(id) || !positive(frequency) || !positive(frequency * TAU * s.tickSeconds)) {
      fail("nodeFrequenciesHz requires a configured node and a finite positive frequency in Hz.");
    }
  }
  for (const [id, policy] of [["shared", config.policy], ...Object.entries(config.nodePolicies)]) {
    if (id !== "shared" && !ids.includes(id)) fail("Unknown node in nodePolicies: " + id);
    if (!Array.isArray(policy)) fail("Each policy must be an array.");
    for (const rule of policy) {
      if (!record(rule) || !Array.isArray(rule.when) || !rule.when.length || !Array.isArray(rule.do)
          || !rule.do.length || !rule.when.every(g => Object.hasOwn(guards, g)) || !nonnegative(rule.minU ?? 0)) {
        fail("Each rule needs valid when and do arrays and an optional nonnegative minU.");
      }
      if (rule.when.includes("at-x") && rule.when.includes("loaded")) {
        fail("A loaded carrier at X matches at-x on its own. loaded denotes travel before arrival.");
      }
      for (const predicate of [rule.observed, rule.incorporated]) {
        if (predicate !== undefined && (!record(predicate) || !validText(predicate.context)
            || ("value" in predicate && !scalar(predicate.value))
            || (predicate.role !== undefined && !["addressed", "overheard", "unresolved"].includes(predicate.role)))) {
          fail("observed and incorporated require a context and accept an optional value and role.");
        }
      }
      const kinds = new Set();
      for (const action of rule.do) {
        if (!record(action) || !operations.includes(action.op) || kinds.has(action.op)
            || (action.budget !== undefined && !nonnegative(action.budget))) fail("Invalid or duplicate action.");
        kinds.add(action.op);
        if (action.op === "pickup" && action.order !== undefined && !["oldest", "newest"].includes(action.order)) {
          fail("pickup order must be oldest or newest.");
        }
        if (action.op === "move" && !Number.isFinite(action.heading) && action.heading !== "last-source"
            && !movementHeadings.includes(action.heading)) {
          fail("move requires a heading in degrees or a supported local heading.");
        }
        if (action.op === "choose-movement" || action.op === "choose-activity") {
          const validChoice = o => record(o) && positive(o.weight)
            && (o.heading === "hold" || movementHeadings.includes(o.heading) || Number.isFinite(o.heading)
              || (action.op === "choose-activity" && o.heading === "emit" && nonnegative(o.budget ?? 0)));
          if (!nonnegative(action.reserveFloor) || !Array.isArray(action.options)
              || !action.options.every(validChoice) || !action.options.some(o => o.heading === "hold")
              || new Set(action.options.map(o => o.heading)).size !== action.options.length
              || !Number.isFinite(total(action.options, o => o.weight))) {
            fail(action.op + " requires a nonnegative reserveFloor and unique weighted options, including hold.");
          }
        }
        if (action.op === "emit" && action.receiver !== undefined
            && (!ids.includes(action.receiver) || action.receiver === id)) {
          fail("emit receiver must name another node.");
        }
        if (action.turnDegrees !== undefined && (!positive(action.turnDegrees) || action.turnDegrees > 180)) {
          fail("turnDegrees must be above zero and at most 180.");
        }
        if (action.maxSourceAge !== undefined && (!Number.isSafeInteger(action.maxSourceAge) || action.maxSourceAge < 0)) {
          fail("maxSourceAge must be a nonnegative integer.");
        }
      }
      if (["move", "choose-movement", "choose-activity"].filter(op => kinds.has(op)).length > 1) {
        fail("Use at most one locomotion request per plan.");
      }
      if (kinds.has("emit") && kinds.has("choose-activity")) {
        fail("Use one emission request or one shared activity choice per plan.");
      }
      if (kinds.has("hold") && kinds.size > 1) fail("hold must be the only action in a plan.");
      if (["seek-y", "pickup", "carry", "present"].filter(op => kinds.has(op)).length > 1) {
        fail("A plan can request at most one Z₂ operation.");
      }
    }
  }
  const sourceIds = new Set(ids);
  for (const p of config.sources) {
    if (!record(p) || !validText(p.id) || sourceIds.has(p.id)
        || !Number.isFinite(p.x) || !Number.isFinite(p.y) || !positive(p.units)
        || !Number.isSafeInteger(p.every) || p.every < 1 || !Number.isSafeInteger(p.start ?? 1)
        || (p.start ?? 1) < 1 || !positive(p.frequency ?? s.natural) || !Number.isFinite(p.phase ?? 0)) {
      fail("Each perturbation site needs a unique id, x, y, units and positive integer every.");
    }
    for (const field of Object.keys(p)) {
      if (!["id", "x", "y", "units", "every", "start", "frequency", "phase"].includes(field)) {
        fail("Unsupported perturbation field: " + field);
      }
    }
    sourceIds.add(p.id);
  }
  for (const [context, spec] of Object.entries(config.contexts)) {
    if (!validText(context) || !record(spec) || (spec.type !== undefined && !["number", "string", "boolean"].includes(spec.type))
        || (spec.single !== undefined && typeof spec.single !== "boolean")) fail("Invalid context declaration.");
  }
  const featureIds = new Set();
  for (const f of config.features) {
    if (!record(f) || !validText(f.id) || featureIds.has(f.id) || !validText(f.context)
        || !nonnegative(f.reach ?? 0) || !nonnegative(f.depth ?? 0) || ("value" in f && !scalar(f.value))) {
      fail("Each feature needs a unique id, context and nonnegative reach or depth weights.");
    }
    featureIds.add(f.id);
  }
  for (const p of config.pressure) {
    if (!record(p) || !validText(p.context) || !nonnegative(p.rate)
        || !Number.isSafeInteger(p.first ?? 1) || !Number.isSafeInteger(p.last ?? Number.MAX_SAFE_INTEGER)
        || (p.first ?? 1) < 1 || (p.last ?? Infinity) < (p.first ?? 1)) fail("Invalid retention pressure interval.");
  }
  return config;
}

function makeWorld(seed, count, input = {}) {
  if (!Number.isSafeInteger(seed) || !Number.isInteger(count) || count < 1 || count > 36) fail("Use an integer seed and 1–36 nodes.");
  const ids = labels(count), config = validate(copy(input), ids), s = config.settings;
  let state = seed >>> 0;
  const random = () => {
    state = (Math.imul(1664525, state) + 1013904223) >>> 0;
    return state / 4294967296;
  };
  const nodes = ids.map((id, index) => {
    const x = 0.1 + 0.8 * random(), y = 0.1 + 0.8 * random(), phase = TAU * random();
    const configuredHz = config.nodeFrequenciesHz[id];
    const natural = configuredHz === undefined ? s.natural : configuredHz * TAU * s.tickSeconds;
    return {
      id, x, y, E: s.initialU,
      range: s.reachMin, depth: s.depthMin, Y: [], X: [], features: [], lastSource: null,
      locomotion: {heading: degrees(phase), randomState: (seed ^ Math.imul(index + 1, 0x9e3779b9)) >>> 0},
      z1: {angle: radians(135), ticket: null},
      z2: {angle: radians(45), mode: "empty", encounter: null, motion: null, cargo: null},
      theta: {phase, frequency: natural, natural, readiness: s.basalReadiness, coherence: 0},
      decision: {reason: "Initial state", available: [], options: [], plan: []},
      accounts: {ambient: 0, social: 0, perturbation: 0, spent: 0}
    };
  });
  return {seed, config, nodes, tick: 0, sequence: 0, flight: [], events: [], flows: [],
    ledger: {initial: count * s.initialU, boundary: 0, work: 0, leak: 0, routing: 0, uncaptured: 0, overflow: 0}};
}
function log(w, node, kind, detail = {}) {
  w.events.push({tick: w.tick, node: node?.id ?? null, kind, ...detail});
}
function pay(w, n, cost, kind) {
  if (cost > n.E + EPS) fail("Attempt to overspend " + n.id);
  const paid = Math.min(n.E, cost);
  n.E -= paid;
  n.accounts.spent += paid;
  w.ledger[kind] += paid;
  return paid;
}
function fund(w, n, amount, account) {
  const stored = clamp(amount, 0, w.config.settings.capacityU - n.E);
  n.E += stored;
  n.accounts[account] += stored;
  w.ledger.overflow += amount - stored;
  return stored;
}
const hz = (omega, settings) => omega / TAU / settings.tickSeconds;
function launch(w, from, origin, units, theta, openings, boundary, onlyReceiver) {
  const s = w.config.settings;
  const packet = "P" + (++w.sequence);
  const frequencyHz = hz(theta.frequency, s);
  const routes = openings.filter(n => n.id !== from && (!onlyReceiver || n.id === onlyReceiver)).map(n => ({id: n.id, d: distance(n, origin)}))
    .filter(route => route.d <= s.routeReach)
    .map(route => ({...route, weight: Math.exp(-s.routeAttenuation * route.d)}));
  const normalization = Math.max(1, total(routes, route => route.weight));
  let sent = 0;
  for (const route of routes) {
    const unitsHere = units * route.weight / normalization;
    sent += unitsHere;
    w.flight.push({
      packet, from, to: route.id, distance: route.d, origin: {x: origin.x, y: origin.y},
      at: w.tick + Math.max(1, Math.ceil(route.d / s.propagationLength)),
      energy: unitsHere, phase: theta.phase - route.d * s.phasePerLength, frequency: theta.frequency, frequencyHz,
      boundary
    });
  }
  const lost = Math.max(0, units - sent);
  w.ledger.routing += lost;
  return {packet, units, frequencyHz, routed: sent, lost, routes: routes.length};
}
function receive(w, n, at, arrivals) {
  const s = w.config.settings, bands = new Map(), sensed = [];
  let social = 0, external = 0;
  const flows = [], measuredHz = new Set();
  for (const p of arrivals) {
    const captured = p.energy * s.capture;
    w.ledger.uncaptured += p.energy - captured;
    if (p.boundary) external += captured;
    else social += captured;
    const affectsTheta = p.distance <= at.range;
    flows.push({packet: p.packet, from: p.from, to: n.id, origin: p.origin,
      destination: {x: at.x, y: at.y}, frequencyHz: p.frequencyHz,
      incidentU: p.energy, capturedU: captured, affectsTheta, boundary: p.boundary});
    if (!affectsTheta) continue;
    sensed.push(p);
    const band = Math.floor(p.frequency / s.bandWidth);
    if (!bands.has(band)) bands.set(band, {band, count: 0, re: 0, im: 0, support: 0, peerSupport: 0});
    const g = bands.get(band);
    if (g.count >= s.detectorLimit) continue;
    const weight = Math.sqrt(p.energy / s.referenceU) / (1 + ((p.frequency - at.theta.frequency) / s.tuningWidth) ** 2);
    g.count++;
    if (weight > 0) measuredHz.add(p.frequencyHz);
    g.re += weight * Math.cos(p.phase);
    g.im += weight * Math.sin(p.phase);
    g.support += weight;
    if (!p.boundary) g.peerSupport += weight;
  }
  // Full simultaneous supply is allocated proportionally when storage would overflow.
  const gross = s.ambientU + social + external;
  const ratio = gross > 0 ? Math.min(1, (s.capacityU - n.E) / gross) : 1;
  const credited = {ambient: fund(w, n, s.ambientU * ratio, "ambient"),
    social: fund(w, n, social * ratio, "social"), perturbation: fund(w, n, external * ratio, "perturbation")};
  w.ledger.overflow += gross * (1 - ratio);
  const peerRatio = social > 0 ? credited.social / social : 0;
  const siteRatio = external > 0 ? credited.perturbation / external : 0;
  for (const flow of flows) {
    flow.storedU = flow.capturedU * (flow.boundary ? siteRatio : peerRatio);
    w.flows.push(flow);
    log(w, n, flow.boundary ? "Site pulse arrived" : "Peer pulse arrived",
      {packet: flow.packet, from: flow.from, frequencyHz: flow.frequencyHz,
        incidentU: flow.incidentU, captureU: flow.capturedU, storedU: flow.storedU, affectsTheta: flow.affectsTheta});
  }
  if (gross) log(w, n, "Reserve supplied", {grossU: gross, storedU: credited, overflowU: gross * (1 - ratio)});
  const ranked = [...bands.values()].map(g => ({...g, magnitude: Math.hypot(g.re, g.im)}))
    .sort((a, b) => b.magnitude - a.magnitude || a.band - b.band);
  const best = ranked[0];
  const re = best?.re ?? 0, im = best?.im ?? 0, support = best?.support ?? 0, magnitude = best?.magnitude ?? 0;
  const forcing = (im * Math.cos(at.theta.phase) - re * Math.sin(at.theta.phase)) / (1 + support);
  const gain = s.phaseGain * (s.basalGain + (1 - s.basalGain) * at.theta.coherence);
  const natural = at.theta.natural;
  const floor = Math.min(0.01, natural);
  n.theta.frequency = approach(at.theta.frequency, clamp(natural + gain * forcing, floor, natural + s.phaseGain), s.frequencyRate);
  n.theta.phase += n.theta.frequency;
  n.theta.readiness = approach(at.theta.readiness, s.basalReadiness + (1 - s.basalReadiness) * magnitude / (1 + magnitude), s.readinessRate);
  n.theta.coherence = approach(at.theta.coherence, magnitude / (s.supportWeight + support), s.coherenceRate);
  n.excitation = {accessible: sensed.length, magnitude, support, forcing,
    peerWithinReach: sensed.filter(p => !p.boundary).length, peerSupport: best?.peerSupport ?? 0,
    arrivals: flows.map(p => ({from: p.from, boundary: p.boundary, frequencyHz: p.frequencyHz,
      incidentU: p.incidentU, storedU: p.storedU, affectsTheta: p.affectsTheta})),
    measuredHz: [...measuredHz]};
  if (sensed.length === 1) {
    const arrival = sensed[0];
    const dx = arrival.origin.x - at.x, dy = arrival.origin.y - at.y;
    if (Math.hypot(dx, dy) > EPS) n.lastSource = {bearing: degrees(Math.atan2(dy, dx)), tick: w.tick};
  }
  return [...measuredHz].map(value => ({
    id: "Y" + (++w.sequence), context: "resonance-frequency", value, unit: "Hz", t: w.tick,
    quality: 1, challenge: 0, picked: false, origins: [], provenance: []
  }));
}

function memories(w, n, observations) {
  const s = w.config.settings;
  const keys = new Set(observations.map(o => keyOf(o.context, o.value)));
  for (const y of n.Y) {
    const pressure = total(w.config.pressure.filter(p => p.context === y.context
      && w.tick >= (p.first ?? 1) && w.tick <= (p.last ?? Infinity)), p => p.rate);
    const underuse = keys.has(keyOf(y.context, y.value)) ? 0 : 1 / n.depth;
    y.quality *= Math.exp(-underuse - pressure);
    y.challenge += pressure;
  }
  const expired = n.Y.filter(y => y.quality < s.pruneQuality);
  n.Y = n.Y.filter(y => y.quality >= s.pruneQuality);
  for (const y of expired) log(w, n, "Y trace deteriorated", {id: y.id});
  n.Y.push(...observations);
  for (const o of observations) log(w, n, "Y retained frequency", {trace: o.id, frequencyHz: o.value});
  while (n.Y.length > s.fifo) log(w, n, "Y FIFO eviction", {id: n.Y.shift().id});
}
function development(w, n, observations) {
  const cfg = w.config, s = cfg.settings;
  const flags = new Set(n.features);
  const reachWeight = total(cfg.features, f => f.reach ?? 0);
  const depthWeight = total(cfg.features, f => f.depth ?? 0);
  const active = cfg.features.filter(f => flags.has(f.id));
  const reach = reachWeight ? total(active, f => f.reach ?? 0) / reachWeight : 0;
  const depth = depthWeight ? total(active, f => f.depth ?? 0) / depthWeight : 0;
  n.range = approach(n.range, s.reachMin + (s.reachMax - s.reachMin) * reach, s.reachRate);
  n.depth = approach(n.depth, s.depthMin + (s.depthMax - s.depthMin) * depth, s.depthRate);
  for (const f of cfg.features) {
    if (flags.has(f.id)) continue;
    const matched = observations.some(o => o.context === f.context && (!("value" in f) || f.value === o.value)
      && o.origins.length && n.X.some(x => x.context === o.context && x.value === o.value
        && x.evidence.some(e => e.origins.length && e.origins.every(origin => !o.origins.includes(origin))
          && !e.provenance.some(id => o.provenance.includes(id)))));
    if (!matched) continue;
    n.features.push(f.id);
    log(w, n, "Development feature corroborated", {feature: f.id});
  }
}
function qualified(w, n, retry = false) {
  const s = w.config.settings;
  return n.Y.filter(y => {
    const age = w.tick - y.t;
    const required = s.qualification === "routine"
      ? s.lowerAge + (s.ordinaryAge - s.lowerAge) / (1 + y.challenge / s.challengeScale) : s.ordinaryAge;
    return (retry || !y.picked) && y.quality + EPS >= s.qualifyQuality && age + EPS >= required
      && (s.qualification === "routine" || y.challenge + EPS >= s.challengeFloor);
  });
}
function planSweep(angle, target, aperture, end, direction) {
  const center = target + (end === -1 ? Math.PI : 0);
  const edges = direction => wrap(direction * (center - direction * aperture - angle));
  const delta = wrap(angle - center + Math.PI) - Math.PI;
  if (Math.abs(delta) <= aperture + EPS) return {end, direction: direction ?? 1, remaining: 0};
  if (direction) return {end, direction, remaining: edges(direction)};
  const plus = edges(1), minus = edges(-1), chosen = plus < minus ? 1 : -1;
  return {end, direction: chosen, remaining: Math.min(plus, minus)};
}
function spendSweep(w, n, axis, motion, budget) {
  const s = w.config.settings;
  const costPerAngle = axis === n.z1 ? s.z1UPerRadian : s.z2UPerRadian;
  const travel = Math.min(motion.remaining, radians(s.sweepDegrees), budget / costPerAngle);
  axis.angle += motion.direction * travel;
  motion.remaining = Math.max(0, motion.remaining - travel);
  pay(w, n, travel * costPerAngle, "work");
  return travel;
}
const requestedLaunchU = (settings, theta) => settings.launchMaxU * theta.readiness ** 2;
function capability(w, n, theta) {
  const s = w.config.settings, z = n.z2, y = qualified(w, n);
  const pr = n.z1.ticket;
  const start = s.funding === "split-cost" ? s.presentU : s.attemptU;
  const launch = requestedLaunchU(s, theta);
  return {y, eligible: {
    hold: 0, "seek-y": z.mode === "empty" ? EPS : null,
    pickup: z.mode === "at-y" && y.length ? s.pickupU : null,
    carry: z.mode === "carrying" ? EPS : null, present: z.mode === "at-x" && !pr ? start : null,
    recover: pr ? EPS : null, emit: launch > 0 && launch >= s.launchFloorU ? launch : null,
    move: EPS, "choose-movement": 0, "choose-activity": 0
  }};
}
function localPlan(w, n, theta) {
  const state = capability(w, n, theta);
  const tests = {
    always: true, "empty-away": n.z2.mode === "empty",
    "qualified-at-y": n.z2.mode === "at-y" && state.y.length > 0,
    "qualified-for-retry": n.z2.mode === "at-y" && qualified(w, n, true).length > 0,
    loaded: n.z2.mode === "carrying", "at-x": n.z2.mode === "at-x",
    "recovery-pending": Boolean(n.z1.ticket), "can-emit": state.eligible.emit !== null && n.E + EPS >= state.eligible.emit,
    "has-contact": Boolean(n.lastSource),
    "peer-excited": (n.excitation?.peerWithinReach ?? 0) > 0,
    "peer-credited": n.accounts.social > 0
  };
  const policy = w.config.nodePolicies[n.id] ?? w.config.policy;
  const matches = (entry, pattern) => entry.context === pattern.context
    && (!Object.hasOwn(pattern, "value") || entry.value === pattern.value);
  const seen = (entry, pattern) => matches(entry, pattern) && (!pattern.role || entry.role === pattern.role);
  const selected = policy.findIndex(r => (r.minU ?? 0) <= n.E && r.when.every(guard => tests[guard])
    && (!r.observed || n.Y.some(y => seen(y, r.observed)))
    && (!r.incorporated || n.X.some(x => matches(x, r.incorporated)
      && (!r.incorporated.role || x.evidence.some(e => e.role === r.incorporated.role)))));
  const plan = selected < 0 ? [] : policy[selected].do;
  n.decision = {reason: selected < 0 ? (policy.length ? "No local rule matched" : "Local policy unspecified")
    : "Local rule " + (selected + 1), openingU: n.E, openingTheta: copy(theta),
    available: Object.entries(tests).filter(pair => pair[1]).map(pair => pair[0]),
    options: Object.entries(state.eligible).map(([op, cost]) => ({op, cost, affordable: cost !== null && n.E >= cost})),
    plan: copy(plan), taken: []};
  return {plan, state};
}
function movementHeading(n, heading, action, tickNumber) {
  if (Number.isFinite(heading)) return heading;
  const current = n.locomotion.heading;
  const turn = action.turnDegrees ?? 45;
  if (heading === "continue") return current;
  if (heading === "left") return current + turn;
  if (heading === "right") return current - turn;
  if (heading === "reverse") return current + 180;
  const source = n.lastSource;
  if (!source) return null;
  if (heading === "last-source") return source.bearing;
  if (tickNumber - source.tick > (action.maxSourceAge ?? 2)) return null;
  if (heading === "toward-source") return source.bearing;
  if (heading === "away-source") return source.bearing + 180;
  return null;
}
function activityChoices(n, action, settings, tickNumber, budget, theta = n.theta) {
  const cost = settings.stepLength * settings.locomotionUPerLength;
  const available = Math.min(budget, Math.max(0, n.E - action.reserveFloor));
  return action.options.map(option => {
    if (option.heading === "hold") return {...option, costU: 0, eligible: true};
    if (option.heading === "emit") {
      const costU = Math.min(available, option.budget ?? Infinity, requestedLaunchU(settings, theta));
      const eligible = costU > 0 && costU + EPS >= settings.launchFloorU;
      return {...option, costU, eligible,
        reason: eligible ? null : "Available pulse budget below launch floor"};
    }
    const bearing = movementHeading(n, option.heading, action, tickNumber);
    const reason = bearing === null ? "No recent distinguishable source" :
      available + EPS < cost ? "Protected reserve or action budget" : null;
    return {...option, bearing, costU: cost, eligible: !reason, reason,
      observation: ["toward-source", "away-source"].includes(option.heading) && bearing !== null
        ? {tick: n.lastSource.tick, bearing: n.lastSource.bearing} : null};
  });
}
function weightedChoice(options, draw) {
  const pool = options.filter(o => o.eligible);
  let mark = draw * total(pool, o => o.weight);
  for (const option of pool) {
    if (mark < option.weight) return option;
    mark -= option.weight;
  }
  return pool.at(-1);
}
function movementDraw(n) {
  n.locomotion.randomState = (Math.imul(1664525, n.locomotion.randomState) + 1013904223) >>> 0;
  return n.locomotion.randomState / 4294967296;
}
function moveNode(w, n, heading, length) {
  const cost = length * w.config.settings.locomotionUPerLength;
  n.locomotion.heading = ((heading % 360) + 360) % 360;
  n.x += length * Math.cos(radians(heading));
  n.y += length * Math.sin(radians(heading));
  pay(w, n, cost, "work");
}
function emitPulse(w, n, opening, units, receiver) {
  const paid = Math.min(n.E, units);
  n.E -= paid;
  n.accounts.spent += paid;
  return launch(w, n.id, opening, paid, opening.theta, w.openings, false, receiver);
}
function doAction(w, n, opening, planned, action, recoveryAtOpening) {
  const s = w.config.settings, z = n.z2, op = action.op;
  const y = op === "pickup" && action.retry === true ? qualified(w, n, true) : planned.y;
  const cost = op === "pickup" && z.mode === "at-y" && y.length ? s.pickupU : planned.eligible[op];
  const beforeU = n.E;
  const budget = Math.min(beforeU, action.budget ?? beforeU);
  const note = (result, detail = {}) => {
    const accounting = {beforeU, paidU: beforeU - n.E, afterU: n.E, ...detail};
    n.decision.taken.push({op, result, ...accounting});
    log(w, n, result, {op, ...accounting});
  };
  if (op === "hold") return note("Held reserve");
  if (cost === null || (op === "present" && recoveryAtOpening)) return note("Action unavailable");
  if (budget + EPS * 0.05 < cost) return note("Held for funds", {budgetU: budget, neededU: cost});
  if (op === "seek-y") {
    if (!z.motion) {
      const options = [1, -1].map(end => planSweep(z.angle, Math.PI / 2, radians(s.apertureDegrees), end));
      z.motion = options.sort((a, b) => a.remaining - b.remaining)[0];
    }
    const travel = spendSweep(w, n, z, z.motion, budget);
    if (z.motion.remaining <= EPS) {
      z.mode = "at-y";
      z.encounter = {end: z.motion.end};
      z.motion = null;
    }
    return note(z.mode === "at-y" ? "Z₂ at Y" : "Z₂ empty sweep", {degrees: degrees(travel)});
  }
  if (op === "pickup") {
    const trace = action.order === "newest" ? y.at(-1) : y[0];
    pay(w, n, s.pickupU, "work");
    z.cargo = {id: "C" + (++w.sequence), trace: copy(trace), end: z.encounter.end, approach: null};
    trace.picked = true;
    z.encounter = null;
    z.mode = "carrying";
    z.motion = planSweep(z.angle, 0, radians(s.apertureDegrees), z.cargo.end);
    return note("Z₂ copied Y", {carry: z.cargo.id, trace: trace.id, value: trace.value, unit: trace.unit});
  }
  if (op === "carry") {
    const travel = spendSweep(w, n, z, z.motion, budget);
    if (travel > EPS) z.cargo.approach = z.motion.direction;
    if (z.motion.remaining <= EPS && z.cargo.approach) {
      z.mode = "at-x";
      z.encounter = {carry: z.cargo.id, end: z.cargo.end, approach: z.cargo.approach};
      z.motion = null;
    }
    return note(z.mode === "at-x" ? "Z₂ arrived at X" : "Z₂ loaded sweep", {degrees: degrees(travel), carry: z.cargo.id});
  }
  if (op === "present") {
    const cargo = z.cargo, trace = cargo.trace;
    const schema = Object.hasOwn(w.config.contexts, trace.context) ? w.config.contexts[trace.context] : {};
    const conflicting = schema.single && n.X.some(x => x.context === trace.context && x.value !== trace.value);
    const invalidType = schema.type && typeof trace.value !== schema.type;
    const debit = pay(w, n, cost, "work");
    const remainder = s.attemptU - debit;
    const energeticFailure = s.funding === "split-cost" && budget - debit + EPS < remainder;
    if (s.funding === "split-cost" && !conflicting && !invalidType && !energeticFailure) pay(w, n, remainder, "work");
    const attempt = "A" + (++w.sequence);
    z.cargo = null;
    z.encounter = null;
    z.mode = "empty";
    const event = {attempt, carry: cargo.id, trace: trace.id, value: trace.value, unit: trace.unit, context: trace.context};
    if (invalidType || conflicting || energeticFailure) {
      n.z1.ticket = {attempt, direction: -cargo.approach, remaining: radians(s.recoveryDegrees)};
      return note("X rejected loaded attempt", {...event, cause: invalidType ? "Declared type" : conflicting ? "Declared single-valued context" : "Paid presentation, commit funds short"});
    }
    let x = n.X.find(x => x.context === trace.context && x.value === trace.value);
    if (x?.evidence.some(e => e.id === trace.id)) return note("X redundant delivery", event);
    if (!x) {
      x = {context: trace.context, value: trace.value, unit: trace.unit, evidence: []};
      n.X.push(x);
    }
    x.evidence.push(trace);
    return note("X incorporated", event);
  }
  if (op === "recover") {
    const ticket = n.z1.ticket;
    const travel = spendSweep(w, n, n.z1, ticket, budget);
    if (ticket.remaining <= EPS) n.z1.ticket = null;
    return note("Z₁ counter-rotated", {attempt: ticket.attempt, degrees: degrees(ticket.direction * travel), remainingDegrees: degrees(ticket.remaining)});
  }
  if (op === "emit") return note("Emitted excitation", emitPulse(w, n, opening, cost, action.receiver));
  if (op === "choose-movement" || op === "choose-activity") {
    const options = activityChoices(n, action, s, w.tick, budget, opening.theta);
    const hasMove = options.some(o => o.eligible && !["hold", "emit"].includes(o.heading));
    const canEmit = options.some(o => o.eligible && o.heading === "emit");
    const draw = hasMove || canEmit ? movementDraw(n) : null;
    const chosen = weightedChoice(options, draw ?? 0);
    const decision = {choice: chosen.heading, reserveFloorU: action.reserveFloor, options, draw};
    if (chosen.heading === "emit") {
      return note("Emitted excitation", {...decision, ...emitPulse(w, n, opening, chosen.costU)});
    }
    if (chosen.heading === "hold") {
      const result = hasMove ? "Chose to hold with a funded move available" :
        canEmit ? "Chose to hold with a funded emission available" :
        op === "choose-movement" ? "Held with no eligible move" : "Held with no funded activity";
      return note(result, decision);
    }
    moveNode(w, n, chosen.bearing, s.stepLength);
    return note("Chose to move", {...decision, heading: chosen.bearing, length: s.stepLength});
  }
  const chosen = movementHeading(n, action.heading, action, w.tick);
  if (!Number.isFinite(chosen)) return note("No local source bearing");
  const length = Math.min(s.stepLength, budget / s.locomotionUPerLength);
  moveNode(w, n, chosen, length);
  return note("Moved", {heading: chosen, length});
}
function balance(w) {
  const reserve = total(w.nodes, n => n.E);
  const inFlight = total(w.flight, p => p.energy);
  const {initial, boundary, work, leak, routing, uncaptured, overflow} = w.ledger;
  const terminal = work + leak + routing + uncaptured + overflow;
  return {reserve, inFlight, terminal, residual: initial + boundary - reserve - inFlight - terminal};
}
function tick(w) {
  w.tick++;
  w.events = [];
  w.flows = [];
  const s = w.config.settings;
  const opening = w.nodes.map(n => ({id: n.id, x: n.x, y: n.y, range: n.range, theta: copy(n.theta)}));
  w.openings = opening;
  const batches = new Map(opening.map(n => [n.id, []]));
  for (const p of w.flight) if (p.at === w.tick) batches.get(p.to).push(p);
  w.flight = w.flight.filter(p => p.at > w.tick);
  w.ledger.boundary += s.ambientU * w.nodes.length;
  for (const source of w.config.sources) {
    const elapsed = w.tick - (source.start ?? 1);
    if (elapsed < 0 || elapsed % source.every) continue;
    const frequency = source.frequency ?? s.natural;
    w.ledger.boundary += source.units;
    const emitted = launch(w, source.id, source, source.units,
      {frequency, phase: radians(source.phase ?? 0) + elapsed * frequency}, opening, true);
    log(w, null, "Environmental perturbation", {site: source.id, ...emitted});
  }
  for (let i = 0; i < w.nodes.length; i++) {
    const n = w.nodes[i], at = opening[i];
    n.accounts = {ambient: 0, social: 0, perturbation: 0, spent: 0};
    const observations = receive(w, n, at, batches.get(n.id));
    pay(w, n, Math.min(s.leakU, n.E), "leak");
    memories(w, n, observations);
    development(w, n, observations);
    const recoveryAtOpening = Boolean(n.z1.ticket);
    const {plan, state} = localPlan(w, n, at.theta);
    for (const action of plan) doAction(w, n, at, state, action, recoveryAtOpening);
  }
  delete w.openings;
  return w;
}
const Snapshot = w => copy({tick: w.tick, nodes: w.nodes, sources: w.config.sources,
  ledger: w.ledger, balance: balance(w), flights: w.flight, events: w.events, flows: w.flows});
if (typeof module !== "undefined") module.exports = {neutralSetup, makeWorld, tick, balance, Snapshot, planSweep, qualified, activityChoices, weightedChoice, validate};
const initialSetup = {
  "settings": {
    "initialU": 1,
    "capacityU": 2,
    "ambientU": 0,
    "leakU": 0,
    "pickupU": 0.1,
    "attemptU": 0.2,
    "presentU": 0.08,
    "funding": "whole-attempt",
    "z2UPerRadian": 0.19,
    "z1UPerRadian": 0.2,
    "sweepDegrees": 45,
    "recoveryDegrees": 45,
    "apertureDegrees": 2,
    "locomotionUPerLength": 0.6,
    "stepLength": 0.025,
    "fifo": 16,
    "pruneQuality": 0.12,
    "qualifyQuality": 0.35,
    "qualification": "routine",
    "ordinaryAge": 4,
    "lowerAge": 2,
    "challengeScale": 0.4,
    "challengeFloor": 0.25,
    "depthMin": 16,
    "depthMax": 36,
    "depthRate": 0.08,
    "reachMin": 0.28,
    "reachMax": 0.55,
    "reachRate": 0.08,
    "launchMaxU": 0.24,
    "launchFloorU": 0.005,
    "routeReach": 0.65,
    "routeAttenuation": 1.1,
    "capture": 0.65,
    "propagationLength": 0.23,
    "phasePerLength": 2,
    "referenceU": 0.08,
    "tuningWidth": 0.25,
    "bandWidth": 0.3,
    "detectorLimit": 4,
    "natural": 0.45,
    "basalReadiness": 0.55,
    "phaseGain": 0.17,
    "basalGain": 0.3,
    "supportWeight": 0.5,
    "frequencyRate": 0.14,
    "readinessRate": 0.16,
    "coherenceRate": 0.18,
    "tickSeconds": 1
  },
  "policy": [
    {
      "when": [
        "recovery-pending"
      ],
      "do": [
        {
          "op": "recover"
        }
      ]
    },
    {
      "when": [
        "at-x"
      ],
      "do": [
        {
          "op": "present"
        }
      ]
    },
    {
      "when": [
        "loaded"
      ],
      "do": [
        {
          "op": "carry"
        }
      ]
    },
    {
      "when": [
        "qualified-at-y"
      ],
      "minU": 0.85,
      "do": [
        {
          "op": "pickup"
        }
      ]
    },
    {
      "when": [
        "empty-away"
      ],
      "minU": 0.8,
      "do": [
        {
          "op": "seek-y"
        }
      ]
    },
    {
      "when": [
        "always"
      ],
      "do": [
        {
          "op": "choose-activity",
          "reserveFloor": 0.8,
          "turnDegrees": 45,
          "options": [
            {
              "heading": "hold",
              "weight": 1
            },
            {
              "heading": "continue",
              "weight": 1
            },
            {
              "heading": "left",
              "weight": 1
            },
            {
              "heading": "right",
              "weight": 1
            },
            {
              "heading": "emit",
              "weight": 1,
              "budget": 0.12
            }
          ]
        }
      ]
    }
  ],
  "nodePolicies": {},
  "sources": [
    {
      "id": "S1",
      "x": 0.35,
      "y": 0.45,
      "units": 0.25,
      "every": 6,
      "start": 1
    },
    {
      "id": "S2",
      "x": 0.65,
      "y": 0.6,
      "units": 0.25,
      "every": 8,
      "start": 3
    }
  ],
  "contexts": {},
  "features": [],
  "pressure": [],
  "nodeFrequenciesHz": {}
};

module.exports={makeWorld,tick,balance,Snapshot,launch,initialSetup};
