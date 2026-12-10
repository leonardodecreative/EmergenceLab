"""Audit whether an update-period trace was eligible at each recorded D5 pickup.

Run with the root of the unzipped D5 evidence as an optional positional argument.
The audit uses only saved admissions, evictions and pickup receipts. It applies
a conservative quality bound under the frozen D5 configuration, where traces
start at quality 1, pressure is empty and depth stays at its initial value.
"""
import argparse
from collections import Counter, defaultdict
import gzip
import json
from math import exp
from pathlib import Path
from subprocess import check_output


def audit(root):
    core = root / 'rsma-llm-preflight/vendor/cockpit-core.cjs'
    config = json.loads(check_output([
        'node', '-e', 'console.log(JSON.stringify(require(process.argv[1]).initialSetup))',
        str(core.resolve()),
    ], text=True))
    settings = config['settings']
    assert config['pressure'] == config['features'] == []
    assert settings['qualification'] == 'routine'
    policy = [action for rule in config['policy'] for action in rule['do']
              if action['op'] == 'pickup']
    assert len(policy) == 1 and not policy[0].get('retry')
    assert policy[0].get('order', 'oldest') == 'oldest'

    evidence = root / 'rsma-mesh-d5'
    cases = json.loads((evidence / 'dataset.json').read_text())['rows']
    baselines = {}
    tallies = defaultdict(Counter)
    examples = {}
    with gzip.open(evidence / 'results/trace-evidence.jsonl.gz', 'rt', encoding='utf-8') as f:
        for line in f:
            row = json.loads(line)
            if not row['mode'].endswith('_retained'):
                continue
            key = (row['seed'], row['mode'])
            if 'id' not in row:
                baselines[key] = row
                continue
            case = cases[row['id']]
            if case['split'] != 'held-out':
                continue
            reference = baselines[key]
            assert reference['baseline'] == case['baseline']
            assert reference['hash'] == row['hash']
            active = defaultdict(dict)
            previously_copied = defaultdict(set)
            for receipt in reference['baseline_events'] + row['followup_events']:
                node, tick, kind = receipt['node'], receipt['tick'], receipt['kind']
                if kind == 'Y retained frequency':
                    active[node][receipt['trace']] = tick
                elif kind in ('Y trace deteriorated', 'Y FIFO eviction'):
                    active[node].pop(receipt['id'], None)
                elif kind == 'Z₂ copied Y':
                    selected = receipt['trace']
                    assert selected in active[node] and selected not in previously_copied[node]
                    if tick > row['origin']:
                        fresh = {
                            trace: admitted for trace, admitted in active[node].items()
                            if admitted > row['origin']
                            and tick - admitted >= settings['ordinaryAge']
                            and exp(-(tick - admitted) / settings['depthMin']) >= settings['qualifyQuality']
                            and trace not in previously_copied[node]
                        }
                        tallies[key]['pickups'] += 1
                        tallies[key]['old_trace_picked'] += active[node][selected] <= row['origin']
                        tallies[key]['fresh_eligible_at_pickup'] += bool(fresh)
                        tallies[key]['post_update_tick_'+str(tick-row['origin'])] += 1
                        if fresh and key not in examples:
                            examples[key] = {
                                'case': row['id'], 'node': node, 'pickup_tick': tick,
                                'selected_trace': selected,
                                'selected_admitted_tick': active[node][selected],
                                'eligible_fresh_traces_and_admission_ticks': fresh,
                            }
                    previously_copied[node].add(selected)
    return [
        {'seed': seed, 'mode': mode, **counts, 'example': examples.get((seed, mode))}
        for (seed, mode), counts in sorted(tallies.items())
    ]


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path, nargs='?', default=Path.cwd())
    args = parser.parse_args()
    print(json.dumps(audit(args.root), indent=2))
