"""D6 policy replay with exact D5 checkpoint and feature parity checks."""
from collections import Counter
import gzip
import hashlib
import json
from pathlib import Path
import subprocess
import sys

import numpy as np

ROOT = Path(__file__).resolve().parent
BASE = ROOT.parent
OUT = ROOT / 'results'
D5 = BASE / 'rsma-mesh-d5'
sys.path.insert(0, str(D5))
from evaluate import SEEDS, STAGES, bindings, feature_bundle, record, replay, score

REPORT_STAGES = ('Y', 'X', 'X_trace', 'X_state', 'X_timing', 'combined')


def ids_from_x(nodes):
    return {(node['id'], trace['id']) for node in nodes
            for association in node['associations'] for trace in association['evidence']}


def ids_from_y(nodes):
    return {(node['id'], trace) for node in nodes for trace in node['traces']}


def transfer_audit(reply, branch, horizon):
    origin = branch['origin']
    cutoff = origin + (8 if horizon == 'primary' else 24)
    admissions = {(e['node'], e['trace']): e['tick']
                  for e in reply['baselineJournal'] + branch['journal']
                  if e['kind'] == 'Y retained frequency'}
    baseline_x = ids_from_x(reply['preReport']['xRaw'])
    x = ids_from_x(branch[horizon]['xRaw'])
    baseline_y = ids_from_y(reply['preY'])
    y = ids_from_y(branch[horizon+'Y'])
    summary = Counter({'baseline_x_retained': len(baseline_x & x),
                       'baseline_x_available': len(baseline_x),
                       'baseline_y_retained': len(baseline_y & y),
                       'baseline_y_available': len(baseline_y)})
    # Zero lost X receipts is a measured invariant here, not a decoder assumption.
    assert baseline_x <= x
    first_fresh_x = None
    for event in branch['journal']:
        if event['tick'] > cutoff:
            continue
        roles = {'Z₂ copied Y': 'pickup', 'X incorporated': 'incorporated',
                 'X rejected loaded attempt': 'rejected', 'X redundant delivery': 'redundant'}
        kind = roles.get(event['kind'])
        if kind is None:
            continue
        tick = admissions[(event['node'],event['trace'])]
        phase = 'update' if tick > origin else 'baseline'
        summary[f'{kind}_{phase}'] += 1
        if kind == 'incorporated' and phase == 'update' and first_fresh_x is None:
            first_fresh_x = event['tick'] - origin
    summary['branch_with_fresh_x'] = int(first_fresh_x is not None)
    return dict(summary), first_fresh_x


def validate_inputs():
    for path, expected in json.loads((ROOT/'PLAN-SHA256.json').read_text()).items():
        assert hashlib.sha256((BASE/path).read_bytes()).hexdigest() == expected, path
    # The transition, telemetry and measurement code inherited from D5 is exact.
    shipped = (ROOT/'replay.cjs').read_text().split('// D6 wrapper.')[0]
    archived = (D5/'replay.cjs').read_text().split('function run({seed,blind,reset,baseline,updates}) {')[0]
    assert shipped == archived


def main():
    validate_inputs()
    rows = json.loads((D5/'dataset.json').read_text())['rows']
    pair_indices = bindings(rows)
    old = json.loads((D5/'results/scores.json').read_text())
    old_arrays = np.load(D5/'results/features.npz',allow_pickle=False)
    bins = old_arrays['bins']
    result = {'seeds':{}, 'oldest_exact_feature_arrays':0, 'oldest_exact_score_records':0,
              'archived_checkpoint_matches':0, 'branches':0, 'held_out_cases':60,
              'held_out_opposite_goal_pairs':20}
    archived_arrays = {}

    worker = subprocess.Popen(['node',str(ROOT/'replay.cjs')],stdin=subprocess.PIPE,
                              stdout=subprocess.PIPE,text=True)
    try:
        with gzip.open(OUT/'trace-evidence.jsonl.gz','wt',encoding='utf-8') as evidence:
            for seed in SEEDS:
                result['seeds'][str(seed)] = {}
                for blind, mode in [(False,'peer_on'), (True,'peer_off')]:
                    original = old['seeds'][str(seed)][mode+'_retained']
                    arms = result['seeds'][str(seed)][mode] = {}
                    all_values = {order:{h:{stage:[] for stage in STAGES} for h in ('primary','secondary')}
                                  for order in ('oldest','newest')}
                    audits = {order:{h:{'totals':Counter(),'first_fresh_x':{}}
                                     for h in ('primary','secondary')} for order in all_values}
                    for i in range(0,len(rows),3):
                        group = rows[i:i+3]
                        reply = replay(worker, {
                            'seed':seed, 'blind':blind, 'baseline':bins[group[0]['baseline']].tolist(),
                            'updates':[bins[r['update']].tolist() for r in group],
                            'archivedHash':original['checkpoint_hashes'][i//3],
                        })
                        result['archived_checkpoint_matches'] += 1
                        record(evidence,{'seed':seed,'mode':mode,'baseline':group[0]['baseline'],
                            'hash':reply['expectedHash'],'baseline_events':reply['baselineJournal'],
                            'baseline_X':reply['preReport']['xRaw'],'baseline_Y':reply['preY']})
                        for order, branches in reply['branches'].items():
                            for row, branch in zip(group,branches):
                                assert branch['openingHash'] == reply['expectedHash']
                                result['branches'] += 1
                                for horizon, values in all_values[order].items():
                                    for stage in STAGES:
                                        values[stage].append(branch[horizon]['values'][stage])
                                    if row['split']=='held-out':
                                        counts, elapsed = transfer_audit(reply,branch,horizon)
                                        audits[order][horizon]['totals'].update(counts)
                                        audits[order][horizon]['first_fresh_x'][str(row['id'])] = elapsed
                                record(evidence,{'seed':seed,'mode':mode,'order':order,'id':row['id'],
                                    'origin':branch['origin'],'hash':branch['openingHash'],
                                    'events':branch['journal'],'primary_X':branch['primary']['xRaw'],
                                    'secondary_X':branch['secondary']['xRaw'],'primary_Y':branch['primaryY'],
                                    'secondary_Y':branch['secondaryY'],'ledger':branch['ledger'],
                                    'stimulation':branch['stimulation'],'quiet':branch['quiet']})
                    for order, horizons in all_values.items():
                        arms[order] = {}
                        for horizon, values in horizons.items():
                            features = feature_bundle(values)
                            features['X_state'] = np.column_stack((features['X'],features['X_trace']))
                            scores = {stage:score(features[stage],rows,pair_indices) for stage in REPORT_STAGES}
                            arms[order][horizon] = {'scores':scores,'audit':audits[order][horizon]}
                            for stage in STAGES:
                                v = features[stage]
                                archived_arrays[f'{seed}_{mode}_{order}_{horizon}_{stage}'] = v
                                if order=='oldest':
                                    key=f'{seed}_{mode}_retained_{horizon}_{stage}'
                                    assert np.array_equal(v,old_arrays[key]), key
                                    result['oldest_exact_feature_arrays'] += 1
                            if order=='oldest':
                                for stage in ('Y','X','X_trace','X_timing','combined'):
                                    assert scores[stage] == original[horizon][stage], (seed, mode, horizon, stage)
                                    result['oldest_exact_score_records'] += 1
                        p = arms[order]['primary']
                        t = p['audit']['totals']
                        print(seed,mode,order,
                              {s:(p['scores'][s]['2']['correct'],p['scores'][s]['2']['both_bindings_correct'])
                               for s in ('Y','X','X_state','combined')},
                              f'fresh pickups={t["pickup_update"]} fresh X={t["incorporated_update"]}',
                              flush=True)
    finally:
        worker.stdin.close()
        worker.wait(timeout=10)

    assert result['archived_checkpoint_matches'] == 240
    assert result['branches'] == 1440
    np.savez_compressed(OUT/'features.npz',**archived_arrays)
    (OUT/'scores.json').write_text(json.dumps(result,indent=2))


if __name__=='__main__':
    main()
