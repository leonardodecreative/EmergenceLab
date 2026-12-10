"""Render D6 results and assemble the replayable evidence package."""
import hashlib
import json
from pathlib import Path
from statistics import median
import zipfile

ROOT = Path(__file__).resolve().parent
BASE = ROOT.parent
OUT = ROOT/'results'
D5 = BASE/'rsma-mesh-d5'
data = json.loads((OUT/'scores.json').read_text())
seeds = list(data['seeds'])
states = ('Y','X','X_state','combined')
modes = ('peer_off','peer_on')
orders = ('oldest','newest')
names = {'peer_off':'Off','peer_on':'On','primary':'After 8 update ticks',
         'secondary':'After 8 update ticks and 16 quiet ticks'}


def arm(seed,mode,order,horizon):
    return data['seeds'][seed][mode][order][horizon]


def cell(entry,stage,degree='2'):
    score=entry['scores'][stage][degree]
    return f'{score["correct"]}/60 · {score["both_bindings_correct"]}/20'


p=[
    '# D6 | Oldest eligible versus newest eligible',
    '',
    'The intervention changes which already-qualified Y trace Z₂ copies. Native Y retention is FIFO in both arms. '
    'The baseline, funding, qualification, input replay and observation horizons are the archived D5 settings. '
    'Peer-on and peer-off worlds each reuse their own original checkpoint. Peer off suppresses sensing of incoming parcels; their funded energy still arrives.',
    '',
    f'All {data["archived_checkpoint_matches"]} baseline hashes matched D5. The {data["branches"]} branches forked from those exact states. '
    f'The oldest arm reproduced {data["oldest_exact_feature_arrays"]} D5 feature arrays and '
    f'{data["oldest_exact_score_records"]} original score records exactly. This replay uses saved read-only model activations.',
    '',
    'Newest eligible opened the observed transfer bottleneck. By the end of the quiet window it delivered two fresh X incorporations in every held-out branch, for all three seeds and both peer settings. '
    'Oldest eligible delivered zero. At the end of eight update ticks, fresh X incorporations were already present for seed 777 and had not yet arrived for seeds 42 and 251. '
    'After the quiet window the quadratic X-frequency decoder improved from 20/60 and 0–3/20 pairs to 42–43/60 and 6–7/20 pairs. '
    'The saved Y probe feature arrays matched bit for bit at both horizons across both policies. This check applies to the measured Y readout; the native picked flags can differ.',
    '',
    'Combined quadratic pair scores increased in one arm and stayed unchanged in the other five at the primary snapshot. '
    'After the quiet window they increased by one pair at peer-on seed 251 and decreased by one at peer-off seed 251. '
    'The remaining four arms tied on the pair score. The test shows improved access to new evidence and recovered information in X without a broad loss of the measured prior-goal distinction.',
    '',
    'Each cell shows **correct three-way classifications out of 60 · both classifications correct in the 20 opposite-goal closure pairs**. '
    'A pair uses the same status update under opposite baseline goals. The held-out layouts repeat across seeds. '
    'X frequency uses the same 64-bin per-node representation as D5. X with evidence includes frequency plus only the native X evidence counts and admission ages. '
    'Neither X representation uses Y or the external incorporation log. Combined uses the unchanged D5 snapshot features.',
]
for degree,title in [('2','Quadratic decoder'),('1','Linear decoder')]:
    for horizon in ('primary','secondary'):
        p.extend(['',f'## {title} · {names[horizon]}','',
            '| Peers | Seed | Pickup | Y alone | X frequency alone | X alone with stored evidence | Combined mesh |',
            '|---|---:|---|---:|---:|---:|---:|'])
        for mode in modes:
            for seed in seeds:
                for order in orders:
                    a=arm(seed,mode,order,horizon)
                    p.append(f'| {names[mode]} | {seed} | {order} | '+
                             ' | '.join(cell(a,s,degree) for s in states)+' |')

p.extend(['','## New evidence reaching X','',
          'The counts below cover the 60 held-out branches per arm. A fresh trace is a trace first admitted to Y after the update started. '
          'That definition tells when evidence entered. The held-out pair score tests whether the resulting X readout carries the relevant goal-conditioned distinction.',
          '',
          '| Peers | Seed | Pickup | Fresh pickups by tick 8 | Fresh X incorporations by tick 8 | Fresh X incorporations by tick 24 | Branches with fresh X by tick 24 | First fresh X, median tick |',
          '|---|---:|---|---:|---:|---:|---:|---:|'])
for mode in modes:
    for seed in seeds:
        for order in orders:
            primary=arm(seed,mode,order,'primary')['audit']['totals']
            after=arm(seed,mode,order,'secondary')['audit']
            totals=after['totals']
            first=[tick for tick in after['first_fresh_x'].values() if tick is not None]
            p.append(f'| {names[mode]} | {seed} | {order} | {primary.get("pickup_update",0)} | '
                     f'{primary.get("incorporated_update",0)} | {totals.get("incorporated_update",0)} | '
                     f'{totals["branch_with_fresh_x"]}/60 | {median(first) if first else "—"} |')
p.extend(['',
    'Every baseline X evidence receipt present at the fork survived to both horizons in both policies, as checked by node and trace ID. '
    'Current X stores incorporated associations and their evidence; successfully adding a trace does not replace older X receipts in this protocol. '
    'This does not guarantee that a decoder still recovers the same context or that Y qualification is identical after the policy changes local actions.',
    '',
    'The timing-only X probe remains separate in the machine scores. A policy comparison on the D5 layouts is a within-fixture causal test of changing the picker, with the same strengths and limitations as the original readouts. '
    'It is not independent validation on unseen layouts beyond the fixed D5 held-out split. No resonance or mismatch priority was tested.',
    '',
    '[D5 source report](https://chatgpt.com/library?file_id=libfile_dcb21ab0c54c8191a8a89f40a1c6b3a0&account_id=personal) · '
    '[D5 archived evidence](https://chatgpt.com/library?file_id=libfile_18404e7ae67081919a5eccf5dc12d303&account_id=personal)',
    ''])
out=BASE/'RSMA_D6_Oldest_vs_Newest_Pickup.md'
out.write_text('\n'.join(p))
files=sorted(path.relative_to(BASE) for path in ROOT.rglob('*') if path.is_file() and '__pycache__' not in path.parts)
dependencies=json.loads((ROOT/'PLAN-SHA256.json').read_text())
files.extend(Path(path) for path in dependencies if not path.startswith('rsma-mesh-d6/'))
files.append(out.relative_to(BASE))
manifest={str(path):hashlib.sha256((BASE/path).read_bytes()).hexdigest() for path in files}
with zipfile.ZipFile(BASE/'RSMA_D6_Pickup_Policy_Evidence.zip','w',zipfile.ZIP_DEFLATED) as archive:
    for f in files:
        archive.write(BASE/f,str(f))
    archive.writestr('SHA256-MANIFEST.json',json.dumps(manifest,indent=2))
with zipfile.ZipFile(BASE/'RSMA_D6_Pickup_Policy_Evidence.zip') as archive:
    assert archive.testzip() is None
    assert all(hashlib.sha256(archive.read(path)).hexdigest()==value for path,value in manifest.items())
print(f'Packaged and verified {len(files)} files.')
