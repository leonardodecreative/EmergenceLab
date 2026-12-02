"""Audit when incorporated evidence was originally admitted to Y."""
import collections
import gzip
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parent
OUT=ROOT/'results'
data=json.loads((ROOT/'dataset.json').read_text())
counts=collections.defaultdict(collections.Counter)
baselines={}
with gzip.open(OUT/'trace-evidence.jsonl.gz','rt',encoding='utf-8') as evidence:
    for line in evidence:
        row=json.loads(line)
        key=(row['seed'],row['mode'])
        if 'id' not in row:
            baselines[key]=row['baseline_events']
            continue
        if data['rows'][row['id']]['split']!='held-out':
            continue
        admitted={(e['node'],e['trace']):e['tick']
                  for e in baselines[key]+row['followup_events'] if e['kind']=='Y retained frequency'}
        for horizon in ('primary','secondary'):
            states=row[horizon+'_X']
            cutoff=row['origin']+(8 if horizon=='primary' else 24)
            by_trace={(n['id'],t['id']):t for n in states for assoc in n['associations']
                      for t in assoc['evidence']}
            key=f'{row["seed"]}_{row["mode"]}_{horizon}'
            for event in row['followup_events']:
                if event['tick']>cutoff:
                    continue
                if event['kind']=='Z₂ copied Y':
                    admission=admitted[(event['node'],event['trace'])]
                    pickup_phase='update' if admission>row['origin'] else 'baseline'
                    counts[key]['pickup_'+pickup_phase]+=1
                if event['kind']!='X incorporated':
                    continue
                counts[key]['total']+=1
                trace=by_trace.get((event['node'],event['trace']))
                if trace is None:
                    counts[key]['unresolved']+=1
                else:
                    phase='update_admitted' if trace['t']>row['origin'] else 'baseline_admitted'
                    counts[key][phase]+=1
(OUT/'x-audit.json').write_text(json.dumps(counts,indent=2))
