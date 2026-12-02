"""Summarize D5 and package all reproducible evidence."""
import hashlib
import json
from pathlib import Path
import zipfile

ROOT=Path(__file__).resolve().parent
BASE=ROOT.parent
OUT=ROOT/'results'
result=json.loads((OUT/'scores.json').read_text())
audit=json.loads((OUT/'x-audit.json').read_text())
capture=json.loads((OUT/'capture.json').read_text())
seeds=list(result['seeds'])
ctrl=result['controls']
cases=['peer_on_retained','peer_off_retained','peer_on_reset','peer_off_reset']
stages=['Y','Z2','X','X_trace','X_timing','Theta','local']


def outcome(entry,d):
    x=entry[str(d)]
    return f'{x["correct"]}/60 · {x["both_bindings_correct"]}/20'


def compare_scores(entries,d,key):
    arr=[e[str(d)][key] for e in entries]
    return '/'.join(map(str,arr))


p=[
    '# D5 | Sequential state-change readout',
    '',
    'December 2, 2026. The frozen Layer 20 observer sampled 45 prompts and evaluated 120 baseline/update cases, including 60 held-out cases across ten layouts. The LLM never received the mesh state. Full next-token logits matched bit for bit with and without the observer on ten prompts.',
    '',
    'The retained mesh recovered goal-dependent context from an otherwise identical update. With peer sensing off and the fixed quadratic decoder, '
    'the three primary scores were 47, 46 and 42 out of 60. The corresponding goal-swap scores were 9, 8 and 6 out of 20. '
    'The reset control reached 40/60 and 0/20 across every seed and sensing condition. '
    'The plain encoded delta reached 38/60 with either decoder. Its better pair score was 5/20 under the linear decoder. '
    'The linear mesh did not consistently outscore that delta. The stronger raw-input delta reached 43/60 and 8/20 under the linear decoder.',
    '',
    'The first prompt named the goal and gave an all-open map. Eight native ticks later the whole 24-node world was saved. Each relevant closure, irrelevant closure and no-change branch continued from an exact clone of its own baseline. The two possible goals for a layout received byte-identical status updates. Each update text used 67 tokens. Update relevance changes with the retained goal, so no branch classifier can reliably infer relevance from the update alone.',
    '',
    'The eight-tick primary mesh snapshot contains Y, Z₂, X, X’s stored trace history, Θ and local reserve and recovery variables. The primary decoder receives only current endogenous-state features. Incorporation timing measured by the replay log has a separate column and a separate combined score. The secondary snapshot is collected after sixteen additional ticks without boundary pulses. Buffers receive the same two encoded observations. The standalone reset uses the same seed, injects only the update, and discards elapsed mesh time and all history along with the prior reserve state.',
    '',
    'The table shows **correct three-way predictions out of 60 · correctly classified opposite-goal closure pairs out of 20**. The pair score requires both branches to receive the right relevance label despite seeing the identical update. A reset or latest-only representation cannot score such a pair. The two decoders were fixed in advance. The quadratic decoder allows a comparison to use interactions between prior and current features.',
    '',
    '| Input or control | Linear | Quadratic |',
    '|---|---:|---:|',
]
for key in ('latest_only','fifo','delta','raw_latest','raw_fifo','raw_delta'):
    p.append(f'| {key} | {outcome(ctrl[key],1)} | {outcome(ctrl[key],2)} |')
p.extend(['','| Seed | Mesh condition | Primary linear | Primary quadratic | After quiet ticks linear | After quiet ticks quadratic |',
          '|---:|---|---:|---:|---:|---:|'])
for seed in seeds:
    for mode in cases:
        ent=result['seeds'][seed][mode]
        p.append(f'| {seed} | {mode} | {outcome(ent["primary"]["combined"],1)} | '
                 f'{outcome(ent["primary"]["combined"],2)} | {outcome(ent["secondary"]["combined"],1)} | '
                 f'{outcome(ent["secondary"]["combined"],2)} |')

p.extend(['','## Where the change survived','',
          'Each cell gives the three-way counts out of 60 in seed order 42, 251 and 777. These are different initializations of the same held-out layouts.',
          '',
          '| Stage | Peer on, linear | Peer on, quadratic | Peer off, linear | Peer off, quadratic |',
          '|---|---:|---:|---:|---:|'])
for stage in stages+['combined','combined_timing']:
    parts=[]
    for mode in ('peer_on_retained','peer_off_retained'):
        entries=[result['seeds'][seed][mode]['primary'][stage] for seed in seeds]
        for d in (1,2):
            parts.append(compare_scores(entries,d,'correct'))
    p.append(f'| {stage} | '+' | '.join(parts)+' |')
p.extend(['','| Stage | Goal-swap pairs classified correctly, peer on quadratic /20 | Peer off quadratic /20 | Same post-update features across the goal swap, peer on /20 | Peer off /20 |',
          '|---|---:|---:|---:|---:|'])
for stage in stages+['combined','combined_timing']:
    on=[result['seeds'][seed]['peer_on_retained']['primary'][stage] for seed in seeds]
    off=[result['seeds'][seed]['peer_off_retained']['primary'][stage] for seed in seeds]
    p.append(f'| {stage} | {compare_scores(on,2,"both_bindings_correct")} | '
             f'{compare_scores(off,2,"both_bindings_correct")} | '
             f'{"/".join(str(v["goal_swap_collision"]) for v in on)} | '
             f'{"/".join(str(v["goal_swap_collision"]) for v in off)} |')

p.extend(['','## X trace history and timing','',
          'X is examined through final frequency counts, native stored evidence counts and admission ages, and a separate incorporation receipt view. '
          'The receipt audit links every post-update successful settlement to the tick when its underlying trace entered Y. '
          'Timing-only readouts use final-period settlement timestamps relative to update onset. '
          'Copy and evidence IDs are saved for audit and excluded from probe inputs.',
          '',
          'At every retained seed and peer setting, the held-out branches produced 120 post-update Z₂ pickups, all of traces admitted during the baseline. '
          'Neither the eight-tick update horizon nor the further sixteen quiet ticks yielded a pickup of a trace first admitted after the update began. '
          'X likewise incorporated zero update-admitted traces. The failure to advance new information is localized to the observed Y-to-Z₂ pickup path under this policy and schedule. '
          'Old X traces and timing can reflect the baseline and still fail to carry the new signal.',
          '',
          '| Seed | Peer sensing | Primary X settlements from baseline / update traces | After quiet ticks X settlements from baseline / update traces |',
          '|---:|---|---:|---:|'])
for seed in seeds:
    for mode in ('peer_on_retained','peer_off_retained'):
        primary=audit.get(f'{seed}_{mode}_primary',{})
        later=audit.get(f'{seed}_{mode}_secondary',{})
        assert primary.get('unresolved',0)==later.get('unresolved',0)==0
        p.append(f'| {seed} | {mode} | {primary.get("baseline_admitted",0)} / {primary.get("update_admitted",0)} | '
                 f'{later.get("baseline_admitted",0)} / {later.get("update_admitted",0)} |')

p.extend(['','## Baseline checks and interpretation limits','',
          f'Before any updates, decoding the cheapest route letter on held-out open maps gave {result["baseline_route"]["raw"]["1"]}/20 linear and '
          f'{result["baseline_route"]["raw"]["2"]}/20 quadratic from the raw layer, versus {result["baseline_route"]["bins"]["1"]}/20 and '
          f'{result["baseline_route"]["bins"]["2"]}/20 from the 24 quantized channels. The label is the best route letter with the baseline goal, '
          'so this check limits conclusions about a mesh receiving ambiguous goal-to-route evidence.',
          '',
          'The peer-OFF treatment preserves the parcel’s energy and arrival time while masking its phase and frequency from native reception. '
          'Boundary energy is 3.84 U per observed prompt. Every retained and reset condition begins its respective world with 24 native reserve units. '
          'The reset intentionally loses the entire baseline phase, so paired binding under goal swap is the stronger specificity check. '
          'All methods use the same 24 encoded channels, training split, and probe family. Mesh state and decoder compute are not resource matched to the buffer.',
          '',
          'The standalone mesh imports unchanged Cockpit One dynamics. The experiment uses a shared vocabulary of five status updates and new route maps across held-out layouts. '
          'Scores characterize the fixed feature projections and decoders. They do not prove that all possible readouts would have the same behavior. '
          'See the audit for full X evidence and the machine results for confusion matrices and per-case predictions.',
          '',
          'The original setup stopped before inference when the token-count check found a mismatch. The released prompt formatting passed that check. '
          'A first, partial replay was also superseded after removal of a Z₂ age feature derived from the external pickup log. The reported primary probe uses only current state. '
          'X receipt timing remained an explicitly separate analysis.',
          '',
          'Prior records: [D4 comparison](https://chatgpt.com/library?file_id=libfile_be1d6ebc972481918f3b1f53428c1226&account_id=personal) · '
          '[D3 raw-layer probe](https://chatgpt.com/library?file_id=libfile_fa468468717081919313d0968d560974&account_id=personal) · '
          '[Read-only scope](https://chatgpt.com/library?file_id=libfile_eb1dd85c7e0c81919e88696781d1824b&account_id=personal)',
          ''])
out=BASE/'RSMA_D5_Sequential_State_Change.md'
out.write_text('\n'.join(p))
inputs=sorted(path.relative_to(BASE) for path in ROOT.rglob('*')
              if path.is_file() and '__pycache__' not in path.parts)
inputs+=[out.relative_to(BASE),Path('rsma-llm-preflight/vendor/cockpit-core.cjs'),
         Path('rsma-llm-preflight/vendor/provenance.json'),Path('rsma-llm-preflight/requirements.txt'),
         Path('rsma-llm-preflight/results/model-files.json'),
         Path('rsma-mesh-d4/results/features.npz')]
manifest={str(path):hashlib.sha256((BASE/path).read_bytes()).hexdigest() for path in inputs}
path=BASE/'RSMA_D5_Sequential_State_Evidence.zip'
with zipfile.ZipFile(path,'w',zipfile.ZIP_DEFLATED) as bundle:
    for f in inputs:
        bundle.write(BASE/f,str(f))
    bundle.writestr('SHA256-MANIFEST.json',json.dumps(manifest,indent=2))
with zipfile.ZipFile(path) as bundle:
    assert bundle.testzip() is None
    assert all(hashlib.sha256(bundle.read(f)).hexdigest()==expected for f,expected in manifest.items())
print(f'Packed {len(inputs)} verified files.')
